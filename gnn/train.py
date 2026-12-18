#!/usr/bin/env python3
"""课程基线：两层有向均值聚合，masked MSE；全部统计量仅从训练集计算。"""
import argparse
import csv
import json
from pathlib import Path
import random
import time
import numpy as np
import torch
from data import ROOT,TYPES,RELATIONS,CHANNELS,load_samples,targets
from model import SimpleTimingGNN


def dump(path,obj):
    Path(path).write_text(json.dumps(obj,indent=2,allow_nan=False))


def moments(pairs):
    dim=pairs[0][0].shape[1]
    count=torch.zeros(dim,dtype=torch.float64);total=count.clone();square=count.clone()
    for x,m in pairs:
        valid=m & torch.isfinite(x);v=torch.where(valid,x.double(),0.)
        count+=valid.sum(0);total+=v.sum(0);square+=(v*v).sum(0)
    mean=total/count.clamp_min(1)
    std=(square/count.clamp_min(1)-mean.square()).clamp_min(0).sqrt()
    std=torch.where(std>1e-8,std,torch.ones_like(std))
    return dict(count=count.tolist(),mean=mean.tolist(),std=std.tolist())


def fit_normalizers(samples,task):
    train=[r for r in samples if r['split']=='train']
    stats=dict(fit_sample_ids=[r['sample_id'] for r in train],fit_split='train',node={},edge={})
    for t in TYPES:stats['node'][t]=moments([(r['data'][t].x,r['data'][t].x_valid_mask) for r in train])
    for rel in RELATIONS:
        stats['edge']['|'.join(rel)]=moments([(r['data'][rel].edge_attr,r['data'][rel].edge_attr_valid_mask) for r in train])
    pairs=[(y,m) for r in train for _,y,m,_ in targets(r['data'],task)]
    stats['target']=moments(pairs)
    if not sum(stats['target']['count']):raise ValueError('No valid training labels for task '+task)
    return stats


def norm(x,mask,stats):
    mean=x.new_tensor(stats['mean']);std=x.new_tensor(stats['std'])
    value=torch.where(mask,(x-mean)/std,torch.zeros_like(x))
    return torch.cat([value,mask.to(x.dtype)],dim=1)


def inputs(graph,stats):
    nodes={t:norm(graph[t].x,graph[t].x_valid_mask,stats['node'][t]) for t in TYPES}
    edges={r:norm(graph[r].edge_attr,graph[r].edge_attr_valid_mask,stats['edge']['|'.join(r)]) for r in RELATIONS}
    return nodes,edges


def masked_loss(pred,graph,task,stats):
    count=0;parts=[]
    for entity,y,mask,_ in targets(graph,task):
        mean=y.new_tensor(stats['target']['mean']);std=y.new_tensor(stats['target']['std'])
        target=(y-mean)/std
        parts.append((pred[entity][mask]-target[mask]).square().sum())
        count+=int(mask.sum())
    if not count:return None,0
    return sum(parts)/count,count


@torch.no_grad()
def validate(model,samples,stats,task,device):
    model.eval();sse=0.;count=0
    for row in samples:
        if row['split']!='valid':continue
        g=row['data'].to(device);x,e=inputs(g,stats);pred=model(g,x,e,task)
        loss,n=masked_loss(pred,g,task,stats)
        if n:sse+=float(loss)*n;count+=n
        g.cpu()
    if not count:raise ValueError('No valid validation labels for this task')
    return sse/count


def metrics(y,p):
    if not len(y):return dict(count=0,r2=None,mae=None,rmse=None,pearson=None)
    y,p=y.astype(np.float64),p.astype(np.float64)
    error=p-y;sst=float(((y-y.mean())**2).sum())
    corr=float(np.corrcoef(y,p)[0,1]) if len(y)>1 and np.ptp(y)>0 and np.ptp(p)>0 else None
    return dict(count=len(y),r2=1-float((error**2).sum())/sst if sst>1e-20 else None,
                mae=float(np.abs(error).mean()),rmse=float(np.sqrt((error**2).mean())),pearson=corr)


@torch.no_grad()
def evaluate(model,samples,stats,task,device,out):
    model.eval();truth=[];prediction=[];valid=[];endpoints=[];entity_rows=[]
    for row in samples:
        if row['split']!='test':continue
        g=row['data'].to(device);x,e=inputs(g,stats);pred=model(g,x,e,task)
        for entity,y,m,endpoint in targets(g,task):
            yhat=pred[entity]*y.new_tensor(stats['target']['std'])+y.new_tensor(stats['target']['mean'])
            truth.append(y.cpu().numpy());prediction.append(yhat.cpu().numpy());valid.append(m.cpu().numpy())
            endpoints.append(endpoint.cpu().numpy())
            entity_rows.extend((row['sample_id'],entity,i) for i in range(len(y)))
        g.cpu()
    y,p,m=np.concatenate(truth),np.concatenate(prediction),np.concatenate(valid)
    ep=np.concatenate(endpoints);baseline=np.broadcast_to(np.asarray(stats['target']['mean']),y.shape)
    scopes={'all_valid':m}
    if task not in ['net_delay','cell_delay']:scopes['endpoint']=m & ep[:,None]
    rows=[]
    for scope,mask in scopes.items():
        for c,name in enumerate(CHANNELS):
            for method,v in [('gnn',p),('train_mean',baseline)]:
                idx=mask[:,c]
                rows.append(dict(task=task,scope=scope,channel=name,method=method,unit='ns',
                                 **metrics(y[idx,c],v[idx,c])))
    dump(out/'metrics.json',dict(rows=rows,channel_order=CHANNELS,evaluation_split='test',
        units='ns',note='Original units; no test calibration. Negative R2 retained; undefined R2 is null.'))
    with (out/'metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    np.savez_compressed(out/'test_predictions.npz',truth=y,prediction=p,valid_mask=m,endpoint_mask=ep)
    with (out/'prediction_index.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['sample_id','entity','local_index']);w.writerows(entity_rows)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(8,7))
    rng=np.random.default_rng(42)
    for c,ax in enumerate(axes.flat):
        idx=np.where(m[:,c])[0]
        if len(idx)>5000:idx=rng.choice(idx,5000,replace=False)
        ax.scatter(y[idx,c],p[idx,c],s=4,alpha=.4)
        if len(idx):
            lo,hi=float(y[idx,c].min()),float(y[idx,c].max());ax.plot([lo,hi],[lo,hi],'r--')
        ax.set_title(CHANNELS[c]);ax.set_xlabel('True (ns)');ax.set_ylabel('Predicted (ns)')
    fig.tight_layout();fig.savefig(out/'test_scatter.png',dpi=150);plt.close(fig)
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',type=Path,default=ROOT/'manifests/dataset.json')
    p.add_argument('--task',choices=['net_delay','cell_delay','arrival','required','slack','slew'],default='net_delay')
    p.add_argument('--out',type=Path,default=ROOT/'training_runs/net_delay_baseline')
    p.add_argument('--epochs',type=int,default=20);p.add_argument('--hidden',type=int,default=32)
    p.add_argument('--layers',type=int,default=2);p.add_argument('--lr',type=float,default=.001)
    p.add_argument('--seed',type=int,default=42);p.add_argument('--device',default='cpu')
    a=p.parse_args()
    if a.epochs<1 or a.layers<1:p.error('epochs/layers must be positive')
    random.seed(a.seed);np.random.seed(a.seed);torch.manual_seed(a.seed);torch.set_num_threads(4)
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if (out/'best.pt').exists():raise FileExistsError('Use a fresh --out to preserve prior experiments')
    samples=load_samples(a.manifest);stats=fit_normalizers(samples,a.task)
    dump(out/'normalization.json',stats)
    dump(out/'settings.json',{**{k:str(v) if isinstance(v,Path) else v for k,v in vars(a).items()},
        'input_contract':'CTS-only nodes, arcs, static features; Route labels only; no teacher forcing',
        'architecture':'relation-specific mean messages, directed CTS arcs, simple MLP heads',
        'label_alignment':{r['sample_id']:r['data'].label_alignment for r in samples},
        'split_counts':{s:sum(r['split']==s for r in samples) for s in ['train','valid','test']}})
    model=SimpleTimingGNN(samples[0]['data'],a.hidden,a.layers).to(a.device)
    optimizer=torch.optim.Adam(model.parameters(),lr=a.lr);best=float('inf');history=[]
    for epoch in range(1,a.epochs+1):
        model.train();train=[r for r in samples if r['split']=='train'];random.shuffle(train)
        total=0.;count=0;t0=time.time()
        for row in train:
            g=row['data'].to(a.device);x,e=inputs(g,stats);optimizer.zero_grad()
            pred=model(g,x,e,a.task);loss,n=masked_loss(pred,g,a.task,stats)
            if n:
                if not torch.isfinite(loss):raise FloatingPointError('Nonfinite training loss')
                loss.backward();optimizer.step();total+=float(loss.detach())*n;count+=n
            g.cpu()
        val=validate(model,samples,stats,a.task,a.device)
        record=dict(epoch=epoch,train_mse=total/max(count,1),valid_mse=val,seconds=time.time()-t0)
        history.append(record);dump(out/'history.json',history)
        print(json.dumps(record),flush=True)
        if val<best:
            best=val;torch.save(dict(model_state=model.state_dict(),epoch=epoch,valid_mse=val,
                                     hidden=a.hidden,layers=a.layers,task=a.task),out/'best.pt')
    ckpt=torch.load(out/'best.pt',map_location=a.device,weights_only=True);model.load_state_dict(ckpt['model_state'])
    rows=evaluate(model,samples,stats,a.task,a.device,out)
    dump(out/'status.json',dict(status='complete',selected_epoch=ckpt['epoch'],test_evaluated_after_selection=True))
    print('FINISHED',out,flush=True)
    for row in rows:
        if row['method']=='gnn':print(json.dumps(row))


if __name__=='__main__':main()

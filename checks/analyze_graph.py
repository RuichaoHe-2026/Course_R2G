#!/usr/bin/env python3
"""统计每个阶段的结构、每列特征/标签覆盖率、异常与代表路径覆盖。"""
import argparse
import csv
import json
from pathlib import Path
import sys
import torch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from checks.entity_alignment import emit as emit_entity_alignment

CHANNELS=['early_rise','early_fall','late_rise','late_fall']


def describe(values,mask):
    valid=mask.bool() & torch.isfinite(values)
    x=values[valid].double()
    row=dict(total=int(values.numel()),valid=int(valid.sum()),
             coverage=float(valid.sum()/max(1,values.numel())),
             nonfinite_marked_valid=int((mask & ~torch.isfinite(values)).sum()))
    if x.numel():
        q=torch.quantile(x,torch.tensor([0.,.25,.5,.75,.95,1.],dtype=x.dtype))
        lo,hi=q[1]-1.5*(q[3]-q[1]),q[3]+1.5*(q[3]-q[1])
        row.update(min=float(q[0]),p50=float(q[2]),p95=float(q[4]),max=float(q[5]),
                   negative=int((x<0).sum()),iqr_outliers=int(((x<lo)|(x>hi)).sum()))
    return row


def write_csv(path,rows):
    if not rows:return
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)


def analyze(config):
    cfg=json.loads(config.read_text());out=Path(cfg['output_dir'])
    if not out.is_absolute():out=(config.parent/out).resolve()
    result=out/'analysis';result.mkdir(exist_ok=True)
    features,labels,stages=[],[],{}
    route=None
    for stage in ['floorplan','placement','cts','route']:
        g=torch.load(out/'stages'/stage/'heterograph.pt',map_location='cpu',weights_only=False)
        summary=dict(nodes={},edges={},sta_isolated_nodes={},duplicate_timing_arcs=0,index_errors=0)
        degree={t:torch.zeros(g[t].num_nodes,dtype=torch.long) for t in ['sta_pin','sta_port']}
        aids=[]
        for typ in g.node_types:
            s=g[typ];summary['nodes'][typ]=s.num_nodes
            for value,mask,schema,dest in [('x','x_valid_mask','x_schema',features),('y','y_valid_mask','y_schema',labels)]:
                if value not in s:continue
                a=s[value];m=s.get(mask,torch.isfinite(a));names=s.get(schema,[str(i) for i in range(a.shape[1])])
                assert a.shape==m.shape and len(names)==a.shape[1],(typ,value)
                for i,name in enumerate(names):dest.append(dict(stage=stage,entity=typ,field=name,**describe(a[:,i],m[:,i])))
        for rel in g.edge_types:
            s=g[rel];name='|'.join(rel);idx=s.edge_index;summary['edges'][name]=s.num_edges
            bad=bool(idx.numel() and (int(idx.min())<0 or int(idx[0].max())>=g[rel[0]].num_nodes or int(idx[1].max())>=g[rel[2]].num_nodes))
            summary['index_errors']+=int(bad)
            if rel[1] in ['cell_arc','net_arc']:
                assert not bad,name
                degree[rel[0]].index_add_(0,idx[0],torch.ones(idx.shape[1],dtype=torch.long))
                degree[rel[2]].index_add_(0,idx[1],torch.ones(idx.shape[1],dtype=torch.long))
                summary['duplicate_timing_arcs']+=s.num_edges-torch.unique(idx,dim=1).shape[1]
                aids.extend(s.arc_id.tolist())
            for value,mask,schemas,dest in [('edge_attr','edge_attr_valid_mask',['edge_schema','edge_attr_schema'],features),
                                           ('edge_y','edge_y_mask',['edge_y_schema'],labels)]:
                if value not in s:continue
                a=s[value];m=s.get(mask,torch.isfinite(a));names=next((s[k] for k in schemas if k in s),[str(i) for i in range(a.shape[1])])
                assert a.shape==m.shape and len(names)==a.shape[1],(name,value)
                for i,n in enumerate(names):dest.append(dict(stage=stage,entity=name,field=n,**describe(a[:,i],m[:,i])))
        assert len(aids)==len(set(aids)),'arc_id must be unique across all timing relations'
        summary['sta_isolated_nodes']={t:int((v==0).sum()) for t,v in degree.items()}
        summary['timing_arc_count']=len(aids)
        summary['cell_arc_count']=sum(n for k,n in summary['edges'].items() if '|cell_arc|' in k)
        summary['net_arc_count']=sum(n for k,n in summary['edges'].items() if '|net_arc|' in k)
        stages[stage]=summary
        if stage=='route':route=g
    covered=set(route.timing_v6_path_arc_id.tolist())
    nodes=set();valid_arcs=set();arc_ends={}
    for rel in route.edge_types:
        if rel[1] not in ['cell_arc','net_arc']:continue
        s=route[rel]
        for aid,src,dst in zip(s.arc_id.tolist(),*s.edge_index.tolist()):
            arc_ends[aid]=((rel[0],src),(rel[2],dst))
            if aid in covered:
                valid_arcs.add(aid);nodes.update(arc_ends[aid])
    last={}
    for pid,order,aid in zip(route.timing_v6_path_id.tolist(),route.timing_v6_path_edge_index.tolist(),route.timing_v6_path_arc_id.tolist()):
        if aid in arc_ends and (pid not in last or order>last[pid][0]):last[pid]=(order,arc_ends[aid][1])
    endpoints=set()
    for typ in ['sta_pin','sta_port']:
        s=route[typ]
        if 'is_timing_endpoint' in s.x_schema:
            col=s.x_schema.index('is_timing_endpoint')
            endpoints.update((typ,i) for i in torch.where((s.x[:,col]>0)&s.x_valid_mask[:,col])[0].tolist())
    ends={v[1] for v in last.values()}
    paths=dict(representative_paths=int(route.timing_v6_path_count),covered_arcs=len(valid_arcs),
        arc_coverage=len(valid_arcs)/max(1,len(arc_ends)),covered_nodes=len(nodes),
        node_coverage=len(nodes)/max(1,sum(route[t].num_nodes for t in ['sta_pin','sta_port'])),
        cts_known_endpoints=len(endpoints),covered_cts_known_endpoints=len(ends&endpoints),
        endpoint_coverage=len(ends&endpoints)/max(1,len(endpoints)),
        endpoint_definition='CTS-known is_timing_endpoint structural flag; route-only endpoints not claimed covered')
    cts=out/'stages/route/cts_sta_features.summary.json'
    payload=dict(stages=stages,paths=paths,cts_route_alignment=json.loads(cts.read_text()) if cts.exists() else {},
        note='IQR outliers are review flags, not automatic invalid labels. Legacy non-timing entities remain for output compatibility.')
    (result/'summary.json').write_text(json.dumps(payload,indent=2))
    emit_entity_alignment(config,cfg,route,result)
    write_csv(result/'feature_statistics.csv',features);write_csv(result/'label_statistics.csv',labels)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows=[r for r in labels if r['stage']=='route' and '|net_arc|' in r['entity']]
    fig,ax=plt.subplots(figsize=(10,4))
    ax.bar(range(len(rows)),[r['coverage'] for r in rows])
    ax.set_xticks(range(len(rows)),[r['entity']+'\n'+r['field'] for r in rows],rotation=75,ha='right',fontsize=6)
    ax.set_ylabel('Valid-label coverage');ax.set_ylim(0,1);fig.tight_layout();fig.savefig(result/'net_delay_coverage.png',dpi=150);plt.close(fig)
    assert all(s['index_errors']==0 and s['duplicate_timing_arcs']==0 for s in stages.values())
    assert all(r['nonfinite_marked_valid']==0 for r in features+labels)
    print('ANALYSIS_PASS',result)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',required=True,type=Path)
    torch.set_num_threads(4);analyze(p.parse_args().config.resolve())

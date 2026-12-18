"""A small relation-aware mean-aggregation GNN: encoder → 2 MP layers → 4 outputs."""
import torch
from torch import nn
import torch.nn.functional as F
from data import TYPES,RELATIONS


def key(rel):return '__'.join(rel)


class SimpleTimingGNN(nn.Module):
    def __init__(self,graph,hidden=32,layers=2,dropout=.1):
        super().__init__();self.dropout=dropout
        self.node_enc=nn.ModuleDict({t:nn.Linear(graph[t].x.shape[1]*2,hidden) for t in TYPES})
        self.edge_enc=nn.ModuleDict({key(r):nn.Linear(graph[r].edge_attr.shape[1]*2,hidden) for r in RELATIONS})
        self.messages=nn.ModuleList([nn.ModuleDict({key(r):nn.Linear(hidden*2,hidden) for r in RELATIONS}) for _ in range(layers)])
        self.updates=nn.ModuleList([nn.ModuleDict({t:nn.Linear(hidden*2,hidden) for t in TYPES}) for _ in range(layers)])
        self.edge_heads=nn.ModuleDict({key(r):nn.Sequential(nn.Linear(hidden*3,hidden),nn.ReLU(),nn.Linear(hidden,4)) for r in RELATIONS})
        self.node_heads=nn.ModuleDict({t:nn.Sequential(nn.Linear(hidden,hidden),nn.ReLU(),nn.Linear(hidden,4)) for t in TYPES})

    def forward(self,graph,node_x,edge_x,task):
        # Only explicitly supplied x and CTS edge_index enter this forward.
        h={t:F.relu(self.node_enc[t](node_x[t])) for t in TYPES}
        e={r:F.relu(self.edge_enc[key(r)](edge_x[r])) for r in RELATIONS}
        for messages,updates in zip(self.messages,self.updates):
            sums={t:torch.zeros_like(h[t]) for t in TYPES}
            degree={t:torch.zeros((len(h[t]),1),device=h[t].device) for t in TYPES}
            for r in RELATIONS:
                src,dst=graph[r].edge_index
                msg=F.relu(messages[key(r)](torch.cat([h[r[0]][src],e[r]],dim=1)))
                sums[r[2]].index_add_(0,dst,msg)
                degree[r[2]].index_add_(0,dst,torch.ones((len(dst),1),device=dst.device))
            h={t:F.dropout(F.relu(updates[t](torch.cat([h[t],sums[t]/degree[t].clamp_min(1)],dim=1))),
                           p=self.dropout,training=self.training) for t in TYPES}
        if task in ['net_delay','cell_delay']:
            kind=task.replace('_delay','_arc')
            result={}
            for r in RELATIONS:
                if r[1]!=kind:continue
                src,dst=graph[r].edge_index
                result['|'.join(r)]=self.edge_heads[key(r)](torch.cat([h[r[0]][src],h[r[2]][dst],e[r]],dim=1))
            return result
        return {t:self.node_heads[t](h[t]) for t in TYPES}

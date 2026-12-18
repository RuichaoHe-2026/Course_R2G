#!/usr/bin/env python3
"""实际样本验证：替换 Route 数值/边后，CTS 输入、拓扑和模型输出不变。"""
import argparse
import copy
import json
from pathlib import Path
import sys
import torch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'gnn'))
from data import RELATIONS,TYPES,build_inputs,attach_labels
from model import SimpleTimingGNN


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sample',default='C01203__array_multiplier__ignitertl__nangate45__p2')
    a=p.parse_args();torch.set_num_threads(4);torch.manual_seed(42)
    sample=ROOT/'outputs'/a.sample/'v01'
    g=build_inputs(ROOT/'configs'/(a.sample+'.json'),sample/'base_graph/base_graph.pt')
    original=copy.deepcopy(g)
    route=torch.load(sample/'stages/route/heterograph.pt',map_location='cpu',weights_only=False)
    attach_labels(g,route)
    for t in TYPES:
        route[t].x.fill_(123456.)
        route[t].y.fill_(98765.)
    for rel in route.edge_types:
        if rel[1] not in ['cell_arc','net_arc']:continue
        route[rel].edge_index=route[rel].edge_index[:,:0]
        route[rel].edge_y=route[rel].edge_y[:0]
        route[rel].edge_y_mask=route[rel].edge_y_mask[:0]
    attach_labels(g,route)
    for typ in TYPES:
        assert torch.equal(g[typ].x,original[typ].x)
        assert torch.equal(g[typ].x_valid_mask,original[typ].x_valid_mask)
    for rel in RELATIONS:
        for field in ['edge_index','edge_attr','edge_attr_valid_mask']:
            assert torch.equal(g[rel][field],original[rel][field]),(rel,field)
    x={t:torch.cat([g[t].x,g[t].x_valid_mask.float()],dim=1) for t in TYPES}
    e={r:torch.cat([g[r].edge_attr,g[r].edge_attr_valid_mask.float()],dim=1) for r in RELATIONS}
    model=SimpleTimingGNN(g,hidden=8,layers=2).eval()
    with torch.no_grad():
        first=model(g,x,e,'net_delay')
        for t in TYPES:g[t].y.normal_();g[t].y_valid_mask.logical_not_()
        for r in RELATIONS:g[r].edge_y.normal_();g[r].edge_y_mask.logical_not_()
        second=model(g,x,e,'net_delay')
    assert all(torch.equal(first[k],second[k]) for k in first)
    result=dict(status='PASS',sample=a.sample,route_feature_perturbation_did_not_change_inputs=True,
        route_edge_removal_did_not_change_cts_adjacency=True,labels_did_not_change_forward=True,
        limit='Dependency-boundary integration check; does not replace a full timing-constraint or design-family audit.')
    (ROOT/'checks/training_boundary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))


if __name__=='__main__':main()

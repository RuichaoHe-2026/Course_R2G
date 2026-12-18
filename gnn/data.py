"""CTS-only graph inputs; Route PT supplies y/masks only, never adjacency/x."""
from collections import defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
import torch
from torch_geometric.data import HeteroData

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'r2g'))
sys.path.insert(0,str(ROOT))
import cts_sta_feature_helpers as H
from run_pipeline import load_config

TYPES=('sta_pin','sta_port')
RELATIONS=(('sta_pin','cell_arc','sta_pin'),('sta_pin','net_arc','sta_pin'),
           ('sta_port','net_arc','sta_pin'),('sta_pin','net_arc','sta_port'),('sta_port','net_arc','sta_port'))
CHANNELS=['early_rise','early_fall','late_rise','late_fall']


def fingerprint(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()


@lru_cache(maxsize=16)
def library(libs,lefs):
    return H.F.parse_liberty(list(map(Path,libs))),H.F.parse_lef_geometry(list(map(Path,lefs)))


def build_inputs(config_path,base_path):
    """This function accepts NO route PT, SDF, label CSV or timing report."""
    cfg=load_config(config_path)
    # External old datasets may have been renamed; this is a pre-flow SDC copy.
    if not Path(cfg['feature_sdc']).is_file():
        alternative=Path(base_path).parent.parent/'source_constraints.sdc'
        if not alternative.is_file():raise FileNotFoundError(cfg['feature_sdc'])
        cfg['feature_sdc']=str(alternative)
    original=torch.load(base_path,map_location='cpu',weights_only=False)
    base=HeteroData()
    base['gate'].inst_name=list(original.gate_names)
    base['pin'].inst_name=list(original.connection_inst_names)
    base['pin'].pin_name=list(original.connection_pin_names)
    base['io_pin'].iopin_name=list(original.io_pin_names)
    cts=H.F.parse_def(Path(cfg['cts_def']));place=H.F.parse_def(Path(cfg['place_def']))
    libs,lefs=H.extend_cts_static_paths(cts,list(map(Path,cfg['lib'])),list(map(Path,cfg['lef'])),Path(config_path),cfg)
    libs,lefs=tuple(map(str,libs)),tuple(map(str,lefs))
    lib,lef=library(libs,lefs)
    sdc=H.F.parse_sdc(Path(cfg['feature_sdc']))
    _,maps=H.F.load_encode_maps(Path(config_path),cfg)
    pins,ports,_=H.build_rows(base,cts,place,lib,lef,sdc,maps,cfg['design_name'])
    graph=HeteroData();rows={'sta_pin':pins,'sta_port':ports}
    for typ,columns in [('sta_pin',H.PIN_FEATURES),('sta_port',H.PORT_FEATURES)]:
        graph[typ].x,graph[typ].x_valid_mask=H.rows_to_tensors(rows[typ],columns)
        graph[typ].x_schema=list(columns)
        graph[typ].name=[r['name'] for r in rows[typ]]
        graph[typ].endpoint_mask=torch.tensor([bool(r['is_timing_endpoint']) for r in rows[typ]])
    by_cell=defaultdict(set)
    for p in pins:by_cell[p['instance_name']].add(p['pin_name'])
    lib_arcs=defaultdict(set)
    for (master,src,dst) in H.A.timing_library(libs):lib_arcs[master].add((src,dst))
    edges={rel:set() for rel in RELATIONS}
    for inst,connected in by_cell.items():
        for src,dst in lib_arcs.get(cts['components'][inst]['master'].upper(),()):
            if src in connected and dst in connected:
                edges[('sta_pin','cell_arc','sta_pin')].add((f'{inst}/{src}',f'{inst}/{dst}'))
    by_net=defaultdict(list)
    for typ,rs in rows.items():
        for r in rs:
            if r['net_name']:by_net[r['net_name']].append((typ,r))
    for members in by_net.values():
        for st,src in members:
            if not src['is_driver_pin']:continue
            for tt,dst in members:
                if dst['is_sink_pin'] and (st!=tt or src['name']!=dst['name']):
                    edges[(st,'net_arc',tt)].add((src['name'],dst['name']))
    names={t:{name:i for i,name in enumerate(graph[t].name)} for t in TYPES}
    for rel in RELATIONS:
        pairs=sorted(edges[rel]);s=graph[rel]
        s.edge_index=torch.tensor([[names[rel[0]][a] for a,b in pairs],
                                   [names[rel[2]][b] for a,b in pairs]],dtype=torch.long).reshape(2,-1)
    H.A.attach_arc_features(graph,pins,ports,libs)
    graph.input_provenance=dict(contract='CTS nodes + CTS arcs + CTS/static features; Route y only',
        cts_def_sha256=fingerprint(cfg['cts_def']),sdc_sha256=fingerprint(cfg['feature_sdc']),
        input_stage='cts',target_stage='route')
    return graph


def attach_labels(graph,route):
    matched_nodes,matched_arcs=0,0
    for typ in TYPES:
        s=graph[typ];r=route[typ];lookup={name:i for i,name in enumerate(r.name)}
        s.y=torch.zeros((s.num_nodes,16));s.y_valid_mask=torch.zeros_like(s.y,dtype=torch.bool)
        s.y_schema=list(r.y_schema)
        pairs=[(i,lookup[name]) for i,name in enumerate(s.name) if name in lookup]
        if pairs:
            a,b=map(list,zip(*pairs));s.y[a]=r.y[b];s.y_valid_mask[a]=r.y_valid_mask[b]
        s.y_valid_mask &= torch.isfinite(s.y)
        if getattr(route,'timing_slew_quality_schema','')!='verified_slew_engine_v1':s.y_valid_mask[:,12:16]=False
        s.y=torch.nan_to_num(s.y);matched_nodes+=len(pairs)
    for rel in RELATIONS:
        s=graph[rel];s.edge_y=torch.zeros((s.num_edges,4));s.edge_y_mask=torch.zeros_like(s.edge_y,dtype=torch.bool)
        if rel not in route.edge_types:continue
        r=route[rel]
        lookup={(route[rel[0]].name[a],route[rel[2]].name[b]):i for i,(a,b) in enumerate(r.edge_index.t().tolist())}
        pairs=[]
        for i,(a,b) in enumerate(s.edge_index.t().tolist()):
            key=(graph[rel[0]].name[a],graph[rel[2]].name[b])
            if key in lookup:pairs.append((i,lookup[key]))
        if pairs:
            a,b=map(list,zip(*pairs));s.edge_y[a]=r.edge_y[b];s.edge_y_mask[a]=r.edge_y_mask[b]
        s.edge_y_mask &= torch.isfinite(s.edge_y);s.edge_y=torch.nan_to_num(s.edge_y)
        matched_arcs+=len(pairs)
    graph.label_alignment=dict(matched_nodes=matched_nodes,matched_arcs=matched_arcs,
        cts_nodes=sum(graph[t].num_nodes for t in TYPES),cts_arcs=sum(graph[r].num_edges for r in RELATIONS))
    return graph


def load_samples(manifest):
    manifest=Path(manifest).resolve();obj=json.loads(manifest.read_text());samples=[]
    sets={s:{r['family'] for r in obj['samples'] if r['split']==s} for s in ['train','valid','test']}
    for a,b in [('train','valid'),('train','test'),('valid','test')]:
        if sets[a]&sets[b]:raise ValueError(f'Design family leakage: {a}/{b}')
    if any(not sets[s] for s in sets):raise ValueError('Need at least one independent design family in EACH split')
    for row in obj['samples']:
        resolve=lambda k:(manifest.parent/row[k]).resolve()
        # Input graph is already complete before the Route graph is loaded.
        g=build_inputs(resolve('config'),resolve('base'))
        route=torch.load(resolve('graph'),map_location='cpu',weights_only=False)
        attach_labels(g,route);del route
        samples.append(dict(**row,data=g))
    return samples


def targets(graph,task):
    if task in ['net_delay','cell_delay']:
        kind=task.replace('_delay','_arc')
        return [("|".join(r),graph[r].edge_y,graph[r].edge_y_mask,torch.ones(graph[r].num_edges,dtype=torch.bool))
                for r in RELATIONS if r[1]==kind]
    prefix={'arrival':'arrival','required':'required','slack':'slack','slew':'slew'}[task]
    result=[]
    for typ in TYPES:
        s=graph[typ];idx=[s.y_schema.index(f'{c}_{prefix}_ns') for c in CHANNELS]
        result.append((typ,s.y[:,idx],s.y_valid_mask[:,idx],s.endpoint_mask))
    return result

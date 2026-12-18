"""明确列出 CTS/Route 新增、删除及未关联对象；设计变化不等于解析错误。"""
import csv
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'r2g'))
import cts_sta_feature_helpers as H


def check_names(path):
    """Fail before a legacy canonical name silently merges two DEF entities."""
    text=Path(path).read_text(errors='strict');counts={}
    for section in ['COMPONENTS','NETS','PINS']:
        match=re.search(r'^\s*'+section+r'\s+\d+\s*;(.*?)^\s*END\s+'+section+r'\b',text,re.S|re.M)
        seen={}
        for raw in re.findall(r'^\s*-\s+(\S+)',match[1] if match else '',re.M):
            canonical=H.F.canonical_name(raw)
            if canonical in seen:raise ValueError(f'Name collision in {path}/{section}: {seen[canonical]!r}, {raw!r}')
            seen[canonical]=raw
        counts[section]=len(seen)
    return counts


def emit(config,cfg,graph,directory):
    resolve=lambda k:(config.parent/cfg[k]).resolve()
    before=H.F.parse_def(resolve('cts_def'));after=H.F.parse_def(resolve('route_def'))
    def entities(snapshot):
        pins,ports,_=H.connected_entities(snapshot)
        return {'instance':set(snapshot['components']),'pin':{a+'/'+b for a,b in pins},
                'port':set(ports),'net':set(snapshot['nets'])}
    a,b=entities(before),entities(after);summary={};changes=[]
    for kind in a:
        matched=a[kind]&b[kind];added=b[kind]-a[kind];removed=a[kind]-b[kind]
        summary[kind]=dict(cts=len(a[kind]),route=len(b[kind]),matched=len(matched),
            route_added=len(added),cts_only=len(removed),cts_retention=len(matched)/max(1,len(a[kind])),
            route_match_rate=len(matched)/max(1,len(b[kind])))
        changes.extend(dict(entity_type=kind,name=name,status=status) for status,names in
                       [('route_added',added),('cts_only',removed)] for name in sorted(names))
    with (directory/'cts_route_changes.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['entity_type','name','status']);w.writeheader();w.writerows(changes)
    unmatched=[]
    for typ in ['sta_pin','sta_port']:
        store=graph[typ]
        for i,name in enumerate(store.name):
            if int(store.r2g_node_index[i])<0:
                unmatched.append(dict(entity_type=typ,name=name,reason='no_synthesized_counterpart_expected_for_inserted_cells'))
            if not bool(store.cts_feature_available[i]):
                unmatched.append(dict(entity_type=typ,name=name,reason='no_available_CTS_feature_counterpart'))
    with (directory/'unmatched_sta_entities.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['entity_type','name','reason']);w.writeheader();w.writerows(unmatched)
    (directory/'entity_alignment.json').write_text(json.dumps(summary,indent=2))


from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from jsonschema import Draft202012Validator, FormatChecker

ROOT=Path(__file__).parent
def no_duplicate_pairs(pairs):
    obj={}
    for key,val in pairs:
        if key in obj:
            raise ValueError(f'Duplicate JSON key: {key}')
        obj[key]=val
    return obj

def walk(val,path=()):
    yield path,val
    if isinstance(val,dict):
        for k,v in val.items():
            yield from walk(v,path+(k,))
    if isinstance(val,list):
        for i,v in enumerate(val):
            yield from walk(v,path+(i,))

def at(ref, document):
    if not ref.startswith('#/'):
        raise ValueError(ref)
    for k in ref[2:].split('/'):
        document=document[k.replace('~1','/').replace('~0','~')]
    return document

def root_schema(s):
    if '$ref' in s:
        return at(s['$ref'],s)
    return s

def collect_codes(schema, full):
    ret=set()
    if not schema: return ret
    for path, obj in walk(schema):
        if not isinstance(obj, dict): continue
        if '$ref' in obj:
            ret |= collect_codes(at(obj['$ref'],full),full)
        code=obj.get('properties',{}).get('code')
        if code:
            ret|=set(code.get('enum',[]))
            if 'const' in code: ret.add(code['const'])
    return ret

D=json.loads((ROOT/'input'/'db-operations-review-v03.json').read_text(encoding='utf-8'),object_pairs_hook=no_duplicate_pairs)
OPS={o['id']:o for o in D['operations']}
ERR=D['error_catalog']
guards={g['id']:g for g in D['semantic_guards']}
issues=[]
t=Counter()
all_actions=Counter()
for o in D['operations']:
    name=o['id']
    s=o['data_schema']
    t[o['type']]+=1
    try:
        Draft202012Validator.check_schema(s)
    except Exception as exc:
        issues.append(['invalid_schema',name,str(exc)])
    for p,v in walk(s):
        if isinstance(v,dict) and '$ref' in v:
            t['schema_local_refs']+=1
            try: at(v['$ref'],s)
            except (KeyError, TypeError, ValueError):
                issues.append(['schema_ref',name,list(p),v['$ref']])
    if '.'+o['type'] != name[name.rindex('.'):]:
        issues.append(['type_suffix',name])
    rr=o['ref_rules']
    roles=rr.get('roles',[])
    for role in roles:
        for allowed in role.get('allowed_ops_ids',[]):
            t['event_refs']+=1
            if allowed not in OPS: issues.append(['missing_event',name,role['role'],allowed])
    if all('position' in r or 'min' in r for r in roles):
        lo=sum(r.get('min',1) for r in roles)
        hi=None if any(r.get('max',1) is None for r in roles) else sum(r.get('max',1) for r in roles)
        if lo!=rr.get('min') or hi!=rr.get('max'):
            issues.append(['ref_count',name,(lo,hi),(rr.get('min'),rr.get('max'))])
    for guard in rr.get('semantic_guard_ids',[]):
        if guard not in guards or name not in guards[guard]['ops_ids']:
            issues.append(['guard_mapping',name,guard])
    if o['type']=='END':
        expected=name.removesuffix('.END')+'.START'
        if not (len(roles)==1 and roles[0].get('allowed_ops_ids')==[expected]):
            issues.append(['end_inexact_start',name,roles])
    graph=o['actions']
    if o['type']!='START':
        if graph is not None: issues.append(['non_start_actions',name])
        continue
    if graph['end_ops_id'] != name.removesuffix('.START')+'.END' or graph['end_ops_id'] not in OPS:
        issues.append(['invalid_end_route',name,graph['end_ops_id']])
    end=OPS.get(graph['end_ops_id'],{}).get('data_schema')
    code_by_outcome={}
    for a in root_schema(end).get('oneOf',[root_schema(end)]):
        props=a.get('properties',{})
        out=props.get('outcome',{}).get('const')
        if out:
            code_by_outcome[out]=collect_codes(props.get('errors',{}).get('contains',props.get('errors',{}).get('items')),end)
    nodes={n['id']:n for n in graph['nodes']}
    t['nodes']+=len(graph['nodes'])
    if len(nodes)!=len(graph['nodes']): issues.append(['duplicate_node',name])
    seen=set()
    todo=[graph['entry']]
    while todo:
        node_id=todo.pop()
        if node_id in seen: continue
        seen.add(node_id)
        if node_id not in nodes:
            issues.append(['dangling_node',name,node_id])
            continue
        node=nodes[node_id]
        todo.extend(b['next'] for b in node['branches'] if 'next' in b)
    if set(nodes)!=seen: issues.append(['unreachable',name,sorted(set(nodes)-seen)])
    for nn,node in nodes.items():
        t['branches']+=len(node['branches'])
        values=[b['value'] for b in node['branches']]
        if sorted(values)!=sorted(node['outputs']):
            issues.append(['branch_output_difference',name,nn,values,node['outputs']])
        for b in node['branches']:
            if ('next' in b)==('exit' in b):
                issues.append(['branch_destination',name,nn,b])
            if b.get('exit'):
                all_actions[b['exit']]+=1
            error=b.get('error')
            if error and error not in ERR:
                issues.append(['unknown_error',name,nn,b])
            if b.get('exit')=='RECORD_END':
                t['record_end_branches']+=1
                out=b.get('outcome')
                if out and out not in code_by_outcome: issues.append(['end_outcome_missing',name,nn,b])
                if out and error and out in code_by_outcome and error not in code_by_outcome[out]:
                    issues.append(['end_error_missing_for_outcome',name,nn,b,sorted(code_by_outcome[out])])

for g in guards.values():
    for name in g['ops_ids']:
        t['guard_bindings']+=1
        if name not in OPS or g['id'] not in OPS[name]['ref_rules'].get('semantic_guard_ids',[]):
            issues.append(['guard_reverse_missing',g['id'],name])

# Check recorded request coverage, recognizing special/read/HOLD modes separately.
for q,entries in D['request_coverage'].items():
    op=OPS.get(f'{q}@1.REQUEST')
    if not op: continue
    direct={o['id'].split('@')[0] for o in D['operations'] if o['type']=='START'
            and any(f'{q}@1.REQUEST' in role.get('allowed_ops_ids',[]) for role in o['ref_rules'].get('roles',[])
            if role.get('role') in {'request','causal_request','cause','read_cause'})}
    declared={x for x in entries if f'{x}@1.START' in OPS}
    if not direct.intersection(declared) and direct and declared:
        issues.append(['request_route_disagreement',q,sorted(declared),sorted(direct)])

data={'counts':dict(t),'operation_ids':list(OPS),'coverage_entries':len(D['request_coverage']),
      'table_columns':{k:len(v) for k,v in D['physical']['tables'].items()}, 'terminal_exit_counts':dict(all_actions), 'issues':issues}
(ROOT/'static-results.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for k,v in data.items():
    if k!='operation_ids': print(k,json.dumps(v,ensure_ascii=False))


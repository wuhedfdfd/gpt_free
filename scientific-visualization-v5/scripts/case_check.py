"""Inventory case contract and check explicit deliverable requirements. No schema guessing."""
import argparse
import hashlib
import json
from pathlib import Path

def strict_read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'),parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def check(case, result, root, requirements):
    root=Path(root).resolve()
    checks=[]
    checks.append({'name':'case_id','pass':result.get('case_id')==case.get('case_id') and 'case_id' in result})
    types={'string':str,'array':list,'object':dict,'number':(int,float),'integer':int,'boolean':bool,'null':type(None)}
    for field in requirements.get('fields',[]):
        name=field['name']; value=result
        try:
            for key in name.split('.'):
                value=value[key]
            good=isinstance(value,types[field['type']])
            if field['type'] in ('integer','number') and isinstance(value,bool):
                good=False
            checks.append({'name':'field:'+name,'pass':good})
        except (KeyError,TypeError):
            checks.append({'name':'field:'+name,'pass':False})
    for rel in requirements.get('files',[]):
        p=(root/rel).resolve()
        safe=p.is_relative_to(root)
        ok=safe and p.is_file() and p.stat().st_size>0
        item={'name':'file:'+rel,'pass':ok}
        if ok:
            item['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
        checks.append(item)
    return {'scope':'Explicit user-derived requirements only; not full official schema validation',
            'status':'passed' if all(x['pass'] for x in checks) else 'partial','checks':checks}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case_json');p.add_argument('--result');p.add_argument('--root');p.add_argument('--requirements');p.add_argument('--report',required=True)
    a=p.parse_args();case=strict_read(a.case_json)
    if a.result:
        if not a.root or not a.requirements:
            p.error('--result needs --root and --requirements')
        report=check(case,strict_read(a.result),a.root,strict_read(a.requirements))
    else:
        report={'case_id':case.get('case_id'),'top_level_fields':list(case),'output_contract':case.get('output_contract'),
                'instruction':'Read original task and contract; prepare requirements.json without changing original field names/types.'}
    Path(a.report).write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    if report.get('status')=='partial':
        raise SystemExit(1)

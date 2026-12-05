"""Effective-date status projection; audit replay remains transaction history."""
import json
from impact import conflicts

def project(rows, day):
    result=[dict(r) for r in rows]
    active={r['id']:r for r in result if r['status']!='rejected' and r['start']<=day and (not r['end'] or day<r['end'])}
    disputed={p[k] for p in conflicts(result,day) for k in ('left','right')}
    for i,r in active.items():
        r['status']='conflict' if i in disputed else 'valid'
    changed=True
    while changed:
        changed=False
        for r in active.values():
            if r['status']=='valid' and any(d not in active or active[d]['status']!='valid' for d in json.loads(r['depends'])):
                r['status']='review'; changed=True
    return result

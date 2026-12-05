"""Read-only dependency impact and temporal conflict inspection."""
import json
from collections import deque

def impact(rows, root):
    children={}
    for r in rows:
        for d in json.loads(r['depends']): children.setdefault(d,[]).append(r['id'])
    paths={root:[root]}; q=deque([root]); byid={r['id']:r for r in rows}
    while q:
        node=q.popleft()
        for child in sorted(children.get(node,[])):
            if child not in paths and byid[child]['status']!='rejected':
                paths[child]=paths[node]+[child]; q.append(child)
    return [{'id':i,'value':byid[i]['value'],'depth':len(p)-1,'path':' → '.join(map(str,p)),'status':byid[i]['status']} for i,p in paths.items() if i!=root]

def conflicts(rows, asof):
    active=[r for r in rows if r['status']!='rejected' and r['start']<=asof and (not r['end'] or asof<r['end'])]
    return [{'left':a['id'],'right':b['id'],'entity':a['entity'],'attribute':a['predicate'],'context':a['context'],'values':a['value']+' vs '+b['value'],'sources':a['source']+' | '+b['source']} for i,a in enumerate(active) for b in active[i+1:] if all(a[k].casefold()==b[k].casefold() for k in ('entity','predicate','context')) and a['value'].casefold()!=b['value'].casefold()]

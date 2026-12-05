"""Portable, validated JSON backups; local persistence is opt-in."""
import json, sqlite3, math
from datetime import date
from pathlib import Path
FACTS='id entity predicate value context start end source confidence status depends'.split()
EVENTS='id fact_id action reason snapshot'.split()
def export(mesh):
    return json.dumps({'version':1,'facts':mesh.facts(),'events':mesh.events()},ensure_ascii=False)
def validate_facts(rows):
    if not isinstance(rows,list) or len(rows)>2000: raise ValueError('Invalid fact list or limit exceeded')
    ids=set()
    for r in rows:
        if not isinstance(r,dict) or set(r)!=set(FACTS): raise ValueError('Invalid fact fields')
        if type(r['id']) is not int or r['id']<=0 or r['id'] in ids: raise ValueError('Invalid ID')
        ids.add(r['id'])
        for k in ('entity','predicate','value','context','source'):
            if not isinstance(r[k],str) or not r[k].strip() or len(r[k])>10000: raise ValueError('Invalid text')
        start=date.fromisoformat(r['start']); end=date.fromisoformat(r['end']) if r['end'] else None
        if end and end<=start: raise ValueError('Invalid interval')
        if type(r['confidence']) not in (int,float) or not 0<=r['confidence']<=1: raise ValueError('Invalid weight')
        if r['status'] not in ('valid','conflict','review','rejected'): raise ValueError('Invalid status')
    for r in rows:
        deps=json.loads(r['depends'])
        if not isinstance(deps,list) or any(type(i) is not int or i not in ids or i==r['id'] for i in deps): raise ValueError('Invalid dependencies')
    return ids
def restore(mesh,raw):
    if len(raw)>8_000_000: raise ValueError('Backup exceeds 8 MB')
    try:
        data=json.loads(raw)
        if type(data['version']) is not int or data['version']!=1: raise ValueError('Unsupported backup version')
        facts,events=data['facts'],data['events']; ids=validate_facts(facts); seen=set()
        if not isinstance(events,list) or len(events)>2000: raise ValueError('Invalid event list')
        for e in events:
            if not isinstance(e,dict) or set(e)!=set(EVENTS) or type(e['id']) is not int or e['id']<=0 or e['id'] in seen or type(e['fact_id']) is not int or e['fact_id'] not in ids or e['action'] not in ('replace','modify','coexist','reject') or not isinstance(e['reason'],str): raise ValueError('Invalid audit event')
            seen.add(e['id']); validate_facts(json.loads(e['snapshot']))
    except (KeyError,TypeError,AttributeError,ValueError,RecursionError,OverflowError) as exc: raise ValueError('Invalid backup: '+str(exc)) from exc
    if mesh.facts() or mesh.events(): raise ValueError('Restore requires an empty workspace')
    with mesh.db:
        for table,keys,rows in [('facts',FACTS,facts),('events',EVENTS,events)]:
            mesh.db.executemany('INSERT INTO '+table+'('+','.join(keys)+') VALUES('+','.join('?' for _ in keys)+')',[[r[k] for k in keys] for r in rows])

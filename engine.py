import sqlite3, re, json
from datetime import date
from pathlib import Path

class Mesh:
    def __init__(self, path='memory.db'):
        self.db=sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory=sqlite3.Row
        self.db.executescript('''CREATE TABLE IF NOT EXISTS facts(id INTEGER PRIMARY KEY, entity TEXT, predicate TEXT, value TEXT, context TEXT, start TEXT, end TEXT, source TEXT, confidence REAL, status TEXT, depends TEXT); CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, fact_id INTEGER, action TEXT, reason TEXT, snapshot TEXT);''')
    def facts(self): return [dict(r) for r in self.db.execute('SELECT * FROM facts ORDER BY id')]
    def events(self): return [dict(r) for r in self.db.execute('SELECT * FROM events ORDER BY id')]
    def log(self,i,a,r):
        self.db.execute('INSERT INTO events(fact_id,action,reason,snapshot) VALUES(?,?,?,?)',(i,a,r,json.dumps(self.facts())))
    def add(self,entity,predicate,value,context,start,source,confidence,depends=(),end=None):
        entity,predicate,value,context,source=[x.strip() for x in (entity,predicate,value,context,source)]
        start=date.fromisoformat(start).isoformat(); end=date.fromisoformat(end).isoformat() if end else None
        rows=self.facts(); ids={r['id'] for r in rows}; depends=list(dict.fromkeys(depends))
        if not all((entity,predicate,value,context,source)) or not 0<=confidence<=1 or (end and end<=start) or not set(depends)<=ids: raise ValueError('Invalid fields, dates, confidence or dependency IDs')
        same=[r for r in rows if all(r[k].casefold()==v.casefold() for k,v in [('entity',entity),('predicate',predicate),('context',context)]) and r['status'] not in ('rejected','review') and (not r['end'] or r['end']>start) and (not end or r['start']<end)]
        action='coexist'; reason='New fact or separate context/time'; status='valid'; affected=[]
        if confidence<.35: action='reject'; reason='Below minimum evidence threshold'; status='rejected'
        elif any(r['value'].casefold()==value.casefold() and r['start']==start and r['end']==end and r['status'] in ('valid','conflict') for r in same):
            r=next(r for r in same if r['value'].casefold()==value.casefold() and r['start']==start and r['end']==end and r['status'] in ('valid','conflict'))
            self.db.execute('UPDATE facts SET confidence=?, source=?, depends=? WHERE id=?',(max(confidence,r['confidence']),r['source']+' | '+source if source not in r['source'].split(' | ') else r['source'],json.dumps(sorted(set(depends+json.loads(r['depends']))-{r['id']})),r['id']))
            self.log(r['id'],'modify','Duplicate corroboration; confidence is max, not assumed independent'); self.db.commit(); return 'modify',r['id']
        elif same and all(r['value'].casefold()==value.casefold() for r in same):
            reason='Consistent evidence with a different validity interval'
        elif same:
            if all(r['start']<start and confidence>=r['confidence'] and r['status']=='valid' for r in same) and not end:
                action='replace'; reason='Later effective date and at least equal evidence confidence'
                for r in same:
                    self.db.execute('UPDATE facts SET end=? WHERE id=?',(start,r['id'])); affected.append(r['id'])
            else:
                action='coexist'; reason='Overlapping evidence cannot be safely resolved'; status='conflict'
                for r in same: self.db.execute("UPDATE facts SET status='conflict' WHERE id=?",(r['id'],))
                affected=[r['id'] for r in same]
        cur=self.db.execute('INSERT INTO facts(entity,predicate,value,context,start,end,source,confidence,status,depends) VALUES(?,?,?,?,?,?,?,?,?,?)',(entity,predicate,value,context,start,end,source,confidence,status,json.dumps(depends)))
        i=cur.lastrowid
        if status!='rejected':
            frontier=set(affected); seen=set(frontier)
            while frontier:
                nxt=set()
                for r in self.facts():
                    if r['id'] not in seen and r['id']!=i and r['status']!='rejected' and set(json.loads(r['depends'])) & frontier:
                        self.db.execute("UPDATE facts SET status='review' WHERE id=?",(r['id'],)); nxt.add(r['id'])
                seen|=nxt; frontier=nxt
            if set(depends)&seen: self.db.execute("UPDATE facts SET status='review' WHERE id=?",(i,))
            if seen-set(affected): reason+='; downstream review IDs '+str(sorted(seen-set(affected)))
        self.log(i,action,reason); self.db.commit(); return action,i
    def retrieve(self,query,context='',asof=None,rows=None):
        asof=asof or date.today().isoformat(); tokens=set(re.findall(r'\w+',query.lower()))
        out=[]
        from temporal import project
        for r in project(self.facts() if rows is None else rows, asof):
            if r['status']=='rejected' or r['start']>asof or (r['end'] and r['end']<=asof) or (context and r['context'].casefold()!=context.casefold()): continue
            words=set(re.findall(r'\w+',' '.join(r[k] for k in ('entity','predicate','value','context')).lower())); score=len(tokens&words)
            if not tokens or score: out.append((score,r))
        return [r for _,r in sorted(out,key=lambda x:(x[0],x[1]['confidence']),reverse=True)]

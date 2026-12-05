"""Small reproducible synthetic comparison; not a real-world accuracy estimate."""
from engine import Mesh
from impact import impact
from language import extract
from time import perf_counter

def evaluate():
    results=[]
    def run(name, inputs, check):
        m=Mesh(':memory:'); raw=[]; actions=[]
        try:
            t=perf_counter()
            for args in inputs:
                actions.append(m.add(*args)[0]); raw.append(dict(zip(('entity','predicate','value','context','start','source','confidence','depends'),args)))
            elapsed=(perf_counter()-t)*1000
            results.append(dict(scenario=name, memorymesh=bool(check(m,actions)), append_only=bool(check_baseline(name,raw)), engine_ms=round(elapsed,3)))
        finally: m.db.close()
    def fact(v,day='2026-12-01',ctx='prod',weight=.8,src='inventory',attr='runtime',deps=()): return ('A',attr,v,ctx,day,src,weight,deps)
    old=fact('3.10'); new=fact('3.12','2026-12-02',weight=.95)
    run('Current validity',[old,new],lambda m,a:[r['value'] for r in m.retrieve('runtime','prod','2026-12-02')]==['3.12'])
    run('Historical validity',[old,new],lambda m,a:[r['value'] for r in m.retrieve('runtime','prod','2026-12-01')]==['3.10'])
    run('Duplicate merge',[old,fact('3.10',src='second')],lambda m,a:len(m.facts())==1 and a[-1]=='modify')
    run('Context isolation',[old,fact('3.9',ctx='staging')],lambda m,a:[r['value'] for r in m.retrieve('runtime','prod','2026-12-02')]==['3.10'])
    run('Weak evidence rejection',[old,fact('3.11',weight=.1)],lambda m,a:a[-1]=='reject' and len(m.retrieve('runtime','prod','2026-12-02'))==1)
    run('Conflict flag',[old,fact('3.11',weight=.7)],lambda m,a:sum(r['status']=='conflict' for r in m.facts())==2)
    run('Transitive review',[old,fact('legacy',attr='package',deps=(1,)),fact('approved',attr='release',deps=(2,)),new],lambda m,a:len(impact(m.facts(),1))==2 and all(r['status']=='review' for r in m.facts()[1:3]))
    return results

def check_baseline(name,raw):
    # Baseline stores every record and retrieves by attribute/context only.
    retrieved=[r for r in raw if r['predicate']=='runtime' and r['context']=='prod']
    values=[r['value'] for r in retrieved]
    if name=='Current validity': return values==['3.12']
    if name=='Historical validity': return values==['3.10']
    if name=='Duplicate merge': return len(raw)==1
    if name=='Context isolation': return values==['3.10']
    if name=='Weak evidence rejection': return len(retrieved)==1 and any(r.get('status')=='rejected' for r in raw)
    if name=='Conflict flag': return sum(r.get('status')=='conflict' for r in raw)==2
    if name=='Transitive review': return sum(r.get('status')=='review' for r in raw)==2
    raise ValueError(name)

if __name__=='__main__':
    import json
    print(json.dumps(evaluate(),indent=2))

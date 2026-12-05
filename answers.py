"""Conservative extractive QA: explicit entity/attribute matching, no invented facts."""
import re
from collections import defaultdict
from language import expand_query

def tokens(s): return set(re.findall(r'\w+',s.casefold()))

def answer(mesh, question, context, day):
    if not question.strip(): return 'empty', []
    rows=mesh.facts(); q=tokens(question); expanded=tokens(expand_query(question))
    entities={r['entity'] for r in rows if re.search(r'(?<!\w)'+re.escape(r['entity'])+r'(?!\w)',question,re.I)}
    if not entities: return 'clarify', []
    candidates=[r for r in rows if r['entity'] in entities]
    contexts={r['context'] for r in candidates if r['context'] and re.search(r'(?<!\w)'+re.escape(r['context'])+r'(?!\w)',question,re.I)}
    if context and contexts and context.casefold() not in {c.casefold() for c in contexts}: return 'clarify', []
    if not context and len(contexts)==1: context=next(iter(contexts))
    attrs={r['predicate'] for r in candidates if tokens(r['predicate']) <= expanded}
    # Attribute hints are limited to predicates actually stored for the entity.
    hints={'exam date': {'when','date','scheduled'}, 'scheduled date': {'when','date','scheduled'}, 'deadline': {'when','deadline','due'}, 'headquarters': {'where','headquarters'}, 'location': {'where','location'}, 'price': {'price','cost','much'}, 'preference': {'prefer','prefers','preference','favorite'}}
    attrs |= {r['predicate'] for r in candidates if q & hints.get(r['predicate'].casefold(),set())}
    if not attrs: return 'clarify', []
    groups=defaultdict(list)
    for r in mesh.retrieve('',context,day):
        if r['entity'] in entities and r['predicate'] in attrs:
            groups[(r['entity'],r['predicate'],r['context'])].append(r)
    if not groups: return 'missing', []
    return 'ok', list(groups.values())

def summarize(rows):
    values=defaultdict(list)
    for r in rows: values[r['value'].casefold()].append(r)
    ordered=sorted(values.values(),key=lambda rs:max(r['confidence'] for r in rs),reverse=True)
    if len(ordered)>1 or any(r['status']=='conflict' for r in rows): state='Disputed — cannot confirm a single value'
    elif any(r['status']=='review' for r in rows): state='Needs review — dependent evidence may be outdated'
    else: state='Supported by stored evidence (not independently verified)'
    return state,ordered

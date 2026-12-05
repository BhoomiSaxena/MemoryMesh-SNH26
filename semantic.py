"""Lightweight character n-gram TF-IDF ranking, no external model."""
from collections import Counter
import math,re
from language import expand_query
def grams(s):
    s=' '.join(re.findall(r'\w+',s.casefold())); return Counter(s[i:i+3] for i in range(len(s)-2))
def search(mesh,query,context,asof):
    rows=mesh.retrieve('',context,asof)
    if not query.strip(): return rows
    docs=[grams(' '.join(r[k] for k in ('entity','predicate','value','context'))) for r in rows]; q=grams(expand_query(query)); n=len(docs)
    df=Counter(k for d in docs for k in d)
    def vec(d): return {k:(1+math.log(v))*(1+math.log((n+1)/(df[k]+1))) for k,v in d.items()}
    q=vec(q); norm=lambda d: math.sqrt(sum(v*v for v in d.values()))
    out=[]
    for r,d in zip(rows,docs):
        d=vec(d); score=sum(v*d.get(k,0) for k,v in q.items())/(norm(q)*norm(d) or 1)
        if score>0: out.append((score,r))
    return [dict(r,similarity=round(s,3)) for s,r in sorted(out,key=lambda x:(x[0],x[1]['confidence']),reverse=True)]

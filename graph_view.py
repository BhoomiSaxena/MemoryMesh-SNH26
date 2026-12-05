import json
from impact import conflicts

def display_status(row, day):
    if row['status']=='rejected': return 'rejected'
    if row['start']>day: return 'future'
    if row['end'] and row['end']<=day: return 'historical'
    return row['status']

def graph_dot(rows, day, direction="TB"):
    direction = direction if direction in ("TB", "LR") else "TB"
    colors={'valid':'#123e35','review':'#493419','conflict':'#492337','historical':'#334155','rejected':'#334155','future':'#203c70'}
    borders={'valid':'#34d399','review':'#fbbf24','conflict':'#fb7185','historical':'#94a3b8','rejected':'#94a3b8','future':'#60a5fa'}
    q=lambda value: json.dumps(value, ensure_ascii=False)
    parts=['digraph { rankdir=' + direction + '; graph [bgcolor="#111b30", nodesep=0.8, ranksep=1.05, pad=0.25]; node [shape=box, style="rounded,filled", fontcolor="white", fontname="Arial", fontsize=17, penwidth=2, margin="0.24,0.18"]; edge [color="#a5b4fc", fontcolor="#e0e7ff", fontsize=14, penwidth=1.8, arrowsize=0.9];']
    ids={r['id'] for r in rows}
    for r in rows:
        state=display_status(r,day)
        label=f"#{r['id']} | {r['entity']}\n{r['predicate']}: {r['value']}\n{r['context']} · {state}"
        parts.append(f'{q(str(r["id"]))} [label={q(label)}, fillcolor="{colors.get(state,"#334155")}", color="{borders.get(state,"#94a3b8")}"];')
        for dep in json.loads(r['depends']):
            if dep in ids: parts.append(f'{q(str(dep))} -> {q(str(r["id"]))} [label="supports"];')
    for pair in conflicts(rows, day):
        parts.append(f'{q(str(pair["left"]))} -> {q(str(pair["right"]))} [dir=none, style=dashed, color="#fb7185", fontcolor="#fda4af", penwidth=2.2, label="contradicts", constraint=false];')
    for old in rows:
        for new in rows:
            if old['end'] and old['end']==new['start'] and old['value'].casefold()!=new['value'].casefold() and new['status']!='rejected' and all(old[k].casefold()==new[k].casefold() for k in ('entity','predicate','context')):
                parts.append(f'{q(str(old["id"]))} -> {q(str(new["id"]))} [style=dotted, label="next claim"];')
    parts.append('}')
    return '\n'.join(parts)

"""Transparent, local NLP extraction. No external service or invented evidence."""
import re
from datetime import date, datetime

ALIASES={'uses':'runtime','runs':'runtime','runtime':'runtime','python version':'runtime','version':'runtime','located in':'location','works in':'location','location':'location','owned by':'owner','owner':'owner','status':'status'}
def canonical(text):
    t=' '.join(text.casefold().split())
    return ALIASES.get(t,t)

GENERAL_PATTERNS = [
    (r'(.+?)\s+(?:is scheduled for|has been postponed to|was rescheduled to|is rescheduled to)\s+(.+)', 'exam date'),
    (r'(.+?)\s+(?:moved|relocated) its headquarters from .+? to (.+)', 'headquarters'),
    (r'(?:the )?price of (.+?)\s+(?:changed from .+? to|is now|is)\s+(.+)', 'price'),
    (r'(.+?)\s+(?:now )?prefers\s+(.+?)(?: over .+)?', 'preference'),
    (r'(.+?)\s+deadline\s+(?:has changed to|is now|is)\s+(.+)', 'deadline'),
    (r'(.+?)\s+(?:is now located in|moved from .+? to)\s+(.+)', 'location'),
    (r'(.+?)\s+status\s+(?:is now|is|changed to)\s+(.+)', 'status'),
]

def extract(text, default_date=None):
    text=' '.join(text.split()).rstrip('.')
    source=''; context=''; effective=default_date or date.today().isoformat(); explicit=False
    match=re.search(r'\s*,?\s+according to\s+(.+)$',text,re.I)
    if match: source=match[1].strip(); text=text[:match.start()]
    match=re.search(r'\s+on\s+(\d{4}-\d{2}-\d{2}|[A-Za-z]+ \d{1,2},? \d{4})$',text,re.I)
    if match and not re.search(r'\b(?:scheduled|rescheduled|postponed)\s*$', text[:match.start()], re.I):
        raw=match[1].replace(',',''); effective=date.fromisoformat(raw).isoformat() if raw[0].isdigit() else datetime.strptime(raw,'%B %d %Y').date().isoformat(); explicit=True; text=text[:match.start()]
    match=re.search(r'\s+in\s+(production|staging|development|testing)$',text,re.I)
    if match: context=match[1].lower(); text=text[:match.start()]
    for pattern, predicate in GENERAL_PATTERNS:
        general=re.fullmatch(pattern,text,re.I)
        if general:
            entity,value=general.groups()
            entity=re.sub(r'^the\s+', '', entity, flags=re.I)
            if predicate=='exam date' and not re.search(r'\bexam\b',entity,re.I):
                predicate='scheduled date'
            return dict(entity=entity.strip(),predicate=predicate,value=value.strip(),context=context,source=source,start=effective,date_explicit=explicit)
    match=re.fullmatch(r'(.+?)\s+migrated\s+from\s+(.+?)\s+to\s+(.+)',text,re.I)
    if match: entity,old,value=match.groups(); predicate='runtime' if re.match(r'Python\b',value,re.I) else 'version'
    else:
        short=re.fullmatch(r'(.+?)\s+(?:migrated to|upgraded to|switched to|now uses|now runs)\s+(Python\s+.+)',text,re.I)
        if short:
            entity,value=short.groups()
            return dict(entity=entity.strip(),predicate='runtime',value=value.strip(),context=context,source=source,start=effective,date_explicit=explicit)
        match=re.fullmatch(r'(.+?)\s+(uses|runs|works in|is located in|is owned by)\s+(.+)',text,re.I)
        if match: entity,verb,value=match.groups(); predicate=canonical(verb.removeprefix('is '))
        else:
            match=re.fullmatch(r'(.+?)\s*\|\s*(.+?)\s*\|\s*(.+)',text)
            if not match: raise ValueError('Unsupported sentence. Try Entity | attribute | value, or use structured entry.')
            entity,predicate,value=match.groups(); predicate=canonical(predicate)
    return dict(entity=entity.strip(),predicate=predicate,value=value.strip(),context=context,source=source,start=effective,date_explicit=explicit)

WEIGHTS={'verified record':.90,'direct observation':.80,'secondary report':.60,'unverified claim':.30}
def evidence_weight(kind, has_source, has_date):
    return round(WEIGHTS[kind]*(1 if has_source else .65)*(1 if has_date else .85),3)

def expand_query(query):
    words=set(re.findall(r'\w+',query.casefold()))
    groups=[{'runtime','version','uses','runs','python'},{'location','office','located','works'},{'owner','owned','responsible'},{'status','state'}]
    for group in groups:
        if words & group: words |= group
    return ' '.join(sorted(words))

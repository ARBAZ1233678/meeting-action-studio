"""Deterministic, evidence-linked meeting synthesis. No model downloads or network.

Drafts describe candidate findings, not verified minutes. The original review
records stay unchanged; summaries are never silently included in approved exports.
"""
import re

_DECISION = re.compile(r"^(?:we(?:['’]ve| have)?\s+(?:decided|agreed|chose)\s+to\s+|Decision:\s*)", re.I)
_SELF = re.compile(r"^I(?:['’]ll| will| shall| am going to)\s+", re.I)
_GREETING = re.compile(r"^(?:good (?:morning|afternoon|evening)(?: everyone| team)?|hello(?: everyone| team)?|hi(?: everyone| team)?|thank(?:s| you)(?: everyone| team)?)[.!](?:\s+|$)", re.I)
_TINY = re.compile(r"^(?:hi|hello|thanks|thank you|okay|ok|yes|no|bye|goodbye|good morning|good afternoon|good evening)(?: everyone| team)?[.!?]*$", re.I)

def clean_context(text):
    return _GREETING.sub('', text).strip() if not _TINY.fullmatch(text.strip()) else ''

def end(text):
    text=text.strip()
    return text if not text or text[-1] in '.!?' else text+'.'

def quoted(text):
    return '“'+text.strip()+'”'

def reported(row):
    # Preserve uncertain phrasing, pronouns, negation and exact punctuation.
    who=row.get('speaker')
    return (who+' reported: ' if who else 'The transcript states: ')+quoted(row['text'])

def decision_text(row):
    text=row['text']; m=_DECISION.match(text)
    if m and m.end()<len(text):
        return text[m.end():].rstrip('.!?')
    return quoted(text)

def task_text(row):
    text=row['text']; owner=row.get('owner'); m=_SELF.match(text)
    if owner and m and not re.search(r'\b(?:my|me|mine|myself|we|our|us|ours|ourselves|I)\b',text[m.end():],re.I): return end(owner+' will '+text[m.end():])
    # No speculative assignment or inferred deadlines.
    return reported(row)

def unique_ids(rows):
    return list(dict.fromkeys(r['source_id'] for r in rows))

def block(title,text,rows):
    return {'title':title,'text':text,'source_ids':unique_ids(rows)}

def count(n,singular,plural=None):
    return f'{n} {singular if n==1 else (plural or singular+"s")}'

def join_sentences(parts):
    return ' '.join(parts)

def context_text(row):
    t=clean_context(row['text'])
    # Explicit meeting-topic phrasing can be safely converted without inference.
    m=re.match(r"^(?:Today's meeting is about|This is (?=our (?:weekly|monthly|daily|quarterly|annual) ))\s*(.+)$", t, re.I)
    if m:
        topic=re.sub(r'\bour\b','the',m.group(1),flags=re.I)
        return end('The meeting focused on '+topic)
    # Direct assertions without pronoun shifts are kept as source-attributed statements.
    return reported({**row,'text':t})

def build_summaries(turns,result):
    groups={k:result[k] for k in ('actions','decisions','risks','questions')}
    used={r['source_id'] for rows in groups.values() for r in rows}
    context=[{'source_id':t.id,'speaker':t.speaker,'text':t.text} for t in turns if t.id not in used and clean_context(t.text)]
    a,d,r,q=(groups[k] for k in ('actions','decisions','risks','questions'))
    executive=[]; detailed=[]; quick=[]
    if context:
        chosen=context[:3]
        executive.append(block('Discussion & progress',join_sentences(context_text(x) for x in chosen),chosen))
        detailed.append(block('Discussion & progress',join_sentences(context_text(x) for x in context),context))
    if d:
        shown=d[:5]; phrases=[decision_text(x) for x in shown]
        # Only explicit infinitive decisions are joined under the "to" prefix.
        if all(re.match(r"^we(?:['’]ve| have)?\s+(?:decided|agreed|chose)\s+to\s+",x['text'],re.I) for x in shown):
            text='The transcript records decisions to '+('; '.join(phrases))+'.'
        else: text='Decision candidates: '+ '; '.join(quoted(x['text']) for x in shown)+'.'
        if len(d)>len(shown): text+=f' {len(d)-len(shown)} additional decision candidates are in Detailed.'
        executive.append(block('Decisions',text,d))
        quick.append(block('Decisions',count(len(d),'decision candidate')+'. '+reported(d[0]),d))
        detailed.append(block('Decisions',join_sentences(reported(x) for x in d),d))
    if r:
        shown=r[:5]
        text='The analysis flagged '+count(len(r),'risk or issue','risks or issues')+'. '+join_sentences(reported(x) for x in shown)
        if len(r)>len(shown): text+=f' {len(r)-len(shown)} additional risk candidates are in Detailed.'
        executive.append(block('Risks & dependencies',text,r))
        quick.append(block('Risks & dependencies',count(len(r),'risk candidate')+'. '+reported(r[0]),r))
        detailed.append(block('Risks & dependencies',join_sentences(reported(x) for x in r),r))
    if a:
        owners=list(dict.fromkeys(x['owner'] for x in a if x.get('owner')))
        n_owner=sum(bool(x.get('owner')) for x in a); n_due=sum(bool(x.get('deadline')) for x in a)
        text=f'The analysis identified {count(len(a),"action candidate")}; {n_owner} have an extracted owner and {n_due} have an extracted deadline.'
        if owners: text+=' Named owners: '+', '.join(owners)+'.'
        text+=' '+join_sentences(task_text(x) for x in a[:3])
        if len(a)>3: text+=' See Detailed or Actions for the remaining tasks.'
        executive.append(block('Next steps',text,a))
        quick.append(block('Next steps',count(len(a),'action candidate')+f'; {n_due} with deadline phrases. '+task_text(a[0]),a))
        detailed.append(block('Next steps',join_sentences(task_text(x) for x in a),a))
    if q:
        shown=q[:3];text=count(len(q),'open question candidate')+'. '+join_sentences(reported(x) for x in shown)
        if len(q)>len(shown):text+=' More questions are in Detailed.'
        executive.append(block('Open questions',text,q))
        quick.append(block('Open questions',count(len(q),'question candidate')+'. '+reported(q[0]),q))
        detailed.append(block('Open questions',join_sentences(reported(x) for x in q),q))
    if context:
        quick.insert(0,block('Meeting context',context_text(context[0]),context[:1]))
    if not executive:
        fallback=[{'source_id':t.id,'speaker':t.speaker,'text':t.text} for t in turns[:1]]
        b=block('Limited discussion','No substantive classified findings were identified. Review the original transcript.',fallback)
        executive=[b];detailed=[b];quick=[b]
    return {'method':'evidence-linked-template-synthesis','review_status':'draft','executive':executive,'detailed':detailed,'quick':quick}


def provider_summary_views(raw,turns,local_views):
    """Accept optional remote narrative only if all blocks cite real source IDs.

    Citation validation is structural, not a semantic fact check. Keep the full
    local draft as fallback; never change original evidence-review entries.
    """
    if not isinstance(raw,dict): return local_views
    ids={t.id for t in turns}; views={}
    limits={'executive':(6,1800),'detailed':(8,3200),'quick':(5,500)}
    for style,(max_blocks,max_chars) in limits.items():
        rows=raw.get(style)
        if not isinstance(rows,list) or not 1<=len(rows)<=max_blocks:return local_views
        validated=[]
        for row in rows:
            if not isinstance(row,dict):return local_views
            title,text,refs=row.get('title'),row.get('text'),row.get('source_ids')
            if not isinstance(title,str) or not title.strip() or len(title)>80 or not isinstance(text,str) or not text.strip() or len(text)>max_chars:return local_views
            if not isinstance(refs,list) or not refs or len(refs)>300 or any(not isinstance(i,str) or i not in ids for i in refs):return local_views
            validated.append({'title':title.strip(),'text':text.strip(),'source_ids':list(dict.fromkeys(refs))})
        views[style]=validated
    return {'method':'groq-generated-narrative','review_status':'draft',**views}

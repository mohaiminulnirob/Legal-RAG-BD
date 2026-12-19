"""Generate separate, static, offline review packets."""
from html import escape
import json
import mmap
import re

from evaluate import ROOT, csv_data, project, require, source_objectives


def corpus(name, wanted):
    fields = ('act_title','section_id','section_title','section_content','footnotes',
              'source_url','source_file','is_repealed','language')
    found = {}
    with (ROOT/'data/processed'/name).open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data:
        for match in re.finditer(rb'\n  \{\r?\n    "chunk_id": "([^"]+)"', data):
            key = match[1].decode()
            if key in wanted:
                end = data.find(b'\n  }',match.end())
                require(end > 0 and key not in found, key)
                obj = json.loads(data[match.start():end+4])
                found[key] = {k:obj.get(k) for k in fields}
    require(set(found) == wanted, wanted - set(found))
    return found


def html(title, body):
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title>
<style>body{{max-width:900px;margin:auto;padding:2em;font:17px/1.55 system-ui;color:#162f40}}
article{{border-top:2px solid #107366;margin:2em 0}} h2,h3{{color:#125e55}}
a{{color:#125990}} nav a{{display:inline-block;padding:4px}} pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}}
:target{{border-color:#d37512}} @media print{{article{{break-before:page}}}}</style>
<h1 id="top">{title}</h1>{''.join(body)}</html>"""


def review(items, trace):
    nav = '<nav>'+''.join(f'<a href="#{b["query_id"]}">{b["query_id"]}</a>' for b in items)+'</nav>'
    a = ['<p>Independent review pending. Complete A before opening B. Record an independent issue list from the question before expanding each plan.</p>', nav]
    bparts = ['<p>Open only after locking A. These are local corpus snapshots. Check the source, date, scope, amendments and alternative provisions independently. Click a section to inspect it. Use browser Back to return.</p>', nav]
    forms, judgments = [], []
    templates = source_objectives()
    keys = set()
    for r in trace['per_query']:
        keys.update(r['gold_evidence_ids'] + r['baseline_evidence_ids'] + r['adaptive_final_evidence_ids'])
        for call in r['retrieval_cost']['phase14_adaptive']['calls']:
            keys.update(call['chunk_ids'])
    docs = corpus('legal_sections_v2.json',keys)
    original = corpus('legal_sections.json',keys)
    changed = {x for x in keys if docs[x] != original[x]}
    print('Review sections',len(keys),'with differing fields',len(changed))

    def refs(ids, ranked=False):
        entries = []
        for i,k in enumerate(ids,1):
            d = docs[k]
            label = f"{d['act_title']} § {d['section_id']} ({k})"
            entries.append(f'<li><a href="#{escape(k)}">{escape(label)}</a></li>')
        tag = 'ol' if ranked else 'ul'
        return '<'+tag+'>'+''.join(entries)+'</'+tag+'>' if entries else '<p>None recorded.</p>'

    for item,r in zip(items,trace['per_query'],strict=True):
        q = item['query_id']
        question, expected, planned = project(item,r,templates)
        heading = f'<article id="{q}"><a href="#top">Index</a><h2>{q}</h2><p>{escape(question)}</p>'
        a.append(heading+'<details><summary>Inspect objectives and issue labels</summary><h3>Expected</h3>')
        for e,src in zip(expected,item['expected_reasoning_steps'],strict=True):
            a.append(f'<p>E {e.key} · {e.issue} · {escape(e.objective)}. Dependencies {escape(str(src["depends_on"]))}.</p>')
        a.append('<h3>Generated (objective wording reconstructed from planner templates)</h3>')
        for p,src in zip(planned,r['planned_steps'],strict=True):
            a.append(f'<p>S {p.key} · {p.issue} · {escape(p.objective)}. Requirements {escape(str(src["required_evidence_types"]))}.</p>')
        if not expected and not planned:
            a.append('<p>Neither plan contains steps. Is exclusion justified?</p>')
        a.append('<p>Which objectives request the same legal task, scope and conditions? Is any issue missing, merged, too broad or more specific? Explain each pairing independently of labels.</p></details></article>')
        for e in expected or [None]:
            forms.append(dict(query_id=q, expected_id=e.key if e else 'scope', reviewer='',date='',
                              independent_issues='',system_id='',relation='',confidence='',reason='',missing_or_extra=''))
        judgments.append(dict(query_id=q,reviewer='',date='',annotation_adequacy='',required_facts='',
                              alternative_sections='',authorities_and_dates='',retrieved_support_by_step='',
                              justified_response='',disagreements='',notes=''))
        bparts.append(heading+'<h3>Pilot annotation</h3>')
        for s in item['expected_reasoning_steps']:
            bparts.append('<p>'+escape(s['step_id']+' · '+s['issue_type']+' · '+s['objective'])+'</p>')
            bparts.append(refs([x['chunk_id'] for x in s['relevant_evidence']]))
        bparts.append('<p>'+escape(item['expected_outcome']+' · '+item['rationale'])+'</p><p>Requested facts: '+
                      escape(str(item['required_user_facts']))+'</p><h3>Exact alignment check</h3>')
        for s in r['per_step_evidence']:
            bparts.append('<p>'+escape(s['benchmark_step_id']+' → '+str(s['system_step_id'] or 'unmatched'))+'</p>')
        bparts.append('<h3>Baseline ranking</h3>'+refs(r['baseline_evidence_ids'],True))
        for i,c in enumerate(r['retrieval_cost']['phase14_adaptive']['calls'],1):
            bparts.append(f'<h3>Adaptive call {i} · {c["step_id"]}</h3><p>{escape(c["query"])}</p>'+refs(c['chunk_ids'],True))
        bparts.append('<h3>Final adaptive union</h3>'+refs(r['adaptive_final_evidence_ids']))
        bparts.append('<p>Which provisions are necessary, sufficient, outdated, or alternatives? Which facts must be clarified? What response is justified? Record authorities and uncertainty.</p></article>')
    bparts.append('<h2>Section library</h2>')
    for k,d in sorted(docs.items()):
        bparts.append(f'<article id="{escape(k)}"><a href="#top">Index</a><h3>{escape(k)}</h3>')
        for label,doc in [('v2',d)]+([('original',original[k])] if k in changed else []):
            bparts.append(f'<b>{label}</b><pre>'+escape(json.dumps(doc,ensure_ascii=False,indent=2).replace('\\n','\n'))+'</pre>')
        bparts.append('</article>')
    return {'A_objectives.html':html('A · Objective review',a),'A_form.csv':csv_data(forms),
            'B_evidence.html':html('B · Evidence review',bparts),'B_form.csv':csv_data(judgments)}

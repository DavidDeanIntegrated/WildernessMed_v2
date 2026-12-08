"""Render a review package: a Markdown report and a self-contained HTML physician preview.

The preview is one file with no external requests (no fonts, scripts or images from the network), so it opens
from disk and can be shared through any protected channel without exposing source documents. It shows the complete
candidate chapter with each quantity finding highlighted in place, a filterable findings panel, the exact version
under review, and BLANK decision fields. Engineering detail is collapsed out of the reading view.
"""

from __future__ import annotations

import html
import json
import re

STATUS_LABEL = {
    "supported_for_checked_attributes": "Supported (checked attributes)",
    "conflicting": "Conflict",
    "not_established": "Not established",
    "not_evaluated": "Not evaluated",
    "explicit": "Read explicitly",
    "inherited": "Inherited from context",
    "derived": "Derived by rule",
    "ambiguous": "Ambiguous",
    "no_action": "Engineering-resolved",
    "partially_checked": "Partly checked",
    "physician_question": "Question for physician",
    "evidence_work": "Source gap",
    "engineering_repair": "Engineering repair",
    "physician_review_unchecked": "Read: not machine-checked",
}
WORKFLOW_LABEL = {
    "ready_for_physician_review": "Ready for physician review",
    "requires_engineering_repair": "Requires engineering repair",
    "requires_evidence_work": "Requires evidence work",
    "accepted_for_exact_version": "Accepted (exact version)",
    "published": "Published",
}


def _filters(f: dict) -> list[str]:
    tags = [f["kind"]]
    if f["kind"] == "verifier":
        tags.append("verifier")
    ev, it, d = f["evidence"]["status"], f["interpretation"]["status"], f["review"]["disposition"]
    if ev == "conflicting":
        tags.append("conflict")
    if f["kind"] in ("quantity", "preflight") and (ev in ("not_established", "not_evaluated") or it == "ambiguous"):
        tags.append("unresolved")
    if f.get("source_gap"):
        tags.append("gap")
    if d == "no_action":
        tags.append("resolved")
    if d == "partially_checked":
        tags.append("partial")
    tri = (f.get("operator_triage") or {}).get("proposed_disposition")
    if tri:
        tags.append("triaged")
    # Operator triage may take an attribution question out of the default view, never a conflict, a blocking
    # verifier finding or an engineering repair: those always stay in front of the physician.
    must_decide = ev == "conflicting" or d == "engineering_repair" or (f["kind"] == "verifier" and f.get("blocking"))
    if d in ("physician_question", "evidence_work", "engineering_repair") and (
            must_decide or tri not in ("attribution_confirmed", "correction_applied")):
        tags.append("decision")
    if d == "physician_review_unchecked":
        tags.append("unchecked")
    return tags


def report_markdown(result: dict, manifest: dict | None = None) -> str:
    s, c = result["summary"], result["candidate"]
    out = [f"# Review package: {result['topic_id']}", "",
           f"**Status:** {WORKFLOW_LABEL.get(result['workflow_status'], result['workflow_status'])}. "
           "This is a CANDIDATE under review, not accepted and not published.", "",
           "| item | value |", "|---|---|",
           f"| candidate | `{c['path']}` |", f"| candidate sha256 | `{c['sha256']}` |",
           f"| candidate digest (acceptance identity) | `{c['candidate_digest']}` |",
           f"| packet | `{result['packet']['path']}` (`{result['packet']['sha256'][:16]}…`) |"]
    if manifest:
        code = manifest.get("code", {})
        out.append(f"| code | `{code.get('revision')}`{' (dirty)' if code.get('dirty') else ''} |")
    out += ["", "## Summary", "",
            f"- Quantities read: {s['quantities']}. By evidence status: "
            + ", ".join(f"{STATUS_LABEL[k].lower()} {v}" for k, v in s["by_evidence"].items()) + ".",
            "- By interpretation: " + ", ".join(f"{STATUS_LABEL[k].lower()} {v}" for k, v in
                                                s["by_interpretation"].items()) + ".",
            "- By disposition: " + ", ".join(f"{STATUS_LABEL[k].lower()} {v}" for k, v in
                                             s["by_disposition"].items()) + ".",
            f"- Instruction sentences without a quantity (listed, not machine-checked): {s['instructions_unchecked']}.",
            f"- Tables: {s['tables']}. Passage links: {s['links']['located']}/{s['links']['total']} located. "
            f"Sources with a stored artifact: {s['sources']['stored']}/{s['sources']['total']}.",
            f"- Advisory strict gate (documented proposed policy, NOT enforced) would block: "
            f"{s['advisory_gate_would_block']}.", "",
            "## Coverage limits", ""] + [f"- {x}" for x in result["coverage"]["limits"]]
    groups = (("Conflicts", lambda f: f["evidence"]["status"] == "conflicting"),
              ("Questions and unresolved items", lambda f: f["review"]["disposition"] in
               ("physician_question", "engineering_repair") and f["evidence"]["status"] != "conflicting"),
              ("Source gaps", lambda f: f["review"]["disposition"] == "evidence_work"))
    for title, pred in groups:
        items = [f for f in result["findings"] if pred(f)]
        out += ["", f"## {title} ({len(items)})", ""]
        for f in items:
            out.append(f"- **{f['finding_id']}** (line {f['line']}, {f['section'] or 'no section'}) "
                       f"`{f.get('quantity') or f['kind']}`: {f['review']['question']}")
            out.append(f"  - Sentence: {f['sentence'][:300]}")
            for src in f.get("sources", [])[:2]:
                loc = "; ".join(f"{p['link_id']} ({p['status']})" for p in src["passages"]) or src["source_location"]
                out.append(f"  - Claim {src['claim_id']}: {src['statement'][:220]} — {loc}")
            if f["review"]["proposed_correction"]:
                out.append(f"  - Proposed: {f['review']['proposed_correction']['text'][:300]}")
    out += ["", "Every decision field is blank. Passing these checks is not proof of clinical correctness.", ""]
    return "\n".join(out)


_CSS = """
:root{--bg:#fbfaf7;--fg:#1d232a;--muted:#5d6670;--line:#dcd8cf;--card:#fff;--accent:#1f5f8b;
--conf:#b3261e;--unres:#a35c00;--ok:#2e6b3a;--gap:#6b3fa0;--mark:#fff1c2}
@media (prefers-color-scheme:dark){:root{--bg:#15181b;--fg:#e6e3dc;--muted:#a3a9b0;--line:#30353b;--card:#1d2125;
--accent:#7fb6dd;--conf:#f08a80;--unres:#e3a64b;--ok:#7cc48a;--gap:#c4a3f0;--mark:#4a3f12}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 Georgia,serif}
header{padding:16px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg);z-index:5}
.banner{display:inline-block;background:var(--unres);color:#fff;font:600 12px/1 system-ui,sans-serif;
padding:5px 8px;border-radius:4px;letter-spacing:.04em}
h1{font-size:22px;margin:8px 0 4px}.meta{font:13px/1.4 system-ui,sans-serif;color:var(--muted)}
.meta code{font-size:12px}.filters{margin-top:10px;display:flex;flex-wrap:wrap;gap:6px}
.filters button{font:13px system-ui,sans-serif;border:1px solid var(--line);background:var(--card);color:var(--fg);
padding:5px 10px;border-radius:14px;cursor:pointer}.filters button.on{background:var(--accent);color:#fff;
border-color:var(--accent)}
main{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:0}
@media (max-width:900px){main{grid-template-columns:1fr}}
.chapter{padding:16px 24px;border-right:1px solid var(--line);max-width:860px}
.chapter mark{background:var(--mark);color:inherit;padding:0 1px;border-bottom:2px solid var(--line);cursor:pointer}
.chapter mark.conflict{border-bottom-color:var(--conf)}.chapter mark.unresolved{border-bottom-color:var(--unres)}
.chapter mark.resolved{background:transparent;border-bottom:1px dotted var(--ok)}
.chapter a.ins{font:11px system-ui,sans-serif;color:var(--muted);text-decoration:none;vertical-align:super}
.summary h2{font-size:18px}.summary h3{font-size:15px;margin:12px 0 4px}.summary li{font-size:15px}
.chapter table{border-collapse:collapse}.chapter td,.chapter th{border:1px solid var(--line);padding:4px 6px}
.panel{padding:16px;max-height:calc(100vh - 150px);overflow:auto;position:sticky;top:150px}
@media (max-width:900px){.panel{position:static;max-height:none}}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin:0 0 12px;
font:14px/1.5 system-ui,sans-serif}.card.hidden{display:none}.card:target{outline:2px solid var(--accent)}
.card h3{font-size:14px;margin:0 0 6px;display:flex;justify-content:space-between;gap:8px}
.chip{display:inline-block;font-size:11px;padding:2px 7px;border-radius:10px;border:1px solid var(--line);
margin:0 4px 4px 0}.chip.conflicting{color:var(--conf);border-color:var(--conf)}
.chip.not_established,.chip.ambiguous,.chip.not_evaluated{color:var(--unres);border-color:var(--unres)}
.chip.partially_checked{color:var(--accent);border-color:var(--accent)}
.chip.supported_for_checked_attributes,.chip.no_action{color:var(--ok);border-color:var(--ok)}
.chip.evidence_work{color:var(--gap);border-color:var(--gap)}
.q{font-weight:600;margin:8px 0}.ctx{color:var(--muted)}.sent{background:var(--bg);padding:6px 8px;border-radius:4px}
.src{border-left:3px solid var(--line);padding-left:8px;margin:6px 0}.src blockquote{margin:4px 0;font-style:italic}
.triage{border-left:3px solid var(--accent);padding:4px 8px;margin-top:8px;background:var(--bg)}
.decision{border:1px dashed var(--line);border-radius:6px;padding:6px 8px;margin-top:8px;color:var(--muted)}
details{margin-top:6px}summary{cursor:pointer;color:var(--muted);font-size:12px}
pre{white-space:pre-wrap;font-size:11px}sup.cite{font:10px system-ui,sans-serif;color:var(--muted)}.empty{color:var(--muted);font:14px system-ui,sans-serif}
"""

_JS = """
const btns=[...document.querySelectorAll('.filters button')];
function apply(tag){btns.forEach(b=>b.classList.toggle('on',b.dataset.f===tag));
 let n=0;document.querySelectorAll('.card').forEach(c=>{const show=tag==='all'||c.dataset.tags.split(' ').includes(tag);
 c.classList.toggle('hidden',!show);if(show)n++;});document.getElementById('count').textContent=n;
 try{localStorage.setItem('wmos-filter',tag)}catch(e){}}
btns.forEach(b=>b.addEventListener('click',()=>apply(b.dataset.f)));
let start='decision';try{start=localStorage.getItem('wmos-filter')||'decision'}catch(e){}
apply(start);
document.querySelectorAll('mark[data-f]').forEach(m=>m.addEventListener('click',()=>{const c=document.getElementById(m.dataset.f);
 if(c){if(c.classList.contains('hidden'))apply('all');c.scrollIntoView({block:'center'});location.hash=m.dataset.f;}}));
"""


def _summary_html(result: dict) -> str:
    view = result.get("clinical_summary")
    if not view:
        return ""
    by_id = {f["finding_id"]: f for f in result["findings"]}

    def line(text: str, fid: str) -> str:
        f = by_id.get(fid)
        cls = " ".join(_filters(f)) if f else ""
        return f"<li><mark data-f=\"{fid}\" class=\"{cls}\">{html.escape(text)}</mark></li>"

    parts = ["<section class=\"summary\"><h2>Structured summary (as the site renders it)</h2>"]
    for e in view:
        parts.append(f"<h3>{html.escape(e['label'])}"
                     + (f" <span class=\"chip\">{html.escape(e['urgency'])}</span>" if e.get("urgency") else "")
                     + "</h3><ul>")
        for it in e["items"]:
            parts.append(line(f"{it['field'].replace('_', ' ')}: {it['text']}", it["finding_id"]))
        for m in e["medications"]:
            for r in m["regimens"]:
                parts.append(line(r["text"], r["finding_id"]))
        parts.append("</ul>")
    parts.append("</section><hr>")
    return "".join(parts)


def _chapter_html(result: dict) -> str:
    from markdown_it import MarkdownIt

    body = result["body_markdown"]
    marks = []
    for f in result["findings"]:
        if f["kind"] == "quantity" and f["end"] > f["start"]:
            marks.append((f["start"], f["end"], f))
        elif f["kind"] == "instruction" and f["start"] > 0:
            marks.append((f["start"], f["start"], f))
    marks.sort(key=lambda m: (m[0], m[1]))
    pieces, pos, tokens = [], 0, {}
    for n, (a, b, f) in enumerate(marks):
        if a < pos:
            continue
        pieces.append(body[pos:a])
        if b > a:
            tokens[f"WMOSMARKOPEN{n}Z"] = (f"<mark data-f=\"{f['finding_id']}\" class=\"{' '.join(_filters(f))}\" "
                                          f"title=\"{f['finding_id']}\">")
            tokens[f"WMOSMARKCLOSE{n}Z"] = "</mark>"
            pieces += [f"WMOSMARKOPEN{n}Z", body[a:b], f"WMOSMARKCLOSE{n}Z"]
            pos = b
        else:
            tokens[f"WMOSINS{n}Z"] = f"<a class=\"ins\" href=\"#{f['finding_id']}\" title=\"instruction\">▸</a>"
            pieces.append(f"WMOSINS{n}Z")
            pos = a
    pieces.append(body[pos:])
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    out = md.render("".join(pieces))
    for k, v in tokens.items():
        out = out.replace(k, v)
    return re.sub(r"\[@([A-Za-z0-9][\w.-]*)\]", r'<sup class="cite" title="\1">[\1]</sup>', out)


def _card(f: dict) -> str:
    e, it, r = f["evidence"], f["interpretation"], f["review"]
    chips = "".join(f"<span class=\"chip {html.escape(v)}\">{html.escape(STATUS_LABEL.get(v, v))}</span>"
                    for v in (e["status"], it["status"], r["disposition"]))
    rows = []
    if f["kind"] == "quantity":
        rows.append(f"<div><b>Interpretation:</b> {html.escape(STATUS_LABEL.get(it['status'], it['status']))}"
                    + (f" — {html.escape(it['basis'])}" if it.get("basis") else "") + "</div>")
        if e.get("supported_for"):
            rows.append(f"<div><b>Supported for:</b> {html.escape(', '.join(e['supported_for']))}</div>")
        if e.get("conflicting_on"):
            rows.append(f"<div><b>Conflicts on:</b> {html.escape('; '.join(e['conflicting_on']))}</div>")
        if e.get("not_established_for"):
            rows.append(f"<div><b>Not established / not checked:</b> {html.escape('; '.join(e['not_established_for']))}</div>")
    for lim in f.get("coverage_limits", []):
        rows.append(f"<div class=\"ctx\">Coverage limit: {html.escape(lim)}</div>")
    srcs = []
    for s in f.get("sources", [])[:3]:
        ps = "".join(
            f"<div><span class=\"ctx\">{html.escape(p['link_id'])} · {html.escape(p['status'])} · "
            f"{html.escape(', '.join(f'{k}: {v}' for k, v in p['locator'].items() if v))}</span>"
            + (f"<blockquote>{html.escape(p['excerpt'][:500])}</blockquote>" if p.get("excerpt") else "") + "</div>"
            for p in s["passages"])
        loose = (f["kind"] == "quantity" and "strict_dose" not in f["checks"]
                 and f["checks"].get("numeric_preservation", {}).get("matched_claim_id") != s["claim_id"]
                 and "linked_dose" not in f["checks"])
        srcs.append(f"<div class=\"src\">{'<span class=ctx>Nearest packet claim (lexical; may be unrelated)</span><br>' if loose else ''}<b>{html.escape(s['claim_id'])}</b> ({html.escape(s.get('recommendation') or '')}): "
                    f"{html.escape(s['statement'])}<div class=\"ctx\">Sources: {html.escape(', '.join(s['source_ids']))}"
                    f" · {html.escape(s.get('source_location') or '')}</div>{ps}</div>")
    prop = r.get("proposed_correction")
    eng = {k: v for k, v in f["checks"].items()}
    return (f"<article class=\"card\" id=\"{f['finding_id']}\" data-tags=\"{' '.join(_filters(f))}\">"
            f"<h3><span>{html.escape(f.get('quantity') or f['kind'].title())}</span>"
            f"<span class=\"ctx\">{f['finding_id']} · line {f['line'] if f['line'] else '—'}</span></h3>{chips}"
            f"<div class=\"ctx\">{html.escape(f['section'] or '')}</div>"
            + (f"<div class=\"q\">{html.escape(r['question'])}</div>" if r.get("question") else "")
            + f"<div class=\"sent\"><span class=\"ctx\">{html.escape(f['context']['before'][-200:])}</span> "
              f"<b>{html.escape(f['sentence'][:700])}</b> "
              f"<span class=\"ctx\">{html.escape(f['context']['after'][:200])}</span></div>"
            + "".join(rows) + "".join(srcs)
            + (f"<div class=\"triage\"><b>Operator triage</b> <span class=\"ctx\">(proposal by "
               f"{html.escape(f['operator_triage']['by'])}; not a physician decision)</span>: "
               f"<i>{html.escape(f['operator_triage']['proposed_disposition'].replace('_', ' '))}</i> — "
               f"{html.escape(f['operator_triage']['assessment'])}</div>" if f.get("operator_triage") else "")
            + (f"<div><b>Proposed correction:</b> {html.escape(prop['text'])}</div>" if prop else "")
            + ("<div class=\"decision\">Physician decision: <i>(blank — not recorded)</i></div>"
               if r["disposition"] in ("physician_question", "evidence_work") else "")
            + f"<details><summary>Engineering detail</summary><pre>{html.escape(json.dumps(eng, indent=1, default=str)[:4000])}"
              f"</pre></details></article>")


def _verification_line(result: dict) -> str:
    v = result.get("verification")
    if not v:
        return ("<div class=\"meta\"><b>Canonical verification:</b> not attached to this package (no paid "
                "verifier result for this exact version).</div>")
    return (f"<div class=\"meta\"><b>Canonical verification of this exact version:</b> verdict "
            f"<b>{html.escape(str(v['verdict']))}</b>, {v['issues']} finding(s), {v['critical']} critical, publication "
            f"{'allowed' if v['publication_allowed'] else 'not allowed without adjudicated acceptance'} · record "
            f"<code>{html.escape(v['verification_sha256'][:16])}</code>, binding "
            f"<code>{html.escape(v['binding_digest'][:16])}</code> (an AI verifier result, not a physician "
            f"decision)</div>")


def preview_html(result: dict, manifest: dict | None = None, *, title_note: str = "") -> str:
    s, c = result["summary"], result["candidate"]
    findings = result["findings"]
    count = {t: sum(t in _filters(f) for f in findings) for t in
             ("decision", "conflict", "unresolved", "gap", "unchecked", "omission", "verifier", "triaged", "partial", "resolved", "quantity")}
    btn = [("decision", "Needs your decision"), ("conflict", "Conflicts"), ("unresolved", "Unresolved"),
           ("gap", "Source gaps"), ("unchecked", "Not machine-checked"), ("omission", "Packet claims not in chapter"), ("verifier", "Verifier findings"), ("triaged", "Operator-triaged"), ("partial", "Partly checked"), ("resolved", "Engineering-resolved"),
           ("quantity", "All quantities"), ("all", "Everything")]
    buttons = "".join(f"<button data-f=\"{k}\">{html.escape(label)} ({count.get(k, len(findings))})</button>"
                      for k, label in btn)
    code = (manifest or {}).get("code", {})
    cards = "".join(_card(f) for f in findings) or "<p class=\"empty\">No findings.</p>"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Review: {html.escape(result['topic_id'])} (candidate)</title><style>{_CSS}</style></head><body>
<header><span class="banner">DRAFT CANDIDATE — NOT ACCEPTED, NOT PUBLISHED</span>
<h1>{html.escape(result['topic_id'])}{(' — ' + html.escape(title_note)) if title_note else ''}</h1>
<div class="meta">{html.escape(WORKFLOW_LABEL.get(result['workflow_status'], result['workflow_status']))} ·
exact version: candidate <code>{c['sha256'][:16]}</code>, digest <code>{c['candidate_digest'][:16]}</code>,
packet <code>{result['packet']['sha256'][:16]}</code>{(', code <code>' + html.escape(str(code.get('revision'))[:12]) + '</code>') if code else ''} ·
{s['quantities']} quantities ({s['by_evidence']['supported_for_checked_attributes']} supported for checked attributes,
{s['by_evidence']['conflicting']} conflicts, {s['by_evidence']['not_established']} not established) ·
{s['instructions_unchecked']} instructions not machine-checked · checks passing is not proof of clinical correctness</div>
{_verification_line(result)}
<div class="filters">{buttons}<span class="meta" style="align-self:center">showing <b id="count">0</b></span></div>
</header><main><section class="chapter">{_summary_html(result)}{_chapter_html(result)}</section>
<aside class="panel">{cards}
<details><summary>Coverage limits ({len(result['coverage']['limits'])})</summary><ul class="meta">
{''.join(f'<li>{html.escape(x)}</li>' for x in result['coverage']['limits'])}</ul></details></aside></main>
<script>{_JS}</script></body></html>"""

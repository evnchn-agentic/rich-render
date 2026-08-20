#!/usr/bin/env python3
"""
session_render.py — render a Claude Code session JSONL as a CURATED rich-render dashboard
(NOT a transcript dump). Reads like rich-render: each chapter = TL;DR card + agent-authored
highlights (key quotes surfaced as content), with the raw transcript demoted to one collapsed
evidence fold per chapter (tool calls summarised to one-liners). PII/secrets scrubbed.

The deterministic layer (scrub + parse + summarise) lives here; the AGENTIC layer is the
section map (--sections JSON: title / tldr / highlights per operator turn), authored by an
agent that read the scrubbed turns (here: the agent that lived the session).

Usage:
  python3 session_render.py [SESSION.jsonl] -s sections.json -o OUT.html
"""
import sys, os, re, json, html, glob, argparse, datetime

# ── palette (rich-render canonical) ───────────────────────────────────────────
BG="#0d1117"; CARD="#161b22"; BORD="#30363d"; TXT="#e6edf3"; MUT="#8b949e"
BLUE="#79c0ff"; TITLE="#f0f6fc"; GRN="#7ee787"; AMB="#e3b341"; RED="#f85149"; CODE="#0a0e14"

# ── secret / PII scrub (conservative; over-redacts on purpose) ────────────────
LITERALS = ["evnchn:insecure","ISDN3200ExS:insecure","User:Restart24H2","Restart24H2",
            "ISDN3200ExS","ISDN3200"]
EXTRA = []  # populated per-run (this session's own id)
PATTERNS = [
    (re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'), "[IP]"),
    (re.compile(r'\b192\.168[\d.xX]*'), "[IP]"),
    (re.compile(r'\b10\.8\.0[\d.xX]*'), "[IP]"),
    (re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+'), "[EMAIL]"),
    (re.compile(r"sshpass\s+-p\s+'[^']*'"), "sshpass -p '[PW]'"),
    (re.compile(r'\b[\w-]+:insecure\b'), "[CRED]"),
    (re.compile(r'\b(?:sk|pk|key|token|secret|api)[-_][A-Za-z0-9]{12,}\b', re.I), "[KEY]"),
    (re.compile(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b'), "[UUID]"),
    (re.compile(r'claude\.ai/code/session_\w+'), "claude.ai/code/[SESSION]"),
    (re.compile(r'\binsecure\b'), "[PW]"),
]
def scrub(s):
    if not s: return s
    for lit in LITERALS + EXTRA:
        if lit: s = s.replace(lit, "[REDACTED]")
    for rx, repl in PATTERNS: s = rx.sub(repl, s)
    return s

# ── noise stripping ───────────────────────────────────────────────────────────
RX_SYSREM = re.compile(r'<system-reminder>.*?</system-reminder>', re.S)
RX_CMDTAG = re.compile(r'</?command-(message|name)>')
RX_CMDARGS = re.compile(r'<command-args>(.*?)</command-args>', re.S)
def clean_user_text(t):
    if "Base directory for this skill:" in t or "# Using Skills" in t:
        m = re.search(r'name:\s*([\w-]+)', t)
        return None, f"[skill body injected{': '+m.group(1) if m else ''} — collapsed]"
    t = RX_SYSREM.sub('', t)
    name = re.search(r'<command-name>(.*?)</command-name>', t)
    args = RX_CMDARGS.search(t)
    if name or args:                                    # slash-command turn: surface "name args"
        cmd = (name.group(1).strip() if name else "")
        ar  = (args.group(1).strip() if args else "")
        return (f"{cmd} {ar}".strip(), None)
    t = RX_CMDTAG.sub('', t)
    return t.strip(), None

# ── light markdown → html (fences, headers, lists, bold, inline code) ─────────
def md(s):
    s = scrub(s); out=[]; parts=s.split("```")
    for i,p in enumerate(parts):
        if i % 2:
            p = re.sub(r'^\w+\n','',p)
            out.append(f"<pre>{html.escape(p)}</pre>")
        else:
            e = html.escape(p)
            e = re.sub(r'`([^`]+)`', r'<code>\1</code>', e)
            e = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', e)
            e = re.sub(r'(?m)^#{1,4}\s+(.+)$', r'<b>\1</b>', e)       # headers → bold
            e = re.sub(r'(?m)^\s*[-*]\s+(.+)$', r'• \1', e)          # bullets
            e = re.sub(r'(?m)^\s*(\d+)\.\s+(.+)$', r'\1. \2', e)     # ordered (kept)
            out.append(e.replace("\n","<br>"))
    return "".join(out)

def trunc(s,n):
    s=s or ""
    return s if len(s)<=n else s[:n]+f" … [+{len(s)-n} chars]"

# ── tool summarisers (one-liners, no dumps) ───────────────────────────────────
def summ_tool(name, inp):
    if not isinstance(inp,dict): return name
    if name in ("Write","Edit","Read","NotebookEdit"):
        return f"{name} <code>{html.escape(os.path.basename(scrub(inp.get('file_path','?'))))}</code>"
    if name=="Bash":
        return "Bash · " + html.escape(scrub(inp.get("description") or inp.get("command","")[:60]))
    if name=="Skill": return f"Skill <b>{html.escape(inp.get('skill','?'))}</b>"
    if name=="AskUserQuestion":
        qs=inp.get("questions",[]); return f"AskUserQuestion ({len(qs)} q)"
    if name=="SendUserFile":
        return "SendUserFile " + html.escape(", ".join(os.path.basename(f) for f in inp.get("files",[])))
    if name=="WebSearch": return "WebSearch · " + html.escape(scrub(inp.get("query","")[:60]))
    if name=="WebFetch": return "WebFetch · " + html.escape(scrub(inp.get("url","")[:60]))
    if name=="ToolSearch": return "ToolSearch · " + html.escape(inp.get("query","")[:50])
    return html.escape(name)

def summ_result(s):
    s = scrub(s or "")
    first = next((ln for ln in s.splitlines() if ln.strip()), "")
    return html.escape(trunc(first.strip(), 130)) or "(empty)"

# ── parse JSONL (best-effort) ─────────────────────────────────────────────────
def load(path):
    msgs=[]; skipped=0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line=line.strip()
            if not line: continue
            try: d=json.loads(line)
            except Exception: skipped+=1; continue
            if d.get("type") not in ("user","assistant"): continue
            m=d.get("message",{})
            if isinstance(m,dict): msgs.append((d.get("type"),m))
    return msgs, skipped

def blocks_of(m):
    c=m.get("content")
    if isinstance(c,str): return [("text",c)]
    if isinstance(c,list):
        r=[]
        for b in c:
            if not isinstance(b,dict): continue
            bt=b.get("type")
            if bt=="text": r.append(("text",b.get("text","")))
            elif bt=="tool_use": r.append(("tool_use",(b.get("name","tool"),b.get("input",{}))))
            elif bt=="tool_result":
                tc=b.get("content")
                if isinstance(tc,list): tc="".join(x.get("text","") for x in tc if isinstance(x,dict))
                r.append(("tool_result", tc if isinstance(tc,str) else json.dumps(tc)[:300]))
            # thinking intentionally skipped (not exposed by current models)
        return r
    return []

# ── render ────────────────────────────────────────────────────────────────────
def hl(block):
    k=block.get("k","info"); t=md(block.get("text",""))
    if k=="quote":
        return f'<div class="ql"><div class="who">🧑 {html.escape(block.get("who","operator"))}</div>{t}</div>'
    cls={"win":"win","info":"info","fail":"fail","hard":"hard"}.get(k,"info")
    return f'<div class="card {cls}">{t}</div>'

def render(path, out, sections=None):
    msgs, skipped = load(path)
    sections = sections or []
    sid = re.match(r'([0-9a-f]{8}-[0-9a-f-]{20,})', os.path.basename(path))
    if sid: EXTRA.extend([sid.group(1), sid.group(1)[:8]])
    INTERRUPT="[Request interrupted by user]"
    chapters=[]; cur=None; n_user=n_asst=n_tool=0
    for role,m in msgs:
        for bt,val in [(b[0],b[1]) for b in blocks_of(m)]:
            if role=="user" and bt=="text":
                t,note = clean_user_text(val)
                if note:
                    if cur: cur["log"].append(f'<div class="logn">{html.escape(note)}</div>')
                    continue
                if not t: continue
                if t==INTERRUPT or "request interrupted by user" in t.lower():
                    if chapters: chapters[-1]["aborted"]=True   # the prior turn's response was cut short
                    continue                                     # the interrupt itself is not a chapter
                norm=lambda x: re.sub(r'\s+',' ',x).strip()
                if chapters and norm(chapters[-1]["raw"])==norm(t) and not chapters[-1]["has"]:
                    continue                                     # dedup a resent/duplicate turn (whitespace-insensitive)
                n_user+=1
                cur={"raw":t,"log":[],"has":False}; chapters.append(cur)
                cur["log"].append(f'<div class="logu">🧑 {md(trunc(t,700))}</div>')
            elif role=="user" and bt=="tool_result":
                n_tool+=1
                if cur: cur["log"].append(f'<div class="logt">↩ {summ_result(val)}</div>'); cur["has"]=True
            elif role=="assistant" and bt=="text" and val.strip():
                n_asst+=1
                if cur: cur["log"].append(f'<div class="loga">🤖 {md(trunc(val,700))}</div>'); cur["has"]=True
            elif role=="assistant" and bt=="tool_use":
                n_tool+=1; name,inp=val
                if cur: cur["log"].append(f'<div class="logt">🔧 {summ_tool(name,inp)}</div>'); cur["has"]=True

    # demote empty turns (interrupts / unsent-aborted commands) → markers carried to the next real chapter
    def marker(kind, txt):
        if kind=="interrupt":
            snip = f' — was: <i>{html.escape(scrub(trunc(txt,70)))}</i>' if txt and txt!=INTERRUPT else ''
            return f'<div class="mk">✋ interrupted / aborted here{snip}</div>'
        return f'<div class="mk">↩ unsent input: <i>{html.escape(scrub(trunc(txt,80)))}</i></div>'
    real=[]; carry=[]
    for ch in chapters:
        if (not ch["has"]) or ch.get("aborted"):    # no assistant work, or response was interrupted
            k = "interrupt" if ch.get("aborted") or "interrupted" in ch["raw"].lower() else "unsent"
            carry.append(marker(k, ch["raw"])); continue
        ch["markers"]=carry; carry=[]; real.append(ch)
    if carry and real: real[-1]["markers"] = real[-1].get("markers",[]) + carry

    rows=[]; toc=[]
    for idx,ch in enumerate(real):
        sec = sections[idx] if idx<len(sections) else {}
        anchor=f"c{idx+1}"
        title = re.sub(r'§\d+', f'§{idx+1}', sec["title"]) if sec.get("title") \
                else f"§{idx+1} — " + scrub(re.sub(r'\s+',' ',ch['raw'])[:52]) + "…"
        toc.append((anchor,title))
        rows.append(f'<h2 id="{anchor}">{html.escape(title)}</h2>')
        for mk in ch.get("markers",[]): rows.append(mk)
        if sec.get("tldr"): rows.append(f'<div class="card syn"><b>TL;DR &nbsp;</b>{md(sec["tldr"])}</div>')
        for b in sec.get("highlights",[]): rows.append(hl(b))
        rows.append(f'<details class="tx"><summary>📜 Full transcript — {len(ch["log"])} entries (scrubbed)</summary>{"".join(ch["log"])}</details>')
    chapters = real  # for the stat tile

    dispname = scrub(os.path.basename(path))
    toc_html = "".join(f'<li><a href="#{a}">{html.escape(ti)}</a></li>' for a,ti in toc)
    body = "\n".join(rows)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Session render — {html.escape(dispname)}</title>
<style>
body{{background:{BG};color:{TXT};font:14.5px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;margin:0 auto;max-width:900px;padding:24px 14px 80px}}
h1{{font-size:1.35em;color:{TITLE};margin:.2em 0}}
h2{{font-size:1.12em;color:{BLUE};border-bottom:1px solid #21262d;padding-bottom:.3em;margin:2.1em 0 .4em;scroll-margin-top:14px}}
.sub{{color:{MUT};margin:.2em 0 1em;font-size:.9em}}
.card{{background:{CARD};border:1px solid {BORD};border-left:4px solid {AMB};border-radius:8px;padding:11px 15px;margin:.6em 0}}
.card.syn{{border-left-color:{GRN}}} .card.win{{border-left-color:#56d364}} .card.info{{border-left-color:{BLUE}}}
.card.fail{{border-left-color:{RED}}} .card.hard{{border-left-color:{AMB}}}
.ql{{background:#10243a;border:1px solid #1f6feb55;border-left:4px solid {BLUE};border-radius:8px;padding:9px 14px;margin:.6em 0;font-style:italic}}
.ql .who,.logu .who{{font-style:normal}}
.who{{font-size:.74em;color:{MUT};font-weight:700;text-transform:uppercase;letter-spacing:.04em;margin-bottom:.3em}}
.stats{{display:flex;flex-wrap:wrap;gap:10px;margin:1em 0}}
.stat{{background:{CARD};border:1px solid {BORD};border-radius:8px;padding:6px 12px;min-width:78px}}
.stat .n{{font-size:1.3em;font-weight:700;color:{TITLE}}}.stat .k{{color:{MUT};font-size:.76em}}
ol.toc{{margin:.4em 0 0;padding-left:1.3em}} ol.toc li{{margin:.25em 0}} ol.toc a{{text-decoration:none}}
details.tx{{border:1px solid {BORD};border-radius:8px;padding:6px 12px;margin:.6em 0 1.4em;background:#0c1118}}
details.tx summary{{cursor:pointer;color:{MUT};font-weight:600;font-size:.82em}}
.logu,.loga,.logt,.logn{{font-size:.82em;margin:.45em 0;padding-left:.3em;border-left:2px solid #21262d}}
.logu{{color:#cfe3ff}} .loga{{color:{TXT}}} .logt{{color:{MUT};font-family:ui-monospace,monospace;font-size:.78em}}
.logn{{color:{MUT};font-style:italic;text-align:center;border:none}}
.mk{{color:{MUT};font-size:.8em;border:1px dashed {BORD};border-radius:6px;padding:4px 10px;margin:.3em 0;background:#0c1118}}
pre{{background:{CODE};border:1px solid #21262d;border-radius:7px;padding:9px 11px;overflow:auto;font-size:.8em;line-height:1.45;white-space:pre-wrap;word-break:break-word}}
code{{background:#21262d;border-radius:4px;padding:1px 5px;font-size:.9em}} a{{color:{BLUE}}}
</style></head><body>
<h1>🗂️ Session render — loop engineering, end to end</h1>
<p class="sub">{html.escape(dispname)} · rendered {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} · <b>scrubbed</b> (best-effort — eyeball before sharing)</p>
<div class="card info"><b>What this is.</b> A <b>curated</b> walk through one Claude Code session — each chapter is a synthesis (TL;DR + the key moments), not a raw log. The full scrubbed transcript sits in a collapsed fold under each chapter, with tool calls reduced to one-liners. Secrets/PII auto-redacted.</div>
<div class="stats">
<div class="stat"><div class="n">{len(chapters)}</div><div class="k">chapters</div></div>
<div class="stat"><div class="n">{n_user}</div><div class="k">operator turns</div></div>
<div class="stat"><div class="n">{n_asst}</div><div class="k">Claude texts</div></div>
<div class="stat"><div class="n">{n_tool}</div><div class="k">tool actions</div></div>
</div>
<div class="card"><b>🧭 The arc</b><ol class="toc">{toc_html}</ol></div>
{body}
</body></html>"""
    with open(out,"w",encoding="utf-8") as f: f.write(doc)
    return n_user,n_asst,n_tool,len(chapters),skipped

def autodetect():
    cwd=os.getcwd().replace("/","-")
    c=sorted(glob.glob(os.path.expanduser(f"~/.claude/projects/{cwd}/*.jsonl")),key=os.path.getmtime,reverse=True)
    return c[0] if c else None

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("jsonl", nargs="?", default=None)
    ap.add_argument("-o","--out", default=os.path.expanduser("~/rich-renders/session-render.html"))
    ap.add_argument("-s","--sections", default=None)
    a=ap.parse_args()
    path=a.jsonl or autodetect()
    if not path or not os.path.exists(path): sys.exit("no jsonl found")
    secs=None
    if a.sections and os.path.exists(a.sections):
        with open(a.sections) as fh: secs=json.load(fh)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    u,asst,tl,ch,sk=render(path,a.out,secs)
    print(f"wrote {a.out}  (chapters={ch} operator={u} claude={asst} tools={tl} skipped={sk})")

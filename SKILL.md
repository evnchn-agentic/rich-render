---
name: rich-render
description: Use when a turn produces a multi-item synthesis (>=5 discrete items that benefit from cross-comparison) — triage, audit, survey, bug-sweep, design-alternatives, research findings, scorecards — and pasting it as raw Markdown in chat would be lower-bandwidth than a glanceable dashboard. Also when the operator says "rich render", "dashboard", "make it a dashboard", or asks to defer a long synthesis out of chat. Produces a single self-contained dark HTML file saved to ~/rich-renders/.
---

# Rich Render

## Overview

A **rich render** is a single self-contained dark-themed HTML+CSS dashboard (no external deps, no build step) saved to `~/rich-renders/<topic>-<date>.html` and delivered via SendUserFile. It carries a multi-item synthesis at far higher information-density-per-glance than a Markdown table, while keeping the inline chat reply terse — the heavy artifact is **deferred** so live back-and-forth doesn't burn tokens on chrome the operator isn't reading.

**Operator-validated** (nicegui 3.13 triage: *"splendid, pretty much no need to go back to it"*). This is a proven house format, not an experiment.

## When to Use

Use when a turn yields **≥5 discrete items that benefit from cross-comparison**:
- PR / issue / notification triage
- Dependency or security audit
- Bug sweeps, finding lists, design-alternative comparisons
- Research syntheses, scorecards, "did X work?" verdict write-ups

Also when the operator explicitly says *rich render / dashboard / defer this out of chat*.

**Don't use for:** <5 items, a single linear answer, a code diff (use the editor), or anything the operator needs to act on inline right now. When in doubt for borderline counts, a terse Markdown reply is fine.

## The recipe (don't deviate from the load-bearing parts)

1. **Copy `template.html`** (in this skill dir) as the scaffold. It already contains the canonical palette and the card/table/stat components.
2. **Run the design pass first** (next section — `frontend-design` shapes the body, `hallmark audit` gates delivery; both are default, not opt-in), then **replace the content** between the `CONTENT` markers, **and** the `<title>` text in `<head>` (it's the one head element you fill). Keep the `<head>` **CSS** intact. Add/remove `<h2>` sections, `.stat` tiles, and table rows freely — the template ships a minimal 2-stat / 2-section example, not a fixed shape; size it to the content. Use a `<details>` block to tuck a plain-language on-ramp, an evidence/diligence trail, or "for agents / the curious" depth out of the main flow (keeps it scannable for a skimmer, complete for a digger).
3. **Lead with the verdict.** Put the one-sentence bottom line in a `.card` at the top, before the supporting sections. Don't bury it.
4. **Save to `~/rich-renders/<topic>-<date>.html`** (create the directory if it doesn't exist — it's the standing home for these). Convention: lowercase-hyphenated slug, then trailing ISO date — `gh-notif-triage-2026-06-22.html`. The shield emoji in the template `<h1>` is a placeholder — swap it for a topic-fitting one or drop it.
5. **Audit, verify, then deliver** — `hallmark audit <file>` first, fix what it lands, then the self-contained check (see below). Inline chat reply stays a 1–3 line markdown summary + "rendered: <path>".

## The design pass (default, not optional)

A rich render is a **designed artifact**, not a fill-in of `template.html`. The template is the *system* — palette, components, self-containment. It is not the *design*. Two renders on two unrelated topics that share the same stat-strip → one table → `<details>` rhythm are one template filled in twice, and that is what makes them read as generated. Both passes below run on **every** render without the operator asking.

### `frontend-design` — before you write the body (Step 2)

Invoke it, and spend its judgement on the axes rich-render leaves free:

- **Structure follows the item set.** Let the content pick the shape: a scored table, a timeline rail, a two-column before/after, a matrix, a ranked list, a severity-grouped stack. `.stats` + one table is *an* option, not the default.
- **One signature element per render** — something that could only belong to this topic: an inline-SVG sparkline of the real numbers, a per-item severity rail, a coverage bar, a dependency chain. Everything around it stays quiet.
- **Typographic scale.** Size, weight, tracking, and vertical rhythm inside the system font stack are yours — build hierarchy with type, not by wrapping everything in another bordered card.
- **Copy.** Name things by the decision the reader is making, not by the pipeline that produced them. No filler.

**What frontend-design does NOT get to change** — say this to it up front or the pass thrashes: the canonical dark palette, self-containment (**no web fonts** — system stack only), and `~/rich-renders/` delivery. Its instinct is to reach for a distinctive display face; deny that and spend the boldness on structure and the signature instead.

### `hallmark audit` — after the body, before delivery (Step 5)

Read-only: it scores the file against the anti-slop list and returns a ranked punch list. Fix what it lands, then re-check. Its cross-cutting disciplines bind here too — the four that bite a dashboard hardest:

- **Honest copy — no invented numbers.** A triage render's entire value is that its counts are real. An unknown stat is `—` with a "to confirm" label, never a plausible-looking figure.
- **Mobile at 320 / 375 / 414 / 768px.** These get read on a phone. No *accidental* page-level horizontal overflow, no two-line clickable text, `minmax(0, 1fr)` on image-bearing tracks. Hallmark's absolute no-horizontal-scroll rule is written for landing pages — here it is scoped: a **contained** x-scroll (a wide comparison table or matrix inside its own `overflow-x:auto` wrapper) is allowed when it preserves a dense comparison that collapsing would destroy. Give that wrapper `tabindex="0"` so it is keyboard-scrollable. Don't crush a matrix to satisfy the letter of the gate.
- **No re-drawn chrome, no italic headers.**
- **Pre-emit six-axis self-critique**, stamped as an HTML comment at the top of the file.

Skip either pass only when the operator says to.

## Load-bearing rules

- **No external dependencies.** No CDN CSS/JS, no web fonts, no `<img src=http…>`. Self-contained means it renders offline, forever. Inline any small SVG; base64 small images only if essential.
- **Dark theme, fixed palette.** bg `#0d1117` · card/surface `#161b22` · borders `#30363d`/`#21262d` · body text `#e6edf3` · muted `#8b949e` · headings & links `#79c0ff` · title `#f0f6fc` · verdict green `#7ee787` (accent `#56d364`) / red `#f85149` / amber `#e3b341` / slate `#adbac7`. These literal values are the invariant; hoisting them into `:root` vars is a common, equally-fine variant — the colors stay constant either way. No light theme.

### Removed: the remote-scroll d-pad (2026-08-27)

Renders up to 2026-08-27 shipped a fixed d-pad plus a `#scroller` wrapper (`body{overflow:hidden}`), working around a Claude-Code-remote-over-Android touch-scroll bug. **Both are gone — don't reintroduce them, and don't copy them out of an old render.** A collision sweep found the fixed d-pad occluding real content at 900px and 375px viewports (`#scroller`'s `padding-bottom` reserved vertical space but nothing horizontal), across all 566 renders in the corpus, and the iOS remote never had the bug in the first place. The template now uses natural document scroll with `overflow-x: clip` on `html, body` — which also settles the old conflict with hallmark's gate 34.

**Old renders still carry it and are left as they are** — this is a going-forward change, not a migration.

### Component → meaning map (the template's class vocabulary)

| Class | Use for |
|---|---|
| `.card .win` (green border) | positive verdict — pass / ship / resolved |
| `.card .fail` (red border) | negative verdict — fail / blocker / close |
| `.card .hard` (amber border) | caveat / hold / open question / irreducible |
| `.card .info` (blue border) | neutral context / methodology |
| `td.g` `td.r` `td.y` `td.s` | table cell green / red / amber / slate-neutral |
| `b.gg` `b.rr` `b.yy` | inline emphasis green / red / amber |
| `.stat` (`.n` number, `.k` label) | hero stat tile in the `.stats` strip |
| `<details>` / `<summary>` | progressive disclosure — plain-language on-ramp, evidence/diligence trail, or "N hidden / for agents" deep-dive; keeps the main flow scannable |

## Verify before declaring done (seeing-is-believing)

Self-contained HTML can't fail to "build", but layout can. The **always-on** check is that it's genuinely self-contained:
```bash
F=~/rich-renders/<file>.html
ls -l "$F"                                        # exists, non-trivial size
grep -Eqi 'src="https?:|href="https?://[^"]*\.css|cdn|googleapis' "$F" \
  && echo "WARN: possible external dependency" || echo "ok: self-contained"
```
Also assert the d-pad did **not** come back in — it is removed, and it is easy to reintroduce by copying an old render as a scaffold:
```bash
grep -Eq '<div id="scrollnav"|function scn\(|<div id="scroller"|#scroller *\{' "$F" \
  && echo "FAIL: d-pad or #scroller wrapper reintroduced — remove it" || echo "ok: natural scroll"
```
Catch **both halves** — the visible d-pad *and* the `#scroller` scroll-container it rode in on. Dropping
the buttons while keeping `html,body{overflow:hidden}` + an absolutely-positioned `#scroller` leaves the
render a nested scroll container, which is the part that actually breaks `position:sticky` and the
mobile gate. Match markup and CSS-rule forms, not bare strings: a render that *discusses* these markers
(a meta-audit quoting `id="scroller"` inside a `<code>` tag) trips a looser grep and reports a d-pad that
isn't there — same false-positive family as grepping a render for `class="stats"`.
If the render has any horizontally-scrolling region, render it at **320 / 375 / 414 / 768px** (Playwright/headless Chrome) and assert `document.body.scrollWidth <= clientWidth` at each — a contained x-scroll is fine, page-level overflow is not.

## Delivery

- **Default = private to the operator.** `SendUserFile` the local path — pass `files` as an **array of strings**: `SendUserFile(files=["~/rich-renders/<file>.html"], caption="…")`. A bare unquoted path is the common first-try mistake and fails `InputValidationError` (the harness retries, but it's a wasted round-trip). Assume not for sharing unless told otherwise.
- **No `SendUserFile` in your toolset** (e.g. running as a subagent)? State the saved path in your final report and let the caller deliver it — don't skip the render.
- **Publishing** (only when asked to share a link): `gh gist create FILE --public --desc "…"`, then the htmlpreview URL `https://htmlpreview.github.io/?https://gist.githubusercontent.com/<user>/<hash>/raw/<file>.html`. Gotchas: `gh gist edit` reads STDIN (`cat f | gh gist edit <id> -f <name>`), `gh gist delete` needs `--yes`. Treat a gist as a single conscious publish — delete & republish rather than edit mid-iteration. Verify `curl -sI <raw_url> | head -1` → `200` before sharing.

## Common mistakes

| Mistake | Fix |
|---|---|
| Filled the template instead of designing the render | Both passes are default: `frontend-design` shapes the body, `hallmark audit` gates delivery |
| Every render is a stat strip plus one table | Structure follows the item set; one signature element per render |
| Let frontend-design pick a web font or a new palette | Palette + self-containment are invariants; spend the boldness on structure |
| Copied an old render as the scaffold and brought the d-pad back | Start from `template.html`; the d-pad and `#scroller` were removed 2026-08-27 |
| Pulled in a CDN (Tailwind, Chart.js, a font) | Self-contained only; inline everything |
| Buried the verdict at the bottom | Lead with a `.card` one-liner up top |
| Pasted the full HTML into chat | Defer it — `SendUserFile` + a terse summary line |
| Light theme / random colors | Use the canonical dark palette |
| Saved to cwd or `/tmp` | Always `~/rich-renders/<topic>-<date>.html` |

## Origin

This is a **captured living standard**, not a format invented up front. It was distilled from a large corpus of real rich-renders produced across day-to-day Claude Code use — the format earned its place by repetition. This file just writes the grammar down so an agent can reproduce it in a few hundred tokens instead of re-deriving it from a pile of samples.

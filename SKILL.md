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

1. **Copy `template.html`** (in this skill dir) as the scaffold. It already contains the canonical palette, card/table/stat components, and the mandatory d-pad.
2. **Replace the content** between the `CONTENT` markers, **and** the `<title>` text in `<head>` (it's the one head element you fill). Keep the `<head>` **CSS**, the `#scroller` wrapper, and the d-pad block intact. Add/remove `<h2>` sections, `.stat` tiles, and table rows freely — the template ships a minimal 2-stat / 2-section example, not a fixed shape; size it to the content.
3. **Lead with the verdict.** Put the one-sentence bottom line in a `.card` at the top, before the supporting sections. Don't bury it.
4. **Save to `~/rich-renders/<topic>-<date>.html`** (the directory exists on the Mac). Convention: lowercase-hyphenated slug, then trailing ISO date — `gh-notif-triage-2026-06-22.html`. The shield emoji in the template `<h1>` is a placeholder — swap it for a topic-fitting one or drop it.
5. **Verify, then deliver** (see below). Inline chat reply stays a 1–3 line markdown summary + "rendered: <path>".

## Load-bearing rules (these break silently on remote if skipped)

- **The d-pad is MANDATORY.** Claude Code remote / Remote Control renders inside a nested viewport: touch-drag scroll is eaten by the outer view, and a wide body makes `position:fixed` mis-resolve off-screen. The fix — already in the template — is: all content inside `#scroller` (`body{overflow:hidden}`), d-pad scrolls `#scroller` programmatically in both axes. **Do not remove `#scroller` or the d-pad**, even for short renders — you don't know the operator's viewport.
- **No external dependencies.** No CDN CSS/JS, no web fonts, no `<img src=http…>`. Self-contained means it renders offline, forever. Inline any small SVG; base64 small images only if essential.
- **Dark theme.** Palette is `--bg #0d1117`, text `#e6edf3`, headings `#79c0ff`, verdict green/red/amber `#7ee787`/`#f85149`/`#e3b341`. Match button colors to the theme if you change it.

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

## Verify before declaring done (seeing-is-believing)

Self-contained HTML can't fail to "build", but the d-pad and layout can. Assert each load-bearing token **independently** — a combined `grep -c` can pass on a render whose d-pad you broke (e.g. dropped the `<script>` but left a comment mentioning `#scroller`). Minimum gate:
```bash
F=~/rich-renders/<file>.html
ls -l "$F"                                        # exists, non-trivial size
for t in 'id="scroller"' 'id="scrollnav"' 'function scn'; do
  grep -q "$t" "$F" && echo "ok: $t" || echo "MISSING: $t"; done
grep -Eqi 'src="https?:|href="https?://[^"]*\.css|cdn|googleapis' "$F" \
  && echo "WARN: possible external dependency" || echo "ok: self-contained"
```
For anything you're unsure of, render at **~390px width** (Playwright/headless Chrome), call `scn(1,0)` / `scn(0,1)`, and confirm `scrollLeft`/`scrollTop` advanced (smooth scroll is async — wait ~500ms) and the d-pad buttons are on-screen. See `rich-render-scroll-buttons.md` in memory for the Playwright recipe.

## Delivery

- **Default = private to the operator.** Just `SendUserFile` the local path; assume not for sharing unless told otherwise.
- **Publishing** (only when asked to share a link): `gh gist create FILE --public --desc "…"`, then the htmlpreview URL `https://htmlpreview.github.io/?https://gist.githubusercontent.com/<user>/<hash>/raw/<file>.html`. Gotchas: `gh gist edit` reads STDIN (`cat f | gh gist edit <id> -f <name>`), `gh gist delete` needs `--yes`. Treat a gist as a single conscious publish — delete & republish rather than edit mid-iteration. Verify `curl -sI <raw_url> | head -1` → `200` before sharing.

## Common mistakes

| Mistake | Fix |
|---|---|
| Dropped the d-pad / `#scroller` "because it's short" | Always keep them — remote viewport is unknown |
| Pulled in a CDN (Tailwind, Chart.js, a font) | Self-contained only; inline everything |
| Buried the verdict at the bottom | Lead with a `.card` one-liner up top |
| Pasted the full HTML into chat | Defer it — `SendUserFile` + a terse summary line |
| Light theme / random colors | Use the canonical dark palette |
| Saved to cwd or `/tmp` | Always `~/rich-renders/<topic>-<date>.html` |

## Related memory (source of truth, more detail)

- `feedback_rich_html_triage_validated.md` — trigger + format validation
- `rich-render-scroll-buttons.md` — full d-pad doctrine + Playwright verify recipe
- `gist-htmlpreview-rich-render-delivery.md` — publishing pipeline + gotchas

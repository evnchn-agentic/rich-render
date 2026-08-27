# rich-render

A Claude Code skill that captures a house style: the **rich render** — a single
self-contained dark-themed HTML dashboard, saved to `~/rich-renders/`, for carrying a
multi-item synthesis (triage / audit / survey / scorecard / research verdict) at higher
information-density-per-glance than raw Markdown, deferred out of the chat stream.

Markdown is fine for prose. But when an output is durable and reference-worthy — a
decision sheet, a comparison, a "did X work?" verdict — a glanceable dark dashboard beats
a wall of Markdown. This skill writes down that format so an agent reproduces it in a few
hundred tokens instead of re-deriving it from samples.

## It's a captured living standard

This wasn't designed up front. It was distilled from a large corpus of real rich-renders
produced across day-to-day Claude Code use — the format earned its place by repetition.
The skill is the grammar, written down: a fixed dark palette, verdict-led cards, dense
comparison tables, a stat strip, progressive-disclosure `<details>` for depth, and a
remote-safe scroll affordance.

## Contents

- `SKILL.md` — the skill: when to use, the recipe, the fixed palette, the component
  vocabulary, the verify gate, and delivery.
- `template.html` — the canonical scaffold. Copy it, replace the content between the
  markers, keep the CSS. Renders offline, no dependencies.

## Removed: the remote-scroll d-pad (2026-08-27)

Earlier versions shipped a fixed d-pad plus a `#scroller` wrapper (`body{overflow:hidden}`),
working around a bug where Claude Code **remote control over Android** intercepted touch-drag
scroll. Both are gone. A collision sweep found the fixed d-pad occluding real content at 900px
and 375px viewports — it reserved vertical space for itself but nothing horizontal — and the
iOS remote never had the interception bug. The template now uses natural document scroll with
`overflow-x: clip`. Renders produced before this date still carry the d-pad; they are left as
they are.

## Install (Claude Code)

```bash
git clone https://github.com/evnchn-agentic/rich-render.git ~/.claude/skills/rich-render
```

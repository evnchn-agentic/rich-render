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
  markers, keep the CSS and the scroll affordance. Renders offline, no dependencies.

## The remote-scroll d-pad (beta)

The template ships a fixed **d-pad** + `#scroller` wrapper. It works around a bug where
Claude Code **remote control over Android** intercepted touch-drag scroll (and a wide body
could push a `position:fixed` element off-screen), which could strand a render unscrollable.
It's **beta / unverified** — the iOS remote app doesn't have the interception bug, so it
can't currently be reproduced or tested here. It's invisible on desktop and harmless, so
the template keeps it by default; drop it if you don't need it. **PRs that verify or refine
it are welcome.**

## Install (Claude Code)

```bash
git clone https://github.com/evnchn-agentic/rich-render.git ~/.claude/skills/rich-render
```

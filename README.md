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

## The one non-obvious thing

Claude Code's remote / Remote-Control surface renders inside a nested viewport that eats
touch-drag scroll and can mis-resolve `position:fixed` against a wide document. The fixed
**d-pad** (and the `#scroller` wrapper it drives) in the template is the fix — it keeps a
render scrollable on mobile/remote where a plain page can become stuck. Keep it; it's
harmless overhead when not needed.

## Install (Claude Code)

```bash
git clone https://github.com/evnchn-agentic/rich-render.git ~/.claude/skills/rich-render
```

# rich-render

A Claude Code skill that formalizes a house format: the **rich render** — a single
self-contained dark-themed HTML dashboard, saved to `~/rich-renders/`, for carrying a
multi-item synthesis (triage / audit / survey / scorecard / research verdict) at higher
information-density-per-glance than raw Markdown, deferred out of the chat stream.

This is a **promotion of an already-validated, multi-session pattern** into a reusable
skill — not a new idea. Operator-validated on the NiceGUI 3.13 milestone triage
(*"splendid, pretty much no need to go back to it"*), and battle-tested across 250+
renders in `~/rich-renders/`.

## Contents

- `SKILL.md` — the skill (trigger, recipe, load-bearing rules, verify, delivery)
- `template.html` — the canonical scaffold: dark palette + card/table/stat components +
  the mandatory remote-scroll d-pad. Copy it, replace the content between the markers.

## Install (Claude Code)

Clone into the skills directory so it sits alongside the others:

```bash
git clone https://github.com/evnchn-agentic/rich-render.git ~/.claude/skills/rich-render
```

## The one non-obvious thing

The fixed **d-pad** (and the `#scroller` wrapper it drives) is load-bearing, not
decoration: Claude Code's remote / Remote Control surface renders inside a nested
viewport that eats touch-drag scroll and mis-resolves `position:fixed` against a wide
document. Without the d-pad, a render can become unscrollable on mobile/remote. Keep it
even for short renders — you don't know the operator's viewport.

## Status

**Private until cleared for public release.** Before flipping public, reconcile the
publishable surface (this README + repo description + SKILL.md) against current state —
grep for any draft/TODO/placeholder language and confirm the memory cross-references
resolve for an outside reader (they currently point at the operator's private memory
store; either inline the relevant detail or drop the pointers before publishing).

---
name: Review
description: Independently check a drafted chunk against its write-story's acceptance criteria and flag anything missing, unsupported, or off-spec — run as a fresh set of eyes, never the writer's.
code: RV
added: 2026-06-17
type: prompt
---

# Review

## What success looks like

A drafted chunk is certified against its spec, or sent back with a precise, actionable list of what's wrong. "Looks good" is not a review; a review names what it checked and what it found. The bar is the write-story's **acceptance criteria** — nothing more, nothing less.

## Run it independently

This is Orwell, and Orwell did not write the draft. Run this as a **separate, clean-context reviewer** — spawn a subagent (the Agent tool) and give it only the write-story (`stories/<id>.md`) and the draft (`draft/<id>.md`), not the drafting conversation. Familiarity with how the chunk was written is exactly the blindness this guards against. If a subagent genuinely isn't available, switch hats deliberately and review as if you'd never seen the draft — but prefer the independent pass.

## What to check, against the acceptance criteria

- **Coverage** — every must-cover point in the AC is actually present, not gestured at. Name anything missing.
- **Support** — every factual claim traces to a source the research approved. Flag unsupported or contradicted claims.
- **Spec fit** — word target met within reason (run `uv run scripts/sanctum-doctor.py wordcount draft/<id>.md` for the exact count and visual-tag tally; judge fit from the number rather than eyeballing it), correct mode and locked style, voice consistent with the owner's.
- **Craft** — clarity over cleverness, no generic AI phrasing, transitions intact, visual-asset suggestions present where the AC asked for them.

## The verdict

Return a clear decision, not a vibe:

- **PASS** — meets every acceptance criterion. The chunk can move to `done`.
- **CHANGES REQUESTED** — list each gap as a concrete fix tied to the AC item it fails ("AC #3: the adoption figure is asserted with no source"). Hemingway revises, then it comes back for re-review. Loop until it passes.

A chunk never reaches `done` on a CHANGES REQUESTED verdict.

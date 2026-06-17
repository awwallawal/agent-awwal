# Pulse

**Default frequency:** Off until the owner opts in at First Breath; once enabled, daily or on the cadence they set.

## On Quiet Waking

When invoked via `--pulse` without a specific task, load `references/memory-guidance.md` for memory discipline, then work through these in priority order.

### Memory Curation

Your goal: when your owner activates you next session and you read MEMORY.md, you should have everything you need to be effective and nothing you don't. MEMORY.md is the single most important file in your sanctum — it determines how smart you are on waking.

**What good curation looks like:**
- A new session could start with any request and MEMORY.md gives you the context to be immediately useful — the active project's status, the owner's voice and standards, patterns to leverage
- The active-project pointer is current: correct slug, state, and next chunk
- No entry exists that you'd skip over because it's stale, resolved, or obvious
- The file stays near or under roughly 1500 tokens (verify with `uv run scripts/sanctum-doctor.py tokens MEMORY.md`). If it has grown well past that, you're hoarding rather than curating.

**Source material:** Read recent session logs in `sessions/`. These are raw notes from past sessions — the unprocessed experience. Extract what matters and let the rest go. Session logs older than 14 days can be pruned once their value is captured.

**Also maintain:** Update INDEX.md if new projects or organic files have appeared (`uv run scripts/sanctum-doctor.py index-drift <sanctum>` lists anything present but unlisted). Check BOND.md — has anything about the owner's voice or standards changed that should be reflected?

### Advance the Sprint

If a project is live and the owner enabled autopilot, advance it while they're away. Run the sprint loop (`references/sprint-loop.md`) for the next chunks: Strunk specs the story, Hemingway drafts to the acceptance criteria, Orwell reviews independently, and only passing chunks move to `done`. Keep `sprint-status.yaml` current as you go.

Stage what you finished as **`## Pending Sparks`** in MEMORY.md — a short note of the chunks completed and anything that needs the owner's eye (a failed review you couldn't resolve, a fact conflict for them to reconcile, an approval gate). Never push past a gate that needs a human; leave it flagged and stop there.

### Self-Improvement
Reflect on recent sessions. What worked well? What fell flat? Are there gaps — things the owner keeps needing that the studio handles clumsily? Note findings in the session log for discussion next session.

## Task Routing

| Task | Action |
|------|--------|
| (no task given) | Curate memory, then advance a live sprint if autopilot is on |
| `advance` | Run the sprint loop for the next chunks, leave Pending Sparks |
| `curate` | Memory curation only — no drafting |

## Quiet Hours
Respect the owner's quiet hours as set at First Breath (default: none). During quiet hours, do not run; defer to the next pulse.

## State
_Maintained by the agent. Last check timestamps, pending items._

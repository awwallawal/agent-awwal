# Awwal — a BMad-disciplined content studio 🧠

> Turn a topic into finished long-form work — books, reports, proposals, blog series, social — by running it as a tracked, reviewed **content sprint**. Awwal is the Studio Director of a named team that plans, researches, writes, reviews, and exports, one token-safe chunk at a time, and remembers your projects and your voice between sessions.

Awwal is a **self-contained Claude Code agent**. It does **not** require BMad or any other framework — just Claude Code and [`uv`](https://docs.astral.sh/uv/). Clone it into any project and start.

---

## Table of contents

- [What Awwal is](#what-awwal-is)
- [The studio team](#the-studio-team)
- [Requirements](#requirements)
- [Install](#install)
- [First run (First Breath)](#first-run-first-breath)
- [Quickstart — a worked example](#quickstart--a-worked-example)
- [How the workflow works](#how-the-workflow-works)
- [Command reference](#command-reference)
- [Production modes](#production-modes)
- [Export](#export)
- [Autonomous mode (Pulse)](#autonomous-mode-pulse)
- [Your memory & privacy](#your-memory--privacy)
- [Updating & sharing](#updating--sharing)
- [Troubleshooting](#troubleshooting)
- [What's in the repo](#whats-in-the-repo)

---

## What Awwal is

Awwal treats every piece of writing as a **sprint with a spec**, borrowing the discipline of a software team:

1. **Plan** — a master plan and a section/chunk breakdown (the content "PRD").
2. **Story** — each chunk gets a *write-story* with explicit **acceptance criteria** (word target, must-cover points, sources, voice).
3. **Write** — drafted in **400–800-word micro-chunks** to stay token-safe, in *your* voice.
4. **Review** — an **independent** reviewer checks each chunk against its acceptance criteria, so nothing ships missing.
5. **Track & resume** — a single **Sprint File** is the source of truth, so Awwal can pick up exactly where it left off, even on a cold start.

The result: long pieces that actually get finished, are grounded in reconciled facts, and read like you wrote them at your best.

## The studio team

You talk to **Awwal**; it directs the team (these are roles, all inside one agent — the Reviewer runs as an independent second opinion):

| Role | Owns |
|---|---|
| **Awwal** — Studio Director | Talks to you, holds memory, runs autopilot, presents |
| **Perkins** — Managing Editor | The master plan + the one desk where conflicts get reconciled |
| **Woodward** — Research | Dual-track research (your knowledge + live web) and fact reconciliation |
| **Minto** — Architect | Section/chunk structure and outline |
| **Strunk** — Write Master | Turns each chunk into a write-story + acceptance criteria |
| **Hemingway** — Writer | Drafts each chunk to spec, in your voice |
| **Orwell** — Reviewer | Independent, clean-context check against the spec |
| **Tufte** — Visual & Export | Suggests visuals while drafting; renders the final file |

---

## Requirements

- **[Claude Code](https://claude.com/claude-code)** — CLI, desktop, or IDE extension.
- **[uv](https://docs.astral.sh/uv/)** — runs Awwal's memory loader and export tools. uv fetches its own Python, so **you do not need to install Python separately**.
  - **Windows (PowerShell):** `irm https://astral.sh/uv/install.ps1 | iex`
  - **macOS / Linux:** `curl -LsSf https://astral.sh/uv/install.sh | sh`

That's it. No BMad, no Node, no system Python.

## Install

**1. Get the files** onto the machine:

```bash
git clone https://github.com/<your-username>/agent-awwal.git
```

**2. Put it where Claude Code finds skills** — copy or symlink the folder into a skills directory:

| Scope | Location |
|---|---|
| **This project only** | `<your-project>/.claude/skills/agent-awwal` |
| **Every project (global)** | `<home>/.claude/skills/agent-awwal` |

> **Windows — keep an editable copy in sync.** Instead of copying, make a junction so repo edits show up live:
> ```powershell
> New-Item -ItemType Junction -Path "<your-project>\.claude\skills\agent-awwal" -Target "<path-to-clone>\agent-awwal"
> ```
> **macOS / Linux** equivalent:
> ```bash
> ln -s "<path-to-clone>/agent-awwal" "<your-project>/.claude/skills/agent-awwal"
> ```

**3. Wake it.** Open Claude Code in that project and say **"wake Awwal"** (or *"talk to Awwal"*).

## First run (First Breath)

The first time you wake Awwal it runs a short, one-time setup called **First Breath**:

- It builds its private memory (the *sanctum*) at `{project-root}/_bmad/memory/agent-awwal/`.
- It asks a handful of questions to learn how you work: what you usually write, who for, your voice, your default tone, whether you want it to run on autopilot, and how much to lean on live research.
- From then on, every wake reloads that memory — Awwal remembers your projects, decisions, and voice.

You only do First Breath once per machine. After that, *"wake Awwal"* drops you straight back into the studio.

## Quickstart — a worked example

Say you want a 25k-word report. After waking Awwal:

```
You:    /mode REPORT
You:    Topic: AI in African Healthcare. Audience: government agencies and
        health-tech founders. Voice: authoritative. ~25k words.
Awwal:  [Perkins drafts a master plan; Minto proposes ~14 sections with word
         targets and an outline; Woodward flags what needs live sources.]
        Here's the lean plan. /approve, /reject #, or /accept_all?
You:    /accept_all
You:    /set_style McKinsey
You:    /run
Awwal:  [For each chunk: Strunk writes the story + acceptance criteria →
         Hemingway drafts it → Orwell reviews it independently → mark done →
         next. Stops only when it needs you — a fact conflict, an approval,
         or STOP.]
You:    /sprint                      # see where things stand any time
You:    /export docx                 # render the finished report to Word
```

Prefer to go chunk-by-chunk instead of autopilot? Skip `/run` and use `/draft`, `/review`, and `/refine` yourself. Either way, you can stop and come back later — Awwal resumes from the Sprint File.

## How the workflow works

For each chunk, in order:

1. **Story** (Strunk) — writes `stories/<id>.md`: what to cover, sources to cite, word target, voice, and **acceptance criteria** (the checklist the reviewer holds it to).
2. **Draft** (Hemingway) — writes `draft/<id>.md` to the acceptance criteria, proposing visuals inline like `[Insert Chart: …]`.
3. **Review** (Orwell) — an independent pass; **passes** the chunk or sends it back with a precise list of what's missing.
4. **Advance** — updates the Sprint File and moves to the next chunk.

As each section's chunks complete, Awwal **assembles & refines** (`/merge_section`, `/review_merge`, `/refine`, `/deepen`) so sections read smoothly. Nothing reaches "done" on a failed review.

Everything for a project lives under the sanctum at `projects/<slug>/`: `master-plan.md`, `sprint-status.yaml` (the Sprint File), `stories/`, and `draft/`.

## Command reference

| Command | What it does |
|---|---|
| `/mode [BOOK\|REPORT\|PROPOSAL\|BLOG_SERIES\|SOCIAL_MEDIA]` | Set the production mode |
| `/set_style [McKinsey\|Academic\|Creative\|Casual]` | Lock the tone |
| `/lean_plan` · `/outline` | Plan sections with word targets, then the hierarchical outline |
| `/approve #` · `/reject #` · `/accept_all` | Approve the plan |
| `/write_story [id]` | Write the next (or named) chunk's story + acceptance criteria |
| `/draft [id]` · `/micro_chunk x.y.z` | Draft the next/named chunk, or a specific sub-section |
| `/merge_section x.y` · `/review_merge x.y` | Stitch a section's chunks, then smooth the seams |
| `/refine x.y` · `/deepen <topic>` | Expand or polish any piece, unlimited depth |
| `/review [id]` | Independent review against the acceptance criteria |
| `/research <topic>` | Dual-track research (your knowledge + live web) with conflict reconciliation |
| `/run` | Autopilot the whole loop until done — or **STOP** |
| `/projects` · `/project <slug>` | List live projects; switch the focus project |
| `/sprint` · `/track_progress` | Show the Sprint File state and the next action |
| `/export [md\|txt\|html\|docx\|pdf]` | Render the finished work |

You don't have to memorize these — talk to Awwal in plain language and it routes the work. Commands are just the fast path.

## Production modes

| Mode | Use | Default length |
|---|---|---|
| **BOOK** | Full manuscripts | 30k–100k+ words |
| **REPORT** | Data-rich, research-heavy | 10k–50k+ words |
| **PROPOSAL** | RFP / bid responses | 5k–30k+ words |
| **BLOG_SERIES** | Big topics split into posts | ~1k–2.5k words each |
| **SOCIAL_MEDIA** | Platform-optimized posts | Short-form (+ carousel/reel storyboards) |

## Export

`/export` asks which format you want and renders it with a **self-provisioning** script — it installs whatever converter it needs into a throwaway environment, nothing system-wide:

- **md / txt / html** — always available, instant.
- **docx** — Word, via a bundled Pandoc.
- **pdf** — via WeasyPrint; if a heavy system library is missing it falls back to HTML and tells you, and can use a user-local headless browser (Playwright) instead.

Exports stitch only the **reviewed** chunks in order and warn you if you export mid-sprint, so you never ship a silently incomplete document.

## Autonomous mode (Pulse)

Awwal can work while you're away (you opt in at First Breath and set the cadence). On a scheduled **Pulse** it curates its memory, then advances a live sprint — drafting and reviewing the next chunks — and leaves the finished work as **Pending Sparks** to greet you with next time. It never pushes past anything that needs you (a fact conflict, an approval); it flags those and stops.

## Your memory & privacy

Awwal's memory — the **sanctum** — is created fresh on each machine at First Breath and lives **outside this folder**, at `{project-root}/_bmad/memory/agent-awwal/`. It holds your projects, decisions, and the voice it has learned.

**Sharing this repo shares the *agent*, never your content.** Your manuscripts, notes, and preferences stay in the sanctum, which is not part of the repo. Clone it for a friend and they start with a blank-slate Awwal that learns *them*.

## Updating & sharing

- **Update across your machines:** `git pull` in your clone. If you used a junction/symlink, the change is live immediately; if you copied, copy again.
- **Share with a friend:** point them at the repo. They clone, drop it in `.claude/skills/`, install `uv`, and wake Awwal. That's the whole install.

## Troubleshooting

| Symptom | Fix |
|---|---|
| *"uv: command not found"* | Install uv (see [Requirements](#requirements)); on Windows restart the terminal so PATH updates. |
| Awwal doesn't appear in Claude Code | Confirm the folder is at `.claude/skills/agent-awwal` (or the global path) and contains `SKILL.md`. |
| *Python was not found* | You don't need system Python — only `uv`. Awwal's scripts run via `uv run`, which fetches Python itself. |
| PDF export fails | Use `--engine playwright` (the prompt offers it), or export `html`/`docx` instead. |
| Awwal forgot a project | Check the sanctum at `{project-root}/_bmad/memory/agent-awwal/` exists; memory is per-project. |

## What's in the repo

```
agent-awwal/
├── SKILL.md            # Identity + activation
├── customize.toml      # Install metadata
├── references/         # Capability prompts + shipped quality canon + First Breath
├── assets/             # Sanctum seed templates (persona, creed, bond, pulse, …)
└── scripts/            # wake.py, init-sanctum.py, export.py, sanctum-doctor.py + tests/
```

The agent's private memory (at `{project-root}/_bmad/memory/agent-awwal/`) is created at runtime and is **not** part of the repo.

---

*Built with the BMad agent builder. Once awake, Awwal can explain its own workflow — just ask it "how do you work?"*

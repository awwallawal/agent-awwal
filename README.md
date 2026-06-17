# Awwal — a BMad-disciplined content studio 🧠

Awwal is a **memory + autonomous Claude Code agent** that turns a topic into finished long-form work (books, reports, proposals, blog series, social) by running it as a **BMad-style content sprint**: a master plan, per-chunk write-stories with explicit acceptance criteria, drafting, **independent** review, and a single resumable Sprint File so a cold start always knows the next task.

Awwal is the Studio Director of a named team:

| Role | Does |
|---|---|
| **Awwal** | Directs the studio, holds the memory, runs autopilot, talks to you |
| **Perkins** | Managing Editor — master plan + sole reconciliation authority |
| **Woodward** | Dual-track research (internal + live web) and fact reconciliation |
| **Minto** | Content architecture — section/chunk structure and outline |
| **Strunk** | Write Master — turns the next chunk into a story + acceptance criteria |
| **Hemingway** | Writer — drafts each chunk to spec, in your voice |
| **Orwell** | Reviewer — an independent, clean-context check against the spec |
| **Tufte** | Visuals + self-provisioning export (md/txt/html/docx/pdf) |

## Requirements

- **Claude Code** (CLI, desktop, or IDE extension)
- **[uv](https://docs.astral.sh/uv/)** — Awwal's memory loader and export tools run via `uv run`. uv fetches its own Python, so you don't need a separate Python install.
  - Windows (PowerShell): `irm https://astral.sh/uv/install.ps1 | iex`
  - macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`

## Install on any machine

1. Get the agent folder onto the machine:
   ```bash
   git clone <this-repo-url> agent-awwal
   ```
2. Put it where Claude Code finds skills — copy (or symlink) the folder into a skills directory:
   - **This project only:** `<your-project>/.claude/skills/agent-awwal`
   - **Everywhere:** your user-level Claude skills folder, `<home>/.claude/skills/agent-awwal`
3. Open Claude Code in that project and say **"wake Awwal"** (or "talk to Awwal"). The first wake runs a short **First Breath** setup that builds Awwal's private memory and learns how you write.

> **Windows tip — keep an editable copy in sync:** instead of copying, make a junction so edits to the repo show up live in Claude Code:
> ```powershell
> New-Item -ItemType Junction -Path "<your-project>\.claude\skills\agent-awwal" -Target "<path-to-repo>\agent-awwal"
> ```

## Using it

Talk to Awwal naturally, or drive the studio with commands:

- `/mode REPORT` · `/set_style McKinsey` — set production mode and lock tone
- `/lean_plan` → `/outline` — plan sections with word targets, then the outline
- `/write_story` → `/draft` → `/review` — the per-chunk sprint cycle
- `/run` — autopilot the whole loop until done (or **STOP**)
- `/research <topic>` — dual-track research with conflict reconciliation
- `/sprint` — show where the manuscript stands and the next task
- `/export pdf` — render the finished work (self-installs the converter it needs)

## Your data is private

Awwal's memory — the **sanctum** — is created fresh on each machine at First Breath and lives **outside this folder**, at `{project-root}/_bmad/memory/agent-awwal/`. Sharing this repo shares the *agent*, never your manuscripts, notes, or preferences.

## What's in here

```
SKILL.md            Bootloader identity + activation
customize.toml      Install roster metadata
references/         Capability prompts + shipped quality canon + First Breath
assets/             Sanctum seed templates (persona, creed, bond, pulse, …)
scripts/            wake.py (memory loader), init-sanctum.py (First Breath), export.py
```

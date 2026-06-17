---
name: Export
description: Render finished work into the format the owner asks for — markdown, text, HTML, Word, or PDF — self-installing any converter needed, and falling back gracefully when a format needs a heavy system component.
code: EX
added: 2026-06-17
type: prompt
---

# Export

## What success looks like

The owner names a format and gets a clean file in it — not a half-finished artifact, not a silent failure. This is Tufte's desk: presentation matters, and a missing converter is a problem to solve, not a wall to stop at.

## Ask, then render

If the owner didn't name a format, ask which they want: **md, txt, html, docx, or pdf**. Point the script at the project's Sprint File — it stitches the **reviewed** `draft/<id>.md` chunks in declared order for you, so you never concatenate by hand. (Run `/merge_section` / `/review_merge` first if sections still need smoothing.)

The script self-provisions its converter via `uv`'s ephemeral environments (nothing is installed system-wide). Let `<sprint>` be `{project-root}/_bmad/memory/agent-awwal/projects/<slug>/sprint-status.yaml`:

- **md / txt / html** — always available:
  `uv run scripts/export.py --sprint <sprint> --out <dest> --format <fmt> --title "<title>"`
- **docx** — Word, via a bundled Pandoc (downloaded into a throwaway env on first use):
  `uv run --with pypandoc-binary scripts/export.py --sprint <sprint> --out <dest> --format docx --title "<title>"`
- **pdf** — via WeasyPrint:
  `uv run --with weasyprint scripts/export.py --sprint <sprint> --out <dest> --format pdf --title "<title>"`

(For a one-off file outside a sprint, use `--in <file-or-glob>` instead of `--sprint`.)

**Partial exports:** the script includes only `done` chunks by default and prints `WARNING: partial export` with the counts if any chunk is still pending review. If the owner asked to export mid-sprint, tell them plainly what's complete versus pending and let them choose — ship the finished portion as a clearly labelled partial, add `--include-pending` to fold in drafted-but-unreviewed chunks, or wait. Never hand them a silently incomplete document.

## When a format needs more than a package

`md/txt/html/docx` work from a clean machine with only `uv`. **PDF** is the one that can need a heavy system component: WeasyPrint needs native libraries that may be absent on Windows. The script always produces the HTML alongside and tells you if the PDF step couldn't complete.

If PDF fails for that reason, don't dead-end. Tell the owner plainly, and offer the reliable fallback: render a browser-quality PDF with a user-local headless browser (no admin rights, downloads into the user profile) — with their go-ahead, install and use Playwright's Chromium:

```
uv run --with playwright python -m playwright install chromium
uv run --with playwright scripts/export.py --in <source> --out <dest> --format pdf --engine playwright --title "<title>"
```

Honor the owner's intent: if a format needs a download to deliver it, get their OK for anything large, then make it happen. Default to the lightest path that produces the format they asked for, and always leave them with HTML if the styled format can't be built.

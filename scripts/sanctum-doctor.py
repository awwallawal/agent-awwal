#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""
Sanctum Doctor — deterministic helpers so the studio reasons over numbers it
didn't have to estimate. Every subcommand emits JSON on stdout; the prompts
decide what to *do* with the result, the script just produces the fact.

    uv run scripts/sanctum-doctor.py tokens MEMORY.md BOND.md
    uv run scripts/sanctum-doctor.py wordcount draft/1.2.md
    uv run scripts/sanctum-doctor.py placeholders <sanctum-dir>
    uv run scripts/sanctum-doctor.py index-drift <sanctum-dir>
    uv run scripts/sanctum-doctor.py sprint <project>/sprint-status.yaml
"""

import argparse
import json
import re
import sys
from pathlib import Path


def estimate_tokens(text: str) -> int:
    """Rough guardrail estimate (~chars/4). Good enough to police a budget."""
    return round(len(text) / 4)


def cmd_tokens(args) -> dict:
    out = {}
    for f in args.files:
        p = Path(f)
        out[p.name] = estimate_tokens(p.read_text(encoding="utf-8")) if p.is_file() else None
    return {"approx_tokens": out, "guardrail": 1500,
            "note": "~chars/4 estimate; for policing the MEMORY.md budget, not exact"}


def cmd_wordcount(args) -> dict:
    p = Path(args.file)
    text = p.read_text(encoding="utf-8") if p.is_file() else ""
    return {
        "file": p.name,
        "words": len(re.findall(r"\S+", text)),
        "visual_tags": len(re.findall(r"\[Insert [^\]]+\]", text)),
    }


def cmd_placeholders(args) -> dict:
    hits = []
    for p in sorted(Path(args.dir).glob("*.md")):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for m in re.findall(r"\{[A-Za-z][^}]*\}", line):
                hits.append({"file": p.name, "line": i, "token": m})
    return {"unresolved_placeholders": hits, "count": len(hits)}


def cmd_index_drift(args) -> dict:
    d = Path(args.dir)
    idx = d / "INDEX.md"
    idx_text = idx.read_text(encoding="utf-8") if idx.is_file() else ""
    present = [p.name for p in sorted(d.iterdir()) if p.name != "INDEX.md"]
    unlisted = [name for name in present if name not in idx_text]
    return {"present": present, "unlisted_in_index": unlisted,
            "index_exists": idx.is_file()}


def cmd_sprint(args) -> dict:
    import yaml
    data = yaml.safe_load(Path(args.sprint).read_text(encoding="utf-8")) or {}
    chunks = data.get("chunks", []) or []
    done = [str(c.get("id")) for c in chunks if str(c.get("state")) == "done"]
    in_review = [str(c.get("id")) for c in chunks if str(c.get("state")) == "in-review"]
    nxt = next((str(c.get("id")) for c in chunks
                if str(c.get("state")) in ("backlog", "changes-requested", "story-ready", "")), None)
    return {
        "project": data.get("project"),
        "mode": data.get("mode"),
        "done": len(done),
        "total": len(chunks),
        "in_review": in_review,
        "next": nxt,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic sanctum/sprint helpers (JSON output).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("tokens", help="approx token counts for files")
    p.add_argument("files", nargs="+")
    p.set_defaults(fn=cmd_tokens)

    p = sub.add_parser("wordcount", help="word count + visual-tag count for a draft")
    p.add_argument("file")
    p.set_defaults(fn=cmd_wordcount)

    p = sub.add_parser("placeholders", help="find unresolved {…} tokens in a sanctum dir")
    p.add_argument("dir")
    p.set_defaults(fn=cmd_placeholders)

    p = sub.add_parser("index-drift", help="files present vs listed in INDEX.md")
    p.add_argument("dir")
    p.set_defaults(fn=cmd_index_drift)

    p = sub.add_parser("sprint", help="done/total/next from a sprint-status.yaml")
    p.add_argument("sprint")
    p.set_defaults(fn=cmd_sprint)

    args = ap.parse_args()
    try:
        result = args.fn(args)
    except FileNotFoundError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

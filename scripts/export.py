#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown", "pyyaml"]
# ///
"""
Export — render stitched markdown into md / txt / html / docx / pdf.

Light formats (md, txt, html) need only this script's declared dependency.
Heavier converters are pulled in at call time via uv's `--with`, so nothing is
installed system-wide:

    uv run scripts/export.py --in draft.md --out out.html --format html
    uv run --with pypandoc-binary scripts/export.py --in draft.md --out out.docx --format docx
    uv run --with weasyprint     scripts/export.py --in draft.md --out out.pdf  --format pdf
    uv run --with playwright     scripts/export.py --in draft.md --out out.pdf  --format pdf --engine playwright

--in accepts a single file or a glob (multiple files are concatenated in sorted
order). On any failure to build a styled format, the HTML is still written next
to --out so the work is never lost.
"""

import argparse
import glob
import json
import sys
from pathlib import Path


def load_markdown(pattern: str) -> str:
    paths = sorted(Path(p) for p in glob.glob(pattern))
    if not paths:
        single = Path(pattern)
        paths = [single] if single.is_file() else []
    if not paths:
        sys.exit(f"No input found for: {pattern}")
    return "\n\n".join(p.read_text(encoding="utf-8") for p in paths)


def load_from_sprint(sprint_path: str, include_pending: bool = False):
    """Stitch a project's draft chunks in Sprint File order.

    Reads sprint-status.yaml, walks its chunks in declared order, and
    concatenates draft/<id>.md for each. By default only `done` chunks are
    included; --include-pending adds drafted-but-unreviewed chunks too. Returns
    (markdown_text, report) where report names what was included, what is still
    pending, and any chunk whose draft file is missing.
    """
    import yaml
    sp = Path(sprint_path)
    data = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
    draft_dir = sp.parent / "draft"
    chunks = data.get("chunks", []) or []

    parts, included, pending, missing = [], [], [], []
    for ch in chunks:
        cid = str(ch.get("id", "")).strip()
        state = str(ch.get("state", "")).strip()
        is_done = state == "done"
        if not is_done and not include_pending:
            pending.append({"id": cid, "state": state})
            continue
        f = draft_dir / f"{cid}.md"
        if f.is_file():
            parts.append(f.read_text(encoding="utf-8"))
            included.append(cid)
        else:
            missing.append(cid)

    report = {
        "project": data.get("project"),
        "total_chunks": len(chunks),
        "included": included,
        "pending": pending,
        "missing": missing,
        "partial": bool(pending) and not include_pending,
    }
    return "\n\n".join(parts), report


def md_to_html(md_text: str, title: str) -> str:
    import markdown  # declared dependency
    body = markdown.markdown(
        md_text, extensions=["extra", "toc", "sane_lists", "tables"]
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  body {{ max-width: 46rem; margin: 3rem auto; padding: 0 1.25rem;
         font: 16px/1.7 -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
         color: #1a1a1a; }}
  h1, h2, h3 {{ line-height: 1.25; margin-top: 2em; }}
  h1 {{ font-size: 2rem; border-bottom: 2px solid #eee; padding-bottom: .3em; }}
  code {{ background: #f4f4f4; padding: .15em .35em; border-radius: 4px; }}
  pre {{ background: #f4f4f4; padding: 1rem; border-radius: 8px; overflow:auto; }}
  blockquote {{ border-left: 4px solid #ddd; margin: 1.2em 0; padding: .2em 1em; color:#555; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ border: 1px solid #ddd; padding: .5em .7em; text-align: left; }}
  img {{ max-width: 100%; }}
</style></head><body>
{body}
</body></html>
"""


def md_to_text(md_text: str) -> str:
    import re
    t = re.sub(r"`{1,3}", "", md_text)
    t = re.sub(r"^#{1,6}\s*", "", t, flags=re.MULTILINE)
    t = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", t)
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    return t


def write_pdf(html: str, out: Path, engine: str) -> None:
    if engine == "playwright":
        from playwright.sync_api import sync_playwright
        tmp = out.with_suffix(".html")
        tmp.write_text(html, encoding="utf-8")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(tmp.resolve().as_uri())
            page.pdf(path=str(out), format="A4",
                     margin={"top": "20mm", "bottom": "20mm",
                             "left": "18mm", "right": "18mm"})
            browser.close()
        tmp.unlink(missing_ok=True)
        return
    # default engine: WeasyPrint
    from weasyprint import HTML
    HTML(string=html).write_pdf(str(out))


def main() -> int:
    ap = argparse.ArgumentParser(description="Render Awwal's work to md/txt/html/docx/pdf.")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--in", dest="inp", help="input markdown file or glob")
    src.add_argument("--sprint", help="path to a project's sprint-status.yaml "
                                       "(stitches reviewed draft chunks in order)")
    ap.add_argument("--include-pending", action="store_true",
                    help="with --sprint, also include drafted-but-unreviewed chunks")
    ap.add_argument("--out", required=True)
    ap.add_argument("--format", required=True,
                    choices=["md", "txt", "html", "docx", "pdf"])
    ap.add_argument("--title", default="Document")
    ap.add_argument("--engine", default="weasyprint",
                    choices=["weasyprint", "playwright"])
    args = ap.parse_args()

    if args.sprint:
        md_text, report = load_from_sprint(args.sprint, args.include_pending)
        print("sprint: " + json.dumps(report), file=sys.stderr)
        if report["partial"]:
            print(f"WARNING: partial export — {len(report['included'])} of "
                  f"{report['total_chunks']} chunks included; "
                  f"{len(report['pending'])} still pending review. "
                  f"This document is INCOMPLETE.", file=sys.stderr)
        if report["missing"]:
            print(f"WARNING: missing draft files for chunks: "
                  f"{', '.join(report['missing'])}", file=sys.stderr)
        if not md_text.strip():
            return _hint("Nothing to export — no completed chunks found in the Sprint File.")
    else:
        md_text = load_markdown(args.inp)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.format == "md":
        out.write_text(md_text, encoding="utf-8")
    elif args.format == "txt":
        out.write_text(md_to_text(md_text), encoding="utf-8")
    elif args.format == "html":
        out.write_text(md_to_html(md_text, args.title), encoding="utf-8")
    elif args.format == "docx":
        try:
            import pypandoc
        except ModuleNotFoundError:
            return _hint("docx needs Pandoc — rerun with: "
                         "uv run --with pypandoc-binary scripts/export.py ...")
        pypandoc.convert_text(md_text, "docx", format="md", outputfile=str(out))
    elif args.format == "pdf":
        html = md_to_html(md_text, args.title)
        try:
            write_pdf(html, out, args.engine)
        except Exception as e:  # noqa: BLE001 — report cleanly, never lose work
            fallback = out.with_suffix(".html")
            fallback.write_text(html, encoding="utf-8")
            print(f"PDF step failed ({args.engine}): {e}", file=sys.stderr)
            print(f"Wrote HTML fallback: {fallback}", file=sys.stderr)
            print("For a reliable PDF on Windows, retry with the Playwright "
                  "engine:\n  uv run --with playwright python -m playwright "
                  "install chromium\n  uv run --with playwright "
                  "scripts/export.py ... --format pdf --engine playwright",
                  file=sys.stderr)
            return 4

    print(f"Wrote {out} ({args.format})")
    return 0


def _hint(msg: str) -> int:
    print(msg, file=sys.stderr)
    return 3


if __name__ == "__main__":
    raise SystemExit(main())

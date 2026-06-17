#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown"]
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True, help="input file or glob")
    ap.add_argument("--out", required=True)
    ap.add_argument("--format", required=True,
                    choices=["md", "txt", "html", "docx", "pdf"])
    ap.add_argument("--title", default="Document")
    ap.add_argument("--engine", default="weasyprint",
                    choices=["weasyprint", "playwright"])
    args = ap.parse_args()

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

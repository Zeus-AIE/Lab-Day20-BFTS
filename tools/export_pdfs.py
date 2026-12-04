"""Export Lab Day 20 BFTS guideline PDFs (guideline_v0.pdf, guideline_v1.pdf) via Chrome headless."""

from __future__ import annotations

import argparse
import html
import re
import subprocess
import tempfile
from pathlib import Path

BROWSER_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def find_browser() -> Path:
    for p in BROWSER_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError("Chrome/Edge browser executable not found")


def inline_md(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def md_to_html(md_text: str, title: str, compact_one_page: bool = False) -> str:
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    in_ul = False
    in_ol = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        if not stripped:
            close_lists()
            i += 1
            continue

        if stripped == "---":
            close_lists()
            out.append("<hr>")
            i += 1
            continue

        # Table block
        if stripped.startswith("|") and i + 1 < len(lines) and "|" in lines[i + 1] and "---" in lines[i + 1]:
            close_lists()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2  # skip header and separator
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<table><thead><tr>")
            for h in headers:
                out.append(f"<th>{inline_md(h)}</th>")
            out.append("</tr></thead><tbody>")
            for r in rows:
                out.append("<tr>")
                for c in r:
                    out.append(f"<td>{inline_md(c)}</td>")
                out.append("</tr>")
            out.append("</tbody></table>")
            continue

        if stripped.startswith(">"):
            close_lists()
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(inline_md(lines[i].strip().lstrip(">").strip()))
                i += 1
            out.append(f"<blockquote>{'<br>'.join(quote_lines)}</blockquote>")
            continue

        m_h = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if m_h:
            close_lists()
            lvl = len(m_h.group(1))
            out.append(f"<h{lvl}>{inline_md(m_h.group(2))}</h{lvl}>")
            i += 1
            continue

        m_ol = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m_ol:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(2))}</li>")
            i += 1
            continue

        m_ul = re.match(r"^[-*]\s+(.*)$", stripped)
        if m_ul:
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(m_ul.group(1))}</li>")
            i += 1
            continue

        close_lists()
        para = [inline_md(stripped)]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,3}\s|>|\||[-*]\s|\d+\.\s|---$)", lines[i].strip()):
            para.append(inline_md(lines[i].strip()))
            i += 1
        out.append(f"<p>{'<br>'.join(para)}</p>")

    close_lists()

    if compact_one_page:
        page_css = """
        @page { size: A4 portrait; margin: 8mm 10mm; }
        body { font: 9.2pt/1.32 "Segoe UI", system-ui, sans-serif; color: #1f2937; margin: 0; }
        h1 { font-size: 13.5pt; margin: 0 0 4pt; color: #1a3355; border-bottom: 1.5pt solid #2e548a; padding-bottom: 3pt; }
        h2 { font-size: 10.5pt; margin: 7pt 0 3pt; color: #2e548a; }
        p { margin: 2pt 0 4pt; }
        hr { border: 0; border-top: 1px solid #d5deec; margin: 5pt 0; }
        blockquote { margin: 4pt 0; padding: 4pt 8pt; background: #fef2f2; border-left: 3pt solid #c83538; font-size: 8.8pt; }
        ul, ol { margin: 2pt 0 4pt; padding-left: 15pt; }
        li { margin: 1.5pt 0; }
        table { width: 100%; border-collapse: collapse; margin: 3pt 0 5pt; font-size: 8.4pt; }
        th { background: #2e548a; color: #fff; text-align: left; padding: 3.5pt 5pt; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
        td { border: 0.7pt solid #cbd5e1; padding: 3pt 5pt; vertical-align: top; }
        code { font: 600 8pt "Consolas", monospace; background: #e8eef7; color: #1a3355; padding: 0.5pt 3pt; border-radius: 2pt; }
        """
    else:
        page_css = """
        @page { size: A4 portrait; margin: 12mm 14mm; }
        body { font: 10.5pt/1.42 "Segoe UI", system-ui, sans-serif; color: #1f2937; margin: 0; }
        h1 { font-size: 15pt; margin: 0 0 6pt; color: #1a3355; border-bottom: 2pt solid #2e548a; padding-bottom: 4pt; }
        h2 { font-size: 11.5pt; margin: 10pt 0 4pt; color: #2e548a; }
        p { margin: 3pt 0 6pt; }
        hr { border: 0; border-top: 1px solid #d5deec; margin: 8pt 0; }
        blockquote { margin: 6pt 0; padding: 6pt 10pt; background: #f4f7fc; border-left: 3pt solid #2e548a; }
        ul, ol { margin: 3pt 0 6pt; padding-left: 18pt; }
        li { margin: 2pt 0; }
        table { width: 100%; border-collapse: collapse; margin: 5pt 0 8pt; font-size: 9.2pt; }
        th { background: #2e548a; color: #fff; text-align: left; padding: 5pt 6pt; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
        td { border: 0.8pt solid #cbd5e1; padding: 4pt 6pt; vertical-align: top; }
        code { font: 600 8.8pt "Consolas", monospace; background: #e8eef7; color: #1a3355; padding: 1pt 3.5pt; border-radius: 3pt; }
        """

    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{page_css}</style></head><body>
{''.join(out)}
</body></html>"""


def count_pdf_pages(pdf_path: Path) -> int:
    data = pdf_path.read_bytes()
    m = re.search(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data)
    if m:
        return int(m.group(1))
    return len(re.findall(rb"/Type\s*/Page(?!s)\b", data))


def render_html_to_pdf(browser: Path, html_path: Path, pdf_path: Path) -> int:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return count_pdf_pages(pdf_path)


def export_markdown_pdf(browser: Path, md_path: Path, pdf_path: Path, compact_one_page: bool = False) -> int:
    html_str = md_to_html(md_path.read_text(encoding="utf-8"), md_path.stem, compact_one_page=compact_one_page)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html_str)
        tmp_html = Path(tf.name)
    try:
        return render_html_to_pdf(browser, tmp_html, pdf_path)
    finally:
        tmp_html.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--v0", action="store_true", help="Export guideline_v0.pdf (strict 1 page)")
    parser.add_argument("--present", action="store_true", help="Export present.pdf from present_slides.html (strict 5 pages)")
    parser.add_argument("--all", action="store_true", help="Export guideline_v0.pdf, guideline_v1.pdf, and present.pdf")
    args = parser.parse_args()

    browser = find_browser()
    do_v0 = args.v0 or args.all or (not args.v0 and not args.present and not args.all)

    if do_v0:
        v0_pdf = args.workspace / "guideline_v0.pdf"
        pages = export_markdown_pdf(browser, args.workspace / "guideline_v0.md", v0_pdf, compact_one_page=True)
        print(f"Exported {v0_pdf.name}: {pages} page(s), {v0_pdf.stat().st_size} bytes")
        if pages != 1:
            raise RuntimeError(f"guideline_v0.pdf must be exactly 1 page, got {pages}")

    if args.all:
        v1_pdf = args.workspace / "guideline_v1.pdf"
        p1 = export_markdown_pdf(browser, args.workspace / "guideline_v1.md", v1_pdf, compact_one_page=False)
        print(f"Exported {v1_pdf.name}: {p1} page(s), {v1_pdf.stat().st_size} bytes")

    if args.present or args.all:
        pres_html = args.workspace / "present_slides.html"
        if not pres_html.exists():
            raise FileNotFoundError(f"Missing {pres_html}")
        pres_pdf = args.workspace / "present.pdf"
        pp = render_html_to_pdf(browser, pres_html, pres_pdf)
        print(f"Exported {pres_pdf.name}: {pp} page(s), {pres_pdf.stat().st_size} bytes")
        if pp != 5:
            raise RuntimeError(f"present.pdf must be exactly 5 pages, got {pp}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

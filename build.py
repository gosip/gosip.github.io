#!/usr/bin/env python3
"""Build papers.html from papers.yaml and _papers_template.html.
Needs PyYAML (pip install pyyaml). The look is set in the template."""
import datetime
import html
import pathlib
from urllib.parse import urlparse

import yaml

HERE = pathlib.Path(__file__).parent
COLUMNS = {"csp": "CSP", "fpt": "FPT", "other": "Other"}  # topic in papers.yaml: heading
SITES = {"arxiv.org": "arXiv", "hexagonmath.org": "Hexagon", "github.com": "GitHub",
         "eccc.weizmann.ac.il": "ECCC", "doi.org": "DOI"}


def anchor(url, text=None):
    host = urlparse(url).netloc.removeprefix("www.")
    if urlparse(url).scheme not in ("http", "https"):
        raise SystemExit(f"Not a web link: {url}")
    return f'<a href="{html.escape(url)}">{html.escape(text or SITES.get(host, host))}</a>'


def entry(p):
    sites = " | ".join(anchor(u) for u in [p["link"], *p.get("more", [])])
    note = f'<br>\n    <span class="note">{html.escape(p["note"])}</span>' if p.get("note") else ""
    return (f'<li>\n    {anchor(p["link"], p["title"])}<br>\n'
            f'    {html.escape(", ".join(p["authors"]))}<br>\n'
            f'    <span class="info">{p["date"]:%d %b %Y} | {sites}</span>{note}\n</li>')


def main():
    papers = yaml.safe_load((HERE / "papers.yaml").read_text(encoding="utf-8")) or []
    for p in papers:
        missing = {"title", "topic", "authors", "link", "date"} - p.keys()
        if missing or not isinstance(p["date"], datetime.date):
            raise SystemExit(f"Bad entry {p.get('title', p)!r}: missing {missing or 'a YYYY-MM-DD date'}")
        if p["topic"] not in COLUMNS:
            raise SystemExit(f"Unknown topic {p['topic']!r} in {p['title']!r}: use {', '.join(COLUMNS)}")
    papers.sort(key=lambda p: p["date"], reverse=True)
    blocks = []
    for topic, name in COLUMNS.items():
        items = [entry(p) for p in papers if p["topic"] == topic]
        body = "<ul>\n" + "\n".join(items) + "\n</ul>" if items else "<p>Nothing yet.</p>"
        blocks.append(f"<section>\n<h2>{name}</h2>\n{body}\n</section>")
    page = (HERE / "_papers_template.html").read_text(encoding="utf-8")
    mathjax = ('<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>'
               if any("$" in p["title"] for p in papers) else "")
    page = page.replace("{{mathjax}}", mathjax).replace("{{papers}}", "\n\n".join(blocks))
    (HERE / "papers.html").write_text(page, encoding="utf-8")
    print(f"papers.html: {len(papers)} papers")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check a built site before publishing.

Usage: python3 check_site.py <site folder> <editions.json>
Prints ALL CHECKS PASSED and exits 0, or lists every problem and exits 1.
"""
import json
import re
import sys
from pathlib import Path


def main(site, eds_path):
    site = Path(site)
    eds = json.loads(Path(eds_path).read_text(encoding="utf-8"))
    problems = []

    def need(path, what):
        p = site / path
        if not p.is_file():
            problems.append(f"missing {what}: {path}")
            return ""
        return p.read_text(encoding="utf-8", errors="replace")

    home = need("index.html", "home page")
    for p in ("editions/index.html", "launches/index.html", "thanks/index.html", "sitemap.xml", "_redirects",
              "assets/site.css", "assets/site.js", "assets/fonts/cormorant-garamond-latin.woff2", "assets/fonts/inter-latin.woff2"):
        need(p, "file")

    newest = max(eds, key=lambda e: e["date"]) if eds else None
    if newest and newest["title"] not in home:
        problems.append(f"home page does not lead with the newest edition ({newest['city']} {newest['date']})")

    for e in eds:
        page = need(f"editions/{e['city']}-{e['date']}/index.html", "edition page")
        if not page:
            continue
        if 'name="report-request"' not in page or 'data-netlify="true"' not in page:
            problems.append(f"{e['city']} {e['date']}: report form missing or not wired to Netlify")
        pdf = e.get("pdf")
        if pdf and (site / "assets" / pdf).is_file() and f"/assets/{pdf}" not in page:
            problems.append(f"{e['city']} {e['date']}: PDF exists but the page does not offer it")

    if 'name="report-request"' not in home:
        problems.append("home page report form missing")

    # Copy the site itself adds (not edition data) must stay clean.
    shell = re.sub(r"<main>.*</main>", "", home, flags=re.S)
    for w in ("buy", "buyer", "purchase", "money", "cash", "cheapest"):
        if re.search(r"\b%s\b" % w, shell, re.I):
            problems.append(f"banned word in site chrome: {w}")
    if "—" in shell:
        problems.append("em dash in site chrome")

    if problems:
        print("CHECKS FAILED:")
        for p in problems:
            print(" -", p)
        return 1
    print(f"ALL CHECKS PASSED ({len(eds)} editions)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))

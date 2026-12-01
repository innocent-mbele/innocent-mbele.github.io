"""Collect the public files of the site into _site/ (used by GitHub Actions and Cloudflare Pages).

Leaves out the admin service, tools, docs and git files, exactly like the old rsync step.
If data/site.json has "redirect_to" set (for example "https://innocent-mbele.pages.dev"),
also writes _redirect/: a tiny copy of the site where every page sends visitors to the
same page at that address. GitHub Pages publishes _redirect/ when redirect_to is set.

Usage: python3 tools/package_site.py
"""
import json
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
REDIRECT_OUT = ROOT / "_redirect"
SKIP = {".git", ".github", ".gitignore", "admin", "tools", "docs", "_site", "_redirect", "worker", "node_modules"}

REDIRECT_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Innocent Mbele has moved</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({target_js} + location.pathname.replace(/^\\/+/, "/") + location.search + location.hash);</script>
<style>body{{font:16px/1.5 "Segoe UI",system-ui,sans-serif;color:#201f1e;margin:40px 20px}}a{{color:#0e7a6d}}</style>
</head>
<body>
<p>My portfolio has moved to <a href="{url}">{url}</a>.</p>
</body>
</html>
"""


def copy_public():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for item in ROOT.iterdir():
        if item.name in SKIP or item.name.startswith(".git"):
            continue
        if item.is_dir():
            shutil.copytree(item, OUT / item.name)
        else:
            shutil.copy2(item, OUT / item.name)


def write_redirects(target):
    if REDIRECT_OUT.exists():
        shutil.rmtree(REDIRECT_OUT)
    REDIRECT_OUT.mkdir()
    pages = 0
    for page in OUT.rglob("*.html"):
        rel = page.relative_to(OUT).as_posix()
        path = "/" if rel == "index.html" else "/" + (rel[:-len("index.html")] if rel.endswith("/index.html") else rel)
        if rel == "404.html":
            path = "/"
        url = target + path
        dest = REDIRECT_OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(REDIRECT_PAGE.format(url=escape(url), target_js=json.dumps(target)), encoding="utf-8")
        pages += 1
    (REDIRECT_OUT / ".nojekyll").write_text("")
    return pages


def main():
    copy_public()
    site = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
    target = str(site.get("redirect_to", "")).strip().rstrip("/")
    print(f"Public files in {OUT.name}/")
    if target.startswith("https://"):
        print(f"Redirect copy for GitHub Pages in {REDIRECT_OUT.name}/ ({write_redirects(target)} pages) -> {target}")


if __name__ == "__main__":
    main()

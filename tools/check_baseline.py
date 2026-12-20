"""Baseline guard for the built site (offline, no network; November 29, 2026).

    python3 tools/check_baseline.py [--root .]

Fails (exit 1) and lists each problem when:
  1. a sitemap URL has no built page, or the page lacks exactly one self-referencing canonical
     (https://bibliothecacatholica.com, trailing-slash form), or the page is noindex;
  2. a built HTML page carries more or fewer than one GA4 tag `G-HFG445Y1LT`, or any other GA4 ID
     (the verification file is the one exception: it has no tag);
  3. an Amazon link appears anywhere in the site except the generic Kindle help pages in the EPUB guide
     (`tools/guide_pages.py`, AGENTS rule 3);
  4. "tax-deductible" appears in site copy (built pages and the app's scripts and data bundles; hosted texts in
     data/texts/ and the EPUBs, which keep Project Gutenberg's own notices, are not site copy);
  5. the Bookshop affiliate ID 130222 appears on an author page.
A local check for contributors and QA; it is not wired into CI. tools/check_internal_links.py checks internal links.
"""
import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

SITE = 'https://bibliothecacatholica.com'
GA_ID = 'G-HFG445Y1LT'
GA_TAG = 'googletagmanager.com/gtag/js?id=' + GA_ID
NO_TAG = {'google3b007babfa8923a4.html'}  # Search Console verification file
IGNORE = ('node_modules/', 'dist/', '.validate/', 'epub-review/', 'tools/', 'tests/', 'docs/', 'src/', '.github/',
          'data/texts/', 'data/parallel/texts/', 'data/sources/', 'data/structured/', 'pagefind/', 'downloads/')
EPUB_GUIDE = {'guides/epub-on-your-device/index.html', 'data/guides.js'}
KINDLE_HELP = re.compile(r'^https://www\.amazon\.com/(gp/help/customer/display\.html\?nodeId=\w+|sendtokindle(/\w+)?)$')
AMAZON = re.compile(r'''(?:https?:)?//(?:[\w-]+\.)*(?:amazon\.[a-z.]{2,6}|amzn\.(?:to|com|eu)|a\.co)(?:/[^\s"'<>\\)]*)?''', re.I)
TAX = re.compile(r'tax[\s -]*deductible', re.I)
BOOKSHOP_ID = '130222'
CANONICAL = re.compile(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*>', re.I)
HREF = re.compile(r'\bhref=["\']([^"\']*)["\']', re.I)
NOINDEX = re.compile(r'<meta\b[^>]*name=["\']robots["\'][^>]*content=["\'][^"\']*noindex', re.I)
OTHER_GA = re.compile(r'\bG-[A-Z0-9]{8,12}\b')


def tracked(root):
    out = subprocess.run(['git', 'ls-files', '-z'], cwd=root, capture_output=True, check=True).stdout.decode()
    return sorted(p for p in out.split('\0') if p and not p.startswith(IGNORE))


def page_file(root, url):
    """The built file for a sitemap URL, or None."""
    if not url.startswith(SITE + '/'):
        return None
    path = url[len(SITE) + 1:]
    if '#' in path or '?' in path:
        return None
    f = root / (path + 'index.html' if path.endswith('/') or not path else path)
    return f if f.is_file() else None


def check_sitemap(root):
    problems = []
    text = (root / 'sitemap.xml').read_text(encoding='utf-8')
    if '<sitemapindex' in text:  # past 45,000 URLs tools/build_static.py writes an index of sitemap-N.xml files
        parts = [html.unescape(u).rsplit('/', 1)[1] for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', text)]
        missing = [f for f in parts if not (root / f).is_file()]
        problems += [f'sitemap: index names {f}, which is not built' for f in missing]
        text = ''.join((root / f).read_text(encoding='utf-8') for f in parts if f not in missing)
    for url in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', text):
        url = html.unescape(url)
        if '#' in url or '?' in url:
            problems.append(f'sitemap: {url}: hash or query URL')
            continue
        if not (url == SITE + '/' or url.endswith('/') or url.endswith('.html')):
            problems.append(f'sitemap: {url}: not the trailing-slash form')
        f = page_file(root, url)
        if f is None:
            problems.append(f'sitemap: {url}: no built page')
            continue
        page = f.read_text(encoding='utf-8', errors='ignore')
        tags = CANONICAL.findall(page)
        hrefs = [html.unescape(m.group(1)) for t in tags for m in [HREF.search(t)] if m]
        if len(tags) != 1:
            problems.append(f'sitemap: {url}: {len(tags)} canonical tags')
        elif hrefs != [url]:
            problems.append(f'sitemap: {url}: canonical is {hrefs[0] if hrefs else "(no href)"}')
        if NOINDEX.search(page):
            problems.append(f'sitemap: {url}: page is noindex')
    return problems


def check_ga(root, files):
    problems = []
    for rel in files:
        if not rel.endswith('.html'):
            continue
        page = (root / rel).read_text(encoding='utf-8', errors='ignore')
        n = page.count(GA_TAG)
        want = 0 if rel in NO_TAG else 1
        if n != want:
            problems.append(f'ga4: {rel}: {n} {GA_ID} tags (want {want})')
        others = sorted(set(OTHER_GA.findall(page)) - {GA_ID})
        if others:
            problems.append(f'ga4: {rel}: other GA IDs {", ".join(others)}')
    return problems


def site_copy(files):
    return [r for r in files if r.endswith(('.html', '.js', '.json', '.css', '.md', '.txt', '.xml'))]


def check_amazon(root, files):
    problems = []
    for rel in site_copy(files):
        text = (root / rel).read_text(encoding='utf-8', errors='ignore').replace('\\/', '/')
        for m in AMAZON.finditer(text):
            url = html.unescape(m.group(0)).rstrip('.,;')
            if rel in EPUB_GUIDE and KINDLE_HELP.match(url):
                continue
            problems.append(f'amazon: {rel}: {url}')
    return problems


def check_tax(root, files):
    problems = []
    for rel in site_copy(files):
        text = (root / rel).read_text(encoding='utf-8', errors='ignore')
        for m in TAX.finditer(text):
            problems.append(f'tax-deductible: {rel}: …{text[max(0, m.start() - 40):m.end() + 20]}…'.replace('\n', ' '))
    return problems


def check_bookshop(root, files):
    return [f'bookshop: {rel}: affiliate ID {BOOKSHOP_ID} on an author page'
            for rel in files if rel.startswith('author/') and rel.endswith('.html')
            and BOOKSHOP_ID in (root / rel).read_text(encoding='utf-8', errors='ignore')]


def run(root):
    root = Path(root).resolve()
    files = tracked(root)
    return (check_sitemap(root) + check_ga(root, files) + check_amazon(root, files) + check_tax(root, files)
            + check_bookshop(root, files))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=str(Path(__file__).resolve().parents[1]))
    a = ap.parse_args(argv)
    problems = run(a.root)
    for p in problems:
        print('FAIL', p)
    n_html = sum(1 for r in tracked(Path(a.root)) if r.endswith('.html'))
    print(f'baseline: {len(problems)} problem(s); {n_html} pages checked' if problems else f'baseline: ok ({n_html} pages)')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())

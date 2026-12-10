#!/usr/bin/env python3
"""Build a curated, reflowable EPUB 3 and print-ready HTML bundle from a JSON manifest.

Reads a bundle manifest (e.g., data/bundles/lent-2027-sample.json) of verified
public-domain US editions hosted in data/library.json plus original CC BY 4.0
Markdown editorial introductions and study prompts.

Hard guardrails:
  * Fails closed on any edition that is not verified public-domain US
    (rightsBasis in {'pd-date', 'pd-nonrenewal'} or explicit US public-domain
    notice in rights, never link_only, unknown, or CC BY-NC-SA).
  * Extracts primary-source passages verbatim from the hosted data/texts/*.txt
    files and verifies SHA-256 against data/library.json.
  * Rejects em dashes, en dashes, Amazon links, or "tax-deductible" in original
    editorial copy and colophon.
  * Outputs a valid, deterministic EPUB 3 and a print-ready HTML file with
    burgundy, parchment, and gold typography plus the standing Magisterium AI
    verification and affiliate colophon.

Usage:
  python3 tools/build_bundle_epub.py --manifest data/bundles/lent-2027-sample.json [--out .epub-build]
"""
import argparse
import hashlib
import html
import io
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
STAMP = (2027, 2, 10, 0, 0, 0)

COLOPHON_MARKDOWN = (
    "**How I verified this:** Every primary-source quotation in this piece is checked "
    "word for word against the public-domain editions hosted at bibliothecacatholica.com. "
    "For doctrinal context, I cross-checked the theological claims against the Catechism "
    "and Magisterial documents using Magisterium AI (https://www.magisterium.com/pro/micah, "
    "affiliate link, we earn a commission; readers get 25% off Pro)."
)

DISALLOWED_RIGHTS = ("link_only", "unknown", "cc by-nc", "nc-sa", "all rights reserved")
AMAZON_RE = re.compile(r"(?:https?://|\b)(?:[\w-]+\.)*(?:amazon\.[a-z.]{2,6}|amzn\.(?:to|com|eu)|a\.co)(?:/|[\s\"'<>\\)]|$)", re.I)
TAX_RE = re.compile(r"tax[\s\u00a0-]*deductible", re.I)

CSS = """/* Bibliotheca Catholica Bundle Stylesheet: Burgundy, Parchment, and Gold */
:root {
  --bg: #f6f0e2;
  --bg2: #efe6d2;
  --card: #fffaf0;
  --ink: #2a2118;
  --ink2: #5a4b3a;
  --rubric: #8b1e2d;
  --gold: #b8892d;
  --gold-ink: #80601a;
  --line: #e0d3b8;
}
body {
  background-color: #f6f0e2;
  color: #2a2118;
  font-family: "EB Garamond", "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
  font-size: 1.05em;
  line-height: 1.6;
  margin: 0 auto;
  max-width: 42em;
  padding: 1.5em 1.25em;
}
h1, h2, h3 {
  font-family: "Cormorant Garamond", "EB Garamond", Georgia, serif;
  color: #8b1e2d;
  font-weight: 600;
  line-height: 1.25;
}
h1 {
  font-size: 1.9em;
  text-align: center;
  margin: 1.2em 0 0.35em;
  border-bottom: 1px solid #b8892d;
  padding-bottom: 0.35em;
}
h2 {
  font-size: 1.35em;
  margin: 1.5em 0 0.5em;
}
h3 {
  font-size: 1.1em;
  color: #80601a;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin: 1.25em 0 0.4em;
}
p {
  margin: 0 0 0.9em;
}
a {
  color: #8b1e2d;
  text-decoration: underline;
}
.eyebrow {
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 0.78em;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #80601a;
  text-align: center;
  margin-bottom: 0.4em;
}
.subtitle {
  text-align: center;
  color: #5a4b3a;
  font-style: italic;
  margin-bottom: 1.5em;
}
.title-page {
  text-align: center;
  padding: 2.5em 1em;
  border: 1px solid #e0d3b8;
  background-color: #fffaf0;
  margin-bottom: 2em;
}
.passage-box {
  background-color: #efe6d2;
  border-left: 3px solid #8b1e2d;
  padding: 0.9em 1.1em;
  margin: 1.1em 0;
}
.citation {
  font-size: 0.88em;
  color: #5a4b3a;
  margin-top: 0.5em;
}
.prompt-box {
  background-color: #fffaf0;
  border: 1px solid #b8892d;
  padding: 0.9em 1.1em;
  margin: 1.1em 0;
}
.colophon-box {
  background-color: #efe6d2;
  border-top: 2px solid #8b1e2d;
  border-bottom: 2px solid #b8892d;
  padding: 1em 1.2em;
  margin: 1.5em 0;
  font-size: 0.92em;
}
ul, ol {
  margin: 0.5em 0 1em 1.4em;
}
li {
  margin-bottom: 0.35em;
}
@media print {
  body {
    background-color: #ffffff;
    color: #1a1410;
    max-width: none;
    padding: 0.5in;
    font-size: 11pt;
  }
  .day-section {
    page-break-before: always;
  }
  .passage-box, .prompt-box, .colophon-box {
    break-inside: avoid;
  }
  a {
    color: #8b1e2d;
    text-decoration: none;
  }
}
"""


def check_editorial_copy(text, label):
    """Enforce hard copy guardrails on original editorial text."""
    if "\u2014" in text or "\u2013" in text:
        raise ValueError(f"Editorial copy guardrail failed ({label}): em/en dash found")
    if AMAZON_RE.search(text):
        raise ValueError(f"Editorial copy guardrail failed ({label}): Amazon link found")
    if TAX_RE.search(text):
        raise ValueError(f"Editorial copy guardrail failed ({label}): 'tax-deductible' found")


def verify_edition_rights(work, edition):
    """Fail closed unless the edition is verified public_domain_us."""
    basis = (edition.get("rightsBasis") or "").strip().lower()
    rights = (edition.get("rights") or "").strip()
    rights_l = rights.lower()

    for bad in DISALLOWED_RIGHTS:
        if bad in basis or bad in rights_l:
            raise ValueError(
                f"Rights gate failed for {work['id']}/{edition['id']}: disallowed rights ({basis or rights})"
            )

    if basis in ("pd-date", "pd-nonrenewal"):
        return
    if "public domain in the us" in rights_l:
        return

    raise ValueError(
        f"Rights gate failed for {work['id']}/{edition['id']}: not verified public_domain_us "
        f"(rightsBasis={basis!r}, rights={rights!r})"
    )


def inline_md_to_xhtml(text):
    """Convert inline markdown (**bold**, *italic*, [label](url), bare https URLs) to XHTML."""
    tokens = []
    # Match markdown links or bare URLs
    pattern = re.compile(r"(\[[^\]]+\]\(https?://[^)\s]+\)|https?://[^\s,)]+)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            tokens.append(("text", text[pos:m.start()]))
        tok = m.group(0)
        if tok.startswith("["):
            lm = re.match(r"^\[([^\]]+)\]\((https?://[^)\s]+)\)$", tok)
            tokens.append(("link", lm.group(1), lm.group(2)))
        else:
            tokens.append(("link", tok, tok))
        pos = m.end()
    if pos < len(text):
        tokens.append(("text", text[pos:]))

    out = []
    for t in tokens:
        if t[0] == "link":
            out.append(f'<a href="{E(t[2])}">{E(t[1])}</a>')
        else:
            s = E(t[1])
            s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
            s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
            out.append(s)
    return "".join(out)


def md_to_xhtml(md_text):
    """Convert simple Markdown (headings, paragraphs, lists, blockquotes) to XHTML."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    out = []
    para = []
    list_items = []

    def flush_para():
        if para:
            out.append(f"<p>{inline_md_to_xhtml(' '.join(para))}</p>")
            para.clear()

    def flush_list():
        if list_items:
            out.append("<ul>" + "".join(f"<li>{inline_md_to_xhtml(x)}</li>" for x in list_items) + "</ul>")
            list_items.clear()

    for raw in lines:
        line = raw.strip()
        if not line:
            flush_para()
            flush_list()
            continue
        if line.startswith("### "):
            flush_para()
            flush_list()
            out.append(f"<h3>{inline_md_to_xhtml(line[4:])}</h3>")
        elif line.startswith("## "):
            flush_para()
            flush_list()
            out.append(f"<h2>{inline_md_to_xhtml(line[3:])}</h2>")
        elif line.startswith("# "):
            flush_para()
            flush_list()
            out.append(f"<h1>{inline_md_to_xhtml(line[2:])}</h1>")
        elif line.startswith("- "):
            flush_para()
            list_items.append(line[2:])
        else:
            flush_list()
            para.append(line)

    flush_para()
    flush_list()
    return "\n".join(out)


def extract_passage(root, edition, start_marker, end_marker):
    """Extract a verbatim passage from the hosted TXT file and verify SHA-256."""
    rel = edition.get("text")
    if not rel:
        raise ValueError(f"Edition {edition['id']} has no hosted text file")
    path = root / rel
    raw = path.read_bytes()
    if edition.get("sha256") and hashlib.sha256(raw).hexdigest() != edition["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {rel}")
    text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
    i0 = text.find(start_marker)
    if i0 < 0:
        raise ValueError(f"Start marker not found in {rel}: {start_marker!r}")
    i1 = text.find(end_marker, i0)
    if i1 < 0:
        raise ValueError(f"End marker not found in {rel}: {end_marker!r}")
    excerpt = text[i0:i1 + len(end_marker)].strip()
    paragraphs = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", excerpt) if p.strip()]
    return paragraphs


def xhtml_doc(title, body, css_href="style.css"):
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">\n'
        f'<head><meta charset="utf-8"/><title>{E(title)}</title>'
        f'<link rel="stylesheet" type="text/css" href="{E(css_href)}"/></head>\n'
        f'<body>{body}</body></html>\n'
    )


def build_bundle(manifest_path, out_dir):
    manifest_path = Path(manifest_path)
    if not manifest_path.is_absolute():
        manifest_path = ROOT / manifest_path
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    bundle_id = manifest["id"]
    title = manifest["title"]
    subtitle = manifest.get("subtitle", "")
    author = manifest.get("author", "Bibliotheca Catholica")
    rights = manifest.get("rights", "Primary texts: public_domain_us. Editorial notes and prompts: CC BY 4.0.")

    check_editorial_copy(title + " " + subtitle + " " + rights, "manifest metadata")

    lib = json.loads((ROOT / "data/library.json").read_text(encoding="utf-8"))
    works_by_id = {w["id"]: w for w in lib["works"]}

    intro_md = (ROOT / manifest["introMarkdown"]).read_text(encoding="utf-8")
    check_editorial_copy(intro_md, manifest["introMarkdown"])

    docs = []
    title_body = (
        '<section epub:type="titlepage" class="title-page">'
        '<div class="eyebrow">Bibliotheca Catholica</div>'
        f'<h1>{E(title)}</h1>'
        + (f'<p class="subtitle">{E(subtitle)}</p>' if subtitle else '')
        + f'<p>{E(rights)}</p>'
        + '</section>'
        + '<section epub:type="introduction">'
        + md_to_xhtml(intro_md)
        + '</section>'
    )
    docs.append(("title", "title.xhtml", title, xhtml_doc(title, title_body)))

    print_sections = [title_body]

    for idx, day in enumerate(manifest["days"], start=1):
        work_id = day["work"]
        edition_id = day["edition"]
        if work_id not in works_by_id:
            raise ValueError(f"Unknown work ID: {work_id}")
        w = works_by_id[work_id]
        ed = next((x for x in w.get("editions", []) if x["id"] == edition_id), None)
        if ed is None:
            raise ValueError(f"Unknown edition {edition_id} for work {work_id}")

        verify_edition_rights(w, ed)
        paragraphs = extract_passage(ROOT, ed, day["startMarker"], day["endMarker"])

        day_md = (ROOT / day["editorialMarkdown"]).read_text(encoding="utf-8")
        check_editorial_copy(day_md, day["editorialMarkdown"])
        check_editorial_copy(day["dayTitle"] + " " + day["citation"], f"day {idx}")

        passage_html = "".join(f"<p>{E(p)}</p>" for p in paragraphs)
        canon_url = day["canonicalUrl"]
        day_body = (
            f'<section epub:type="chapter" class="day-section">'
            f'<div class="eyebrow">{E(day["liturgicalDay"])}</div>'
            f'<h1>{E(day["dayTitle"])}</h1>'
            f'<div class="passage-box">'
            f'{passage_html}'
            f'<p class="citation">{E(day["citation"])} (<a href="{E(canon_url)}">{E(canon_url)}</a>)</p>'
            f'</div>'
            f'<div class="prompt-box">{md_to_xhtml(day_md)}</div>'
            f'</section>'
        )
        doc_id = f"day{idx:02d}"
        fn = f"{doc_id}.xhtml"
        docs.append((doc_id, fn, day["dayTitle"], xhtml_doc(day["dayTitle"], day_body)))
        print_sections.append(day_body)

    colophon_html = (
        '<section epub:type="colophon" class="colophon-box">'
        '<h2>How to Study With This Companion</h2>'
        + md_to_xhtml(COLOPHON_MARKDOWN)
        + f'<p class="citation">Published by Bibliotheca Catholica (https://bibliothecacatholica.com). {E(rights)}</p>'
        + '</section>'
    )
    docs.append(("colophon", "colophon.xhtml", "How to Study With This Companion",
                 xhtml_doc("How to Study With This Companion", colophon_html)))
    print_sections.append(colophon_html)

    # Validate every XHTML document is well-formed XML
    for did, fn, t, doc in docs:
        ET.fromstring(doc.encode("utf-8"))

    nav = (
        '<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>'
        + "".join(f'<li><a href="{fn}">{E(t)}</a></li>' for did, fn, t, doc in docs)
        + '</ol></nav>'
    )
    navdoc = xhtml_doc("Contents", nav)
    ET.fromstring(navdoc.encode("utf-8"))

    uid = f"urn:bibliotheca-catholica:bundle:{bundle_id}"
    opf = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="en">\n'
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'<dc:identifier id="uid">{E(uid)}</dc:identifier>\n'
        f'<dc:title>{E(title)}</dc:title>\n'
        f'<dc:creator>{E(author)}</dc:creator>\n'
        '<dc:language>en</dc:language>\n'
        f'<dc:rights>{E(rights)}</dc:rights>\n'
        '<dc:publisher>Bibliotheca Catholica</dc:publisher>\n'
        '<meta property="dcterms:modified">2027-02-10T00:00:00Z</meta>\n'
        '</metadata>\n<manifest>\n'
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>\n'
        '<item id="css" href="style.css" media-type="text/css"/>\n'
        + "".join(f'<item id="{did}" href="{fn}" media-type="application/xhtml+xml"/>\n' for did, fn, t, d in docs)
        + '</manifest>\n<spine>\n'
        + "".join(f'<itemref idref="{did}"/>\n' for did, fn, t, d in docs)
        + '</spine>\n</package>\n'
    )
    ET.fromstring(opf.encode("utf-8"))

    container = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>'
        '</container>\n'
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        def put(name, data):
            zi = zipfile.ZipInfo(name, STAMP)
            zi.compress_type = zipfile.ZIP_STORED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)

        put("mimetype", "application/epub+zip")
        put("META-INF/container.xml", container)
        put("OEBPS/content.opf", opf)
        put("OEBPS/nav.xhtml", navdoc)
        put("OEBPS/style.css", CSS)
        for did, fn, t, doc in docs:
            put(f"OEBPS/{fn}", doc)

    out_dir = Path(out_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    epub_bytes = buf.getvalue()
    epub_path = out_dir / f"{bundle_id}.epub"
    epub_path.write_bytes(epub_bytes)

    print_html = (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"/>'
        f'<title>{E(title)}</title><style>{CSS}</style></head>'
        f'<body>{"".join(print_sections)}</body></html>\n'
    )
    print_path = out_dir / f"{bundle_id}-print.html"
    print_path.write_text(print_html, encoding="utf-8")

    report = {
        "bundle": bundle_id,
        "epub": str(epub_path),
        "printHtml": str(print_path),
        "bytes": len(epub_bytes),
        "sha256": hashlib.sha256(epub_bytes).hexdigest(),
        "documents": [fn for _, fn, _, _ in docs],
        "days": len(manifest["days"]),
    }
    (out_dir / f"{bundle_id}-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True, help="Path to bundle JSON manifest")
    ap.add_argument("--out", default=".epub-build", help="Output directory")
    args = ap.parse_args(argv)
    report = build_bundle(args.manifest, args.out)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

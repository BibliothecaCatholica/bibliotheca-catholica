"""Footnote audit for our own transcriptions (read-only; writes nothing, changes no text).

Lists paragraphs of each live `ocr-transcription` edition (data/sources/<id>.json kind) that may hold a footnote left in the
running text, so a person on the owner's PC can check each against the page image. A candidate is a lead, not a finding:
Chesterton's own footnotes stay, and nothing here removes text. Signals:
  marker   a paragraph that starts with *, a dagger, or a bare number and a capital, and is short
  inline   a footnote mark (*, dagger) inside a paragraph
  citation a short paragraph that opens with Ibid, Cf., See, or ends with loc. cit. / op. cit.
  note     a bracketed "[Note: ...]" paragraph (how the transcriber set a printed footnote apart)
  pagenum  a bracketed page number left in the text, such as "[ 68 J" or "L 72]" (OCR debris from a page-break note)
  split    a paragraph that ends mid-sentence (no closing punctuation) followed by one that starts in lower case,
           with a short paragraph between them (a note that interrupted the sentence)
Usage: python3 tools/audit_footnotes.py [edition-id or work-id ...] [--author NAME] [--json]
(Example: --author Chesterton. The Summa Supplement and other transcriptions print their own starred notes, so name a scope.)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHORT = 400
MARKER = re.compile(r'^\s*(?:[*†‡§]|\d{1,2}(?=[.\s]))[\s.\])]*[A-Z“"‘\']')
INLINE = re.compile(r'(?<=\S)[*†‡](?=\s|$)|\s[*†‡]\s')
CITATION = re.compile(r'^\s*(?:Ibid|Cf\.|See\s|Vide\s)|(?:loc\.|op\.)\s*cit\.?\s*$')
NOTE = re.compile(r'^\s*\[Note:')
PAGENUM = re.compile(r'^\s*[\[L(]\s*\d{1,3}\s*[\]J)|]?\s*$|^\s*[\[L]\s*\d{1,3}\s*[\]J]\s*$')
FENCE = re.compile(r'^\s*\*\*\* (?:START|END) OF')
END = re.compile(r'[.!?:;”"’\')\]]\s*$')


def paragraphs(text):
    return [p.strip() for p in re.split(r'\n\s*\n', text.replace('\r', '')) if p.strip()]


def audit_text(text):
    """Return [(paragraph index, signal, excerpt)] for one text."""
    ps, out = paragraphs(text), []
    for i, p in enumerate(ps):
        short = len(p) < SHORT
        if NOTE.match(p):
            out.append((i, 'note', p[:120]))
        if PAGENUM.match(p):
            out.append((i, 'pagenum', p[:120]))
        if FENCE.match(p):
            continue
        if short and MARKER.match(p):
            out.append((i, 'marker', p[:120]))
        if INLINE.search(p) and not NOTE.match(p):
            out.append((i, 'inline', p[:120]))
        if short and CITATION.search(p):
            out.append((i, 'citation', p[:120]))
        if i + 2 < len(ps) and not END.search(p) and len(ps[i + 1]) < SHORT and ps[i + 2][:1].islower():
            out.append((i + 1, 'split', ps[i + 1][:120]))
    return out


def own_transcriptions(library, author=''):
    for work in library['works']:
        if author and author not in (work.get('author') or '').lower():
            continue
        for e in work['editions']:
            if e.get('text') and not e.get('retired'):
                src = ROOT / ('data/sources/' + e['id'] + '.json')
                if src.exists() and json.loads(src.read_text()).get('kind') == 'ocr-transcription':
                    yield work['id'], e


def main(argv):
    as_json = '--json' in argv
    author = argv[argv.index('--author') + 1].lower() if '--author' in argv else ''
    wanted = {a for a in argv if not a.startswith('--')} - ({argv[argv.index('--author') + 1]} if author else set())
    library = json.loads((ROOT / 'data/library.json').read_text())
    report = []
    for work_id, e in own_transcriptions(library, author):
        if wanted and e['id'] not in wanted and work_id not in wanted:
            continue
        hits = audit_text((ROOT / e['text']).read_text(encoding='utf-8'))
        report.append({'work': work_id, 'edition': e['id'], 'candidates': [
            {'paragraph': i, 'signal': s, 'excerpt': x} for i, s, x in hits]})
    if as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return
    for r in report:
        print(f"{r['edition']}: {len(r['candidates'])} candidates")
        for c in r['candidates']:
            print(f"  [{c['signal']}] paragraph {c['paragraph']}: {c['excerpt']}")


if __name__ == '__main__':
    main(sys.argv[1:])

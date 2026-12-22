#!/usr/bin/env python3
"""Work files for a machine-assisted translation of a long hosted original (docs/PROJECT-RULES.md, rule 13).

    python3 tools/translate_batches.py split ORIGINAL.txt WORKDIR [--words 1200] [--glossary G.json]
    python3 tools/translate_batches.py assemble WORKDIR HEADER.txt OUT.txt [--names N.json] [--glossary G.json]

split reads the hosted body of ORIGINAL.txt (between its START and END lines) and writes WORKDIR/batch-NNN.json files of whole
blocks (about --words words each) with the last block of the batch before as context, the glossary terms that occur, and the
instruction to give one translation block for each original block. Whoever drafts (a Claude or local model) writes
WORKDIR/out-NNN.json: {"translations": [{"i": block index, "text": English}, ...]}, every index of the batch once.
assemble joins the outs in order, refuses a missing, doubled or extra index, writes OUT.txt (HEADER.txt, a START line, one
block per original block, an END line, each standing alone) and runs tools/translation_checks.py on it. The header carries the
rule 13 label and credit and is written by hand. Nothing here decides a translation is right.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
MARKS = _MARKS = ('*** START OF THE HOSTED TEXT ***', '*** END OF THE HOSTED TEXT ***')
_MARKS_T = ('*** START OF THE TRANSCRIPTION ***', '*** END OF THE TRANSCRIPTION ***')
INSTRUCTIONS = ('Translate each block into English, one English block for each block, in order, nothing merged, split or left out. '
                'Keep numerals, scripture citations and proper names as the original prints them; use the glossary forms; '
                'do not explain, soften or add. Return {"translations": [{"i": <block index>, "text": <English>}, ...]}.')


def blocks(raw):
    return [p.strip() for p in re.split(r'\n\s*\n', raw.replace('\r', '')) if p.strip()]


def body(raw):
    """The blocks between the START and END lines (a marker may stand alone or be joined to the first or last block).
    Our own transcriptions use TRANSCRIPTION in place of HOSTED TEXT."""
    MARKS = next((m for m in (_MARKS, _MARKS_T) if raw.count(m[0]) == 1 and raw.count(m[1]) == 1), None)
    if MARKS is None:
        raise SystemExit('the text needs one START and one END line')
    out = [b.replace(MARKS[0], '').replace(MARKS[1], '').strip() for b in blocks(raw)]
    a = next(i for i, b in enumerate(blocks(raw)) if MARKS[0] in b)
    z = next(i for i, b in enumerate(blocks(raw)) if MARKS[1] in b)
    part = out[a:z + 1]
    part = [b for b in part if b]
    if not part:
        raise SystemExit('no text between the START and END lines')
    return part


KEEP = {'ci', 'là', 'la', 'le', 'les', 'même', 'mêmes', 'il', 'ils', 'elle', 'elles', 'on', 'je', 'tu', 'nous', 'vous', 'moi', 'toi',
        'lui', 'y', 'en', 't', 'ce', 'dire', 'être', 'dessus', 'dessous', 'delà', 'haut', 'bas', 'mi', 'quatre', 'vingt'}


def dehyphenate(text, words):
    """A working copy for the translator only: a word the printer broke at a line end and the transcription kept ('pen-sée')
    is joined when the joined form is in the word list, the second part is not a pronoun or particle that French joins by hyphen
    (-ci, -là, -même, -il...), and the first part is not capitalised. peut-être and Jésus-Christ stay."""
    def fix(m):
        a, b = m.group(1), m.group(2)
        j = (a + b).lower()
        if j in words and b.lower() not in KEEP and a[0].islower():
            return a + b
        return m.group(0)
    return re.sub(r"(?<![\w-])([^\W\d_]+)-([^\W\d_]+)(?![\w-])", fix, text)


def split(orig, workdir, words=1200, glossary=None, wordlist=None):
    raw = Path(orig).read_text(encoding='utf-8-sig')
    bs = body(raw)
    if wordlist:
        wl = {w.strip().lower() for w in Path(wordlist).read_text(encoding='utf-8').splitlines() if w.strip()}
        bs = [dehyphenate(b, wl) for b in bs]
    out = Path(workdir)
    out.mkdir(parents=True, exist_ok=True)
    groups, cur, n = [], [], 0
    for i, b in enumerate(bs):
        w = len(b.split())
        if cur and n + w > words:
            groups.append(cur)
            cur, n = [], 0
        cur.append(i)
        n += w
    if cur:
        groups.append(cur)
    gl = json.loads(Path(glossary).read_text(encoding='utf-8')) if glossary else {}
    for k, g in enumerate(groups, 1):
        text = ' '.join(bs[i] for i in g).lower()
        batch = {'batch': k, 'instructions': INSTRUCTIONS,
                 'context_before': bs[g[0] - 1] if g[0] else None,
                 'glossary': {t: v for t, v in gl.items() if t.lower() in text},
                 'blocks': [{'i': i, 'text': bs[i]} for i in g]}
        (out / ('batch-%03d.json' % k)).write_text(json.dumps(batch, ensure_ascii=False, indent=1), encoding='utf-8')
    (out / 'manifest.json').write_text(json.dumps({'original': str(orig), 'blocks': len(bs), 'batches': len(groups)}, indent=1))
    return len(bs), len(groups)


def assemble(workdir, header, outpath, names=None, glossary=None):
    work = Path(workdir)
    man = json.loads((work / 'manifest.json').read_text())
    got = {}
    for k in range(1, man['batches'] + 1):
        f = work / ('out-%03d.json' % k)
        if not f.exists():
            raise SystemExit('missing %s' % f.name)
        want = [b['i'] for b in json.loads((work / ('batch-%03d.json' % k)).read_text())['blocks']]
        have = [t['i'] for t in json.loads(f.read_text(encoding='utf-8'))['translations']]
        if have != want:
            raise SystemExit('%s: indices %s, wanted %s' % (f.name, have[:5], want[:5]))
        for t in json.loads(f.read_text(encoding='utf-8'))['translations']:
            if not t['text'].strip():
                raise SystemExit('%s: block %d is empty' % (f.name, t['i']))
            got[t['i']] = ' '.join(t['text'].split())
    if sorted(got) != list(range(man['blocks'])):
        raise SystemExit('the outs do not cover every block once')
    head = Path(header).read_text(encoding='utf-8').strip()
    Path(outpath).write_text('\n\n'.join([head, MARKS[0]] + [got[i] for i in range(man['blocks'])] + [MARKS[1]]) + '\n', encoding='utf-8')
    import translation_checks as tc
    orig = '\n\n'.join(body(Path(man['original']).read_text(encoding='utf-8-sig')))
    mine = '\n\n'.join(got[i] for i in range(man['blocks']))
    g = json.loads(Path(glossary).read_text(encoding='utf-8')) if glossary else None
    n = json.loads(Path(names).read_text(encoding='utf-8')) if names else None
    flags = tc.check(orig, mine, glossary=g, names_map=n)
    rep = {'blocks': man['blocks'], 'flagged': len({f['block'] for f in flags}), 'flags': flags}
    (work / 'checks.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('split'); s.add_argument('original'); s.add_argument('workdir')
    s.add_argument('--words', type=int, default=1200); s.add_argument('--glossary'); s.add_argument('--dehyphenate', metavar='WORDLIST')
    a_ = sub.add_parser('assemble'); a_.add_argument('workdir'); a_.add_argument('header'); a_.add_argument('out')
    a_.add_argument('--names'); a_.add_argument('--glossary')
    a = ap.parse_args(argv)
    if a.cmd == 'split':
        n, k = split(a.original, a.workdir, a.words, a.glossary, a.dehyphenate)
        print('%d blocks in %d batches' % (n, k))
        return 0
    rep = assemble(a.workdir, a.header, a.out, a.names, a.glossary)
    print(json.dumps({k: rep[k] for k in ('blocks', 'flagged')}))
    return 1 if rep['flags'] else 0


if __name__ == '__main__':
    sys.exit(main())

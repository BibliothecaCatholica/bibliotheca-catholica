#!/usr/bin/env python3
"""Make the read gate's word lists from the language sources on the owner's PC (local; never run in CI, never a build step).

    python3 tools/build_lang_vocab.py --src ~/bibliotheca/downloads/lang --out DIR [--only grc-sblgnt,heb-wlc,...]

Writes DIR/<lang>-<source>.txt, one distinct word a line, in the form tools/transcribe_scan.py compares (norm_word() for Greek and
Hebrew, fold_word() for the Latin alphabet), and DIR/manifest.json (words, licence, source commit of each list). Load them with
`tools/transcribe_scan.py --lang-vocab DIR` or BIB_LANG_VOCAB. Only the word lists whose licence lets them sit in the site
repository are marked `committable`; the share-alike (CC BY-SA) lists carry that obligation and stay outside it unless the
owner approves the obligation; the Hunspell dictionaries (MPL/LGPL/GPL) are never copied: tools/lang_coverage.py reads them in place.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import transcribe_scan as T  # noqa: E402

# name: (lang, folder under git/, file glob, licence, committable)
SOURCES = {
    'sblgnt': ('grc', 'sblgnt', '*-morphgnt.txt', 'SBLGNT text CC BY 4.0 (the MorphGNT tags are CC BY-SA; only the words are kept)', True),
    'lxx-swete': ('grc', 'lxx-swete/data', '*.txt', 'MIT; Swete text public domain', True),
    'wlc': ('heb', 'morphhb/wlc', '*.xml', 'WLC public domain; morphology CC BY 4.0 (only the words are kept)', True),
    'vulgate': ('la', 'vulgate', 'vul.tsv', 'Clementine Vulgate text public domain (the repository has no licence: the text only)', True),
    'perseus': ('grc', 'perseus-greek/data', '*grc*.xml', 'CC BY-SA 4.0 (share-alike)', False),
    'first1k': ('grc', 'first1k-greek/data', '*grc*.xml', 'CC BY-SA 4.0 (share-alike)', False),
    'perseus-latin': ('la', 'perseus-latin/data', '*lat*.xml', 'CC BY-SA 4.0 (share-alike)', False),
}


def words_of(path, lang):
    t = path.read_text(encoding='utf-8', errors='replace')
    if path.suffix == '.xml':
        t = re.sub(r'(?<=[֐-׿])/(?=[֐-׿])', '', t)  # morphhb: prefix/stem/suffix joined as printed
        t = re.sub(r'<[^>]*>', ' ', t)
    if lang in ('grc', 'heb'):
        rx = T.SCRIPTS[lang]
        return (T.norm_word(w) for w in rx.findall(t))
    return (T.fold_word(w) for w in T.WORD.findall(t))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--only')
    a = ap.parse_args()
    src, out = Path(a.src).expanduser(), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    man = {}
    for name, (lang, folder, glob, licence, committable) in SOURCES.items():
        if a.only and name not in a.only.split(','):
            continue
        base = src / 'git' / folder
        files = [base] if base.is_file() else sorted(base.rglob(glob))
        if not files:
            print(name, 'no files under', base)
            continue
        ws = set()
        for f in files:
            ws.update(words_of(f, lang))
        ws = sorted(w for w in ws if w and (len(w) > 1 or lang in ('grc', 'heb')))  # one Greek letter is a word (ὁ ἡ ἐν); one Latin letter is not
        (out / f'{lang}-{name}.txt').write_text('\n'.join(ws) + '\n', encoding='utf-8')
        repo = str(src / 'git' / folder.split('/')[0])
        try:
            commit = subprocess.run(['git', '-C', repo, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
        except OSError:
            commit = ''
        man[name] = {'lang': lang, 'words': len(ws), 'files': len(files), 'licence': licence, 'committable': committable, 'commit': commit}
        print(name, lang, len(ws), 'words from', len(files), 'files')
    (out / 'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()

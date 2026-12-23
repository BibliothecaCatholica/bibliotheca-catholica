#!/usr/bin/env python3
"""Compare a hosted scan transcription with the Internet Archive's own OCR text of the same scan (December 22, 2026).

    python3 tools/page_turn_check.py data/texts/<edition>.txt <ia-stream-page.html> [--min 30]

The archive page is https://archive.org/stream/<id>/<id>_djvu.txt saved as is (the text sits in its <pre>).
Reports (1) places where our text skips 30 or more archive words between two stretches that sit side by side in ours
(a lost line, sentence or paragraph at a page turn; footnotes we cut on purpose show up here too, so read them:
note numbers, "vol.", "Labbe", Scripture references), and (2) stretches of 8 or more matching words that sit out of
order in ours (found with the longest forward-running chain of matches). Running heads repeated in the archive text
are dropped first. It cannot see text that is missing from both: where the archive's text layer skipped lines, compare
with a second OCR (the home PC's) instead.
"""
import re, sys, html, unicodedata, collections

def fold(w):
    w = unicodedata.normalize('NFKD', w.lower())
    w = ''.join(c for c in w if c.isalnum())
    return w.replace('ae', 'e').replace('oe', 'e')

def words(text):
    text = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', text)  # rejoin hyphenated line ends
    return [fold(t) for t in re.findall(r"[^\s]+", text) if fold(t)]

def load_ia(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    m = re.search(r'<pre[^>]*>(.*?)</pre>', raw, re.S)
    t = html.unescape(m.group(1) if m else raw)
    lines = t.split('\n')
    norm = lambda l: re.sub(r'[\d\W_]+', ' ', l.lower()).strip()
    cnt = collections.Counter(norm(l) for l in lines if 0 < len(l.split()) <= 9)
    return '\n'.join(l for l in lines if not (0 < len(l.split()) <= 9 and cnt[norm(l)] >= 4 and norm(l)))

def main():
    ours_p, ia_p = sys.argv[1], sys.argv[2]
    mn = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 25
    od = int(sys.argv[sys.argv.index('--order') + 1]) if '--order' in sys.argv else 12
    ours = open(ours_p, encoding='utf-8').read()
    if '*** START OF THE TRANSCRIPTION ***' in ours:
        ours = ours.split('*** START OF THE TRANSCRIPTION ***', 1)[1]
    ia_text = load_ia(ia_p)
    A = words(ours)
    B = words(ia_text)
    K = 5
    shingles = collections.defaultdict(list)
    for i in range(len(A) - K + 1):
        shingles[tuple(A[i:i + K])].append(i)
    # position of each IA word that sits in a shingle also in ours (unique shingles only)
    ia_count = collections.Counter(tuple(B[j:j + K]) for j in range(len(B) - K + 1))
    pos = [None] * len(B)
    present = [False] * len(B)
    for j in range(len(B) - K + 1):
        s = tuple(B[j:j + K])
        hit = shingles.get(s)
        if hit:
            for t in range(K):
                present[j + t] = True
            if len(hit) == 1 and ia_count[s] == 1:
                pos[j] = hit[0]
    # (1) words the archive has between two anchors that sit side by side in ours: dropped by us
    anchors0 = [(j, pos[j]) for j in range(len(B)) if pos[j] is not None]
    miss = []
    for (j0, p0), (j1, p1) in zip(anchors0, anchors0[1:]):
        if 0 <= p1 - p0 <= K + 3 and j1 - j0 - K >= mn:
            miss.append((j0 + K, j1))
    total_missing = sum(k - j for j, k in miss)
    print(f'ours {len(A)} words, archive {len(B)} words; {len(miss)} places where ours skips {mn}+ archive words ({total_missing} words)')
    for j, k in miss:
        print(f'  SKIPPED {k - j:4d} words at archive word {j}: ' + ' '.join(ia_text_words(ia_text, j, k)[:30]))
    # (2) order: keep the longest forward-running chain of matches; stretches matching elsewhere in ours are out of order
    import bisect
    anchors = [(j, pos[j]) for j in range(len(B)) if pos[j] is not None]
    tails, tail_idx, prev = [], [], [-1] * len(anchors)
    for i, (j, p) in enumerate(anchors):
        k = bisect.bisect_left(tails, p)
        if k == len(tails):
            tails.append(p); tail_idx.append(i)
        else:
            tails[k] = p; tail_idx[k] = i
        prev[i] = tail_idx[k - 1] if k else -1
    keep = set()
    i = tail_idx[-1] if tail_idx else -1
    while i >= 0:
        keep.add(i); i = prev[i]
    off = [i for i in range(len(anchors)) if i not in keep]
    clusters, cur = [], []
    for i in off:
        if cur and anchors[i][0] - anchors[cur[-1]][0] <= 3:
            cur.append(i)
        else:
            if cur: clusters.append(cur)
            cur = [i]
    if cur: clusters.append(cur)
    clusters = [c for c in clusters if len(c) >= 8]
    print(f'order: {len(clusters)} stretches of 8+ matching words sit out of order in ours')
    for c in clusters[:80]:
        j0, p0 = anchors[c[0]]; j1, p1 = anchors[c[-1]]
        print(f'  OUT-OF-ORDER archive words {j0}-{j1}, ours at {p0}: ' + ' '.join(A[p0:p0 + 14]))

_cache = {}
def ia_text_words(text, j, k):
    if 'w' not in _cache:
        t = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', text)
        _cache['w'] = [x for x in re.findall(r"[^\s]+", t) if fold(x)]
    return _cache['w'][j:k]


if __name__ == '__main__':
    main()

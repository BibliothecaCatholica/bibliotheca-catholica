"""Cross-check of the two hosted Manning texts against two later printings that reprint the same English translation:
Schaff, Creeds of Christendom vol. 2 (creedschristendo02scha, 1896) and Dogmatic Canons and Decrees (Devin-Adair, 1912,
dogmaticcanonsan00unknuoft). Our 4-word runs are looked up in each printing's OCR text (hyphenation joined, spelling
variants folded: -our/-or, -ise/-ize, oe/e). A run found in neither is listed for a look at the page image."""
import re, sys, json
def norm(w):
    w = w.replace('\u0153', 'oe')
    w = re.sub(r'ou(r)', r'o\1', w); w = re.sub(r'is(e|ed|ing)\b', r'iz\1', w); w = w.replace('oe', 'e')
    return w
W = lambda t: [norm(w) for w in re.findall(r"[a-z]+", t.lower())]
def load(p, lo, hi):
    t = '\n'.join(open(p, encoding='utf-8', errors='ignore').read().split('\n')[lo:hi])
    return W(re.sub(r'-\s*\n\s*', '', t))
sch = {'dei-filius': load(sys.argv[1], 21291, 23165), 'pastor-aeternus': load(sys.argv[1], 23214, 24475)}
dav = {'dei-filius': load(sys.argv[2], 6604, 7435), 'pastor-aeternus': load(sys.argv[2], 7435, 8180)}
N = 4
def grams(ws): return {tuple(ws[i:i + N]) for i in range(len(ws) - N + 1)}
res = {}
for n in ('dei-filius', 'pastor-aeternus'):
    t = open(f'data/texts/ia-cu31924029359332-{n}-english.txt', encoding='utf-8').read()
    t = t.split('*** START OF THE TRANSCRIPTION ***\n')[1].split('*** END')[0]
    o = W(t); gs, gd = grams(sch[n]), grams(dav[n])
    runs = [tuple(o[i:i + N]) for i in range(len(o) - N + 1)]
    inS = sum(r in gs for r in runs); inD = sum(r in gd for r in runs); inE = sum(r in gs or r in gd for r in runs)
    res[n] = {'runs': len(runs), 'inSchaff': round(inS / len(runs), 4), 'inDevinAdair': round(inD / len(runs), 4), 'inEither': round(inE / len(runs), 4)}
    print(n, res[n])
    # spans of our words covered by no matching run
    cov = [False] * len(o)
    for i, r in enumerate(runs):
        if r in gs or r in gd:
            for k in range(i, i + N): cov[k] = True
    i = 0
    while i < len(o):
        if not cov[i]:
            j = i
            while j < len(o) and not cov[j]: j += 1
            print('   unmatched:', ' '.join(o[max(0, i - 2):j + 2])); i = j
        else: i += 1

"""Pellico (PG #2792): turn {n} note marks into [n] calls with each "[n] text" note placed after its own chapter.
Run: python3 -I convert_notes.py pg-2792.txt out.txt   (words unchanged; only the marks and the order of note blocks move)."""
import re, sys
t = open(sys.argv[1], encoding='utf8').read().replace('\r\n', '\n')
k = t.index('\n\n\n\n\nFOOTNOTES')
end = t.index('*** END OF THE PROJECT GUTENBERG EBOOK')
body, notes = t[:k], t[k:end]
defs = {}
for m in re.finditer(r'^\{(\d+)\}\s+(.*?)(?=\n\n\{\d+\}|\Z)', notes.replace('FOOTNOTES', ''), flags=re.M | re.S):
    defs[m.group(1)] = re.sub(r'\s*\n\s*', ' ', m.group(2)).strip()
assert len(defs) == 26, len(defs)
# split body into chapters at "CHAPTER <roman>." lines
parts = re.split(r'(?m)^(?=CHAPTER [IVXLC]+\.\s*$)', body)
out, used = [], []
for p in parts:
    calls = re.findall(r'\{(\d+)\}', p)
    p = re.sub(r'[ ]?\{(\d+)\}([ ]{0,2})', lambda m: '[%s]%s' % (m.group(1), ' ' if m.group(2) else ''), p)
    p = p.rstrip('\n')
    if calls:
        p += '\n\n' + '\n\n'.join('[%s] %s' % (n, defs[n]) for n in calls)
        used += calls
    out.append(p)
assert sorted(used, key=int) == sorted(defs, key=int) and len(used) == 26
open(sys.argv[2], 'w', encoding='utf8').write('\n\n'.join(out).rstrip('\n') + '\n\n' + t[end:])
print('26 notes placed after their chapters; calls per chapter:', [len(re.findall(r'\{(\d+)\}', p)) for p in parts if re.findall(r'\{(\d+)\}', p)])

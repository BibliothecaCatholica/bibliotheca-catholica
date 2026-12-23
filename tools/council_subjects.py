"""Subject guide to the councils' canons (Micah, Dec 22: baptism, Eucharist, grace, papacy and so on, each linked to the exact
canon). Reads the hosted council texts, finds every canon (tools/canon_anchors.py), and lists the canons whose own words contain a
subject's key terms. Terms are deliberately narrow: a canon is listed only where it speaks of the subject by name, so a
reader following a link lands on that subject. Nothing is written about the canons; the guide quotes their opening words.

    python3 tools/council_subjects.py            # prints the counts per subject
    python3 tools/council_subjects.py --list baptism
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import canon_anchors as CA  # noqa: E402

# (id, title, one line saying what the subject is, regex of terms that name it)
SUBJECTS = [
    ('baptism', 'Baptism', 'The sacrament of new birth: its matter, necessity and effects, and the baptism of infants.', r'\bbaptis|\bbaptiz'),
    ('confirmation', 'Confirmation', 'The sacrament by which the baptized receive the gift of the Holy Spirit.', r'\bconfirmation\b|\bchrism\b'),
    ('eucharist', 'The Eucharist', 'The real presence of Christ, transubstantiation, and Communion.', r'\beucharist|real presence|transubstantiat|blessed sacrament|holy communion|\bcommunion\b'),
    ('mass', 'The Mass as sacrifice', 'The Mass as the true sacrifice of the New Law, and its rites.', r'\bmass\b|sacrifice of the altar|\bmasses\b'),
    ('penance', 'Penance and confession', 'Sacramental confession, contrition, absolution and satisfaction.', r'\bpenance\b|sacramental confession|auricular confession|\babsolution\b|\bcontrition\b'),
    ('anointing', 'Anointing of the sick', 'Extreme unction, the anointing of the sick.', r'extreme unction|anointing of the sick|\bsick\b.*\banoint|\banoint\w+ .{0,30}\bsick'),
    ('orders', 'Holy orders and the priesthood', 'The sacrament of Order, the priesthood and the hierarchy.', r'sacrament of order|holy orders|\bpriesthood\b'),
    ('matrimony', 'Marriage', 'The sacrament of matrimony, its unity and indissolubility, and clandestine marriage.', r'\bmatrimony\b|\bmarriage\b|\bdivorce\b'),
    ('celibacy', 'Clerical celibacy', 'The law of continence for clerics.', r'celibacy|\bcontinence\b|\bcontinent\b|\bconcubine'),
    ('grace', 'Grace and justification', 'Original justice lost and restored: grace, faith, works and merit.', r'\bgrace\b|justification|\bjustified\b'),
    ('original-sin', 'Original sin', 'The sin of Adam and its transmission to all men.', r'original sin|sin of adam|\badam\b'),
    ('scripture', 'Scripture and Tradition', 'The canon of the Scriptures, the Vulgate and unwritten traditions.', r'sacred scripture|holy scripture|canonical books|\bvulgate\b|unwritten tradition|\btraditions\b'),
    ('papacy', 'The papacy and its primacy', 'The primacy and teaching office of the Roman Pontiff.', r'roman pontiff|\bprimacy\b|infallib|successor of (?:blessed )?peter|supreme pontiff|vicar of christ|plenitude of power'),
    ('purgatory', 'Purgatory and prayer for the dead', 'The souls detained after death and the suffrages of the faithful.', r'purgatory|\bsuffrages\b|for the dead|\bdeparted\b'),
    ('saints', 'Saints, relics and images', 'Invocation of the saints, the veneration of relics and sacred images.', r'invocation of (?:the )?saints|\brelics\b|\bimages\b|\bicons\b|veneration of'),
    ('indulgences', 'Indulgences', 'The power of the Church to grant indulgences.', r'indulgence'),
    ('trinity', 'The Holy Trinity', 'One God in three Persons: Father, Son and Holy Spirit.', r'\btrinity\b|consubstantial|homoousios|procession of the holy|\bfilioque\b|and the son'),
    ('incarnation', 'The Incarnation and Mary', 'Christ true God and true man, and the Mother of God.', r'incarnat|two natures|theotokos|mother of god|ever-virgin|immaculate'),
    ('heresy', 'Heresy and the Church\'s law against it', 'Heresies condemned, and the treatment of heretics.', r'\bheretic|\bheresy\b|\bheresies\b'),
    ('usury', 'Usury and money lending', 'The Church\'s teaching against usury.', r'\busur'),
    ('simony', 'Simony and benefices', 'The buying and selling of spiritual things.', r'\bsimon'),
    ('jews', 'The Jews and Muslims', 'Canons on relations with Jews and Saracens.', r'\bjews?\b|\bjewish\b|\bsaracens?\b'),
]
WORKS = ('council-of-trent', 'disciplinary-decrees-of-the-general-councils', 'seven-ecumenical-councils')
SNIP = 22
STOP = re.compile(r'^(NOTES?\.?|Elenchus\.?)$', re.I)


def _canon_spans(B, x):
    """[(index, number, group, text of the canon itself)] for the canons of one part."""
    found = CA.canon_anchors(B, x['start'], x['end'])
    ks = sorted(found)
    out = []
    for n, i in enumerate(ks):
        j = ks[n + 1] if n + 1 < len(ks) else x['end'] + 1
        parts, k = [], i
        while k < j and k <= x['end']:
            b = B[k].strip()
            if k > i and (STOP.match(b) or CA.is_group_heading(b)):
                break
            parts.append(b)
            k += 1
        out.append((i, found[i][1], found[i][2], ' '.join(parts)))
    return out


def build():
    T = json.loads((ROOT / 'data/text-pages.json').read_text(encoding='utf-8'))['works']
    lib = {w['id']: w for w in json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))['works']}
    hits = {s[0]: [] for s in SUBJECTS}
    for wid in WORKS:
        d = T.get(wid)
        if not d:
            continue
        e = next(x for x in lib[wid]['editions'] if x['id'] == d['edition'])
        B = (ROOT / 'data/texts' / (e['id'] + '.txt')).read_text(encoding='utf-8').split('\n\n')
        for x in d['items']:
            found = CA.canon_anchors(B, x['start'], x['end'])
            for i, n, g, text in _canon_spans(B, x):
                body = re.sub(r'^\s*(?:\[Page [^\]]*\]\s*)*(?:CANON|Canon)\s+[IVXLC\d]+\.?[\s.\-:\u2014]*', '', text)
                low = text.lower()
                for sid, _, _, rx in SUBJECTS:
                    if re.search(rx, low):
                        hits[sid].append({'work': wid, 'part': x['slug'], 'partTitle': x['title'], 'anchor': found[i][0], 'n': n,
                                          'group': g, 'kind': d['kind'], 'snippet': ' '.join(body.split()[:SNIP])})
    return hits


if __name__ == '__main__':
    H = build()
    if '--list' in sys.argv:
        sid = sys.argv[sys.argv.index('--list') + 1]
        for h in H[sid]:
            print(h['partTitle'][:34], '|', h['group'][:24], h['n'], '|', h['snippet'][:110])
    else:
        for s in SUBJECTS:
            print('%-14s %4d' % (s[0], len(H[s[0]])))

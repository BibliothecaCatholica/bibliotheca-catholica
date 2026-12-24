"""Version number, date and corrections log of each hosted edition, derived only from what library.json records.

A correction is a new edition that retires the old one (AGENTS.md: hosted bytes never change). So a book's version is
its place in that chain: the first hosted edition is version 1, the edition that replaced it is version 2, and so on.
The date of version N+1 is the date the version N edition was retired (retired.date), and the log's "what changed" is
that retirement's recorded reason. Nothing is written that the records do not show: a version 1 has no date, and a
book never replaced has a log that says so. scripts/library.js versionInfo() mirrors this."""
from __future__ import annotations

def _changed(reason):
    """A retirement reason describes the change in the newer version; its last sentence is about the retired one."""
    return reason.split(' Kept so that')[0].strip()


def _page_corrections(eid):
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parent.parent / 'data/sources' / (eid + '.json')
    return (json.loads(f.read_text()).get('pageCorrections') or None) if f.exists() else None


NO_LOG = 'No corrected edition has replaced this one.'


def versions(lib):
    """{edition id: {'version': n, 'date': iso or '', 'log': [{'version','date','what'}...]}} for every edition."""
    eds = {e['id']: e for w in lib['works'] for e in w.get('editions', [])}
    prev = {}
    for e in eds.values():
        r = e.get('retired')
        if r and r.get('replacedBy') in eds:
            prev.setdefault(r['replacedBy'], []).append(e)

    def depth(eid):
        return 1 + max([depth(o['id']) for o in prev.get(eid, [])] or [0])

    def entries(eid, retired_on=''):
        """Newest first, each entry about its own version. Where one edition replaced several (two volumes made one),
        its entry joins their reasons and each older version follows."""
        n = depth(eid)
        olds = sorted(prev.get(eid, []), key=lambda o: o['retired']['date'], reverse=True)
        if olds:
            what = ' '.join(dict.fromkeys(_changed(o['retired']['reason']) for o in olds))
            pc = _page_corrections(eid)
            if pc:
                what = '%s corrected against the page images of the same scan (%s).' % ('1 word or mark' if pc['count'] == 1 else format(pc['count'], ',') + ' words and marks', pc.get('readers', 'a Tesseract reading and an AI reading of the page image agreed, or two separate AI readings agreed'))
            mine = {'version': n, 'date': olds[0]['retired']['date'], 'what': what, 'retired': retired_on}
        else:
            mine = {'version': n, 'date': '', 'what': 'First hosted edition. The date it went up is not recorded.', 'retired': retired_on}
        return [mine] + sorted([x for o in olds for x in entries(o['id'], o['retired']['date'])],
                               key=lambda x: x['version'], reverse=True)

    out = {}
    for eid in eds:
        log = entries(eid)
        out[eid] = {'version': depth(eid), 'date': log[0]['date'], 'log': log if len(log) > 1 else []}
    return out


def line(info):
    """The one quiet line shown in the colophon and added to a copied citation."""
    if info['version'] == 1:
        return 'Version 1.'
    return 'Version %d, %s.' % (info['version'], long_date(info['date']))


MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def long_date(iso):
    y, m, d = iso.split('-')
    return '%d %s %s' % (int(d), MONTHS[int(m) - 1], y)


_CACHE = {}


def info(eid):
    """versions() for the library on disk, loaded once."""
    if not _CACHE:
        import json
        from pathlib import Path
        _CACHE.update(versions(json.loads((Path(__file__).resolve().parent.parent / 'data/library.json').read_text())))
    return _CACHE[eid]

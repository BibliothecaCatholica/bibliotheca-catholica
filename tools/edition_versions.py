"""Version number, date and corrections log of each hosted edition, derived only from what library.json records.

A correction is a new edition that retires the old one (AGENTS.md: hosted bytes never change). So a book's version is
its place in that chain: the first hosted edition is version 1, the edition that replaced it is version 2, and so on.
The date of version N+1 is the date the version N edition was retired (retired.date), and the log's "what changed" is
that retirement's recorded reason. Nothing is written that the records do not show: a version 1 has no date, and a
book never replaced has a log that says so. scripts/library.js versionInfo() mirrors this."""
from __future__ import annotations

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

    def entries(eid):
        """Newest first. Where one edition replaced several (two volumes made one), each retirement is its own entry."""
        n = depth(eid)
        mine = [{'version': n, 'date': o['retired']['date'], 'what': o['retired']['reason']}
                for o in sorted(prev.get(eid, []), key=lambda o: o['retired']['date'], reverse=True)]
        older = [x for o in prev.get(eid, []) for x in entries(o['id'])]
        return mine + sorted(older, key=lambda x: (x['date'], x['version']), reverse=True)

    out = {}
    for eid in eds:
        log = entries(eid)
        out[eid] = {'version': depth(eid), 'date': log[0]['date'] if log else '', 'log': log}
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

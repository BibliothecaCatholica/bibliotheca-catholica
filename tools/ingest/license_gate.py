"""The license gate every ingested file passes before it can enter the build pipeline.

The gate reads an upstream provenance record (a CatholicCorpus `_source.json` sidecar, or the equivalent an adapter
builds from a dataset card) and returns a `Verdict`: a license tier, a decision, and the reasons for both. It never
trusts an upstream "public domain" claim on its own: a public-domain claim is admitted only when the edition's
publication year can be read and is on or before `rights_rule.pd_last_year()`, the moving US line stated once in
tools/rights_rule.py. Unknown rights fail closed.

Tiers and the decision each one takes:

    PD                    admit       public domain: by date (year checked here) or by a named dedication (CC0, Unlicense)
    CC-BY-4.0             admit       only with the upstream attribution text, which travels with every passage
    CC-BY-NC-SA           link-only   non-commercial and share-alike: never fetched or stored; the site may only link to it
    NC-other              link-only   other non-commercial terms (for example "non-commercial use permitted"): the same
    script-only           exclude     copyrighted: no text is fetched or stored at all
    needs-cutoff-review   review      a public-domain claim the date check cannot confirm (later edition, or no year)
    unverified            review      no sidecar, an unclear or per-item license, or a license outside this list

The request this was built for called the cutoff tier `needs-1931-review`. The ID here names no year because the
line moves every January 1 (docs/PROJECT-RULES.md rule 1: never write a cutoff year into copy, asserts, or tests);
`TIER_ALIASES` accepts the old name.

Non-commercial sources are link-only by owner decision: there is no non-public build, so no flag or code path fetches,
stores, or indexes their text, and nothing non-commercial can be mixed into the public site.

Owner holds (`HOLDS`) override every sidecar: a held unit is decided `review` (halts ingestion, never admitted) until
its hold is removed here, whatever its license, dates, or a per-file year say. `hold_for()` is checked again when a
provenance record is validated and when search records are built, so a passage set written before a hold cannot
enter a build either.
"""
import datetime
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rights_rule  # noqa: E402

TIERS = ('PD', 'CC-BY-4.0', 'CC-BY-NC-SA', 'NC-other', 'script-only', 'needs-cutoff-review', 'unverified')
TIER_ALIASES = {'needs-1931-review': 'needs-cutoff-review'}
DECISION = {
    'PD': 'admit', 'CC-BY-4.0': 'admit',
    'CC-BY-NC-SA': 'link-only', 'NC-other': 'link-only',
    'script-only': 'exclude',
    'needs-cutoff-review': 'review', 'unverified': 'review',
}
DECISIONS = ('admit', 'link-only', 'exclude', 'review')

# Owner holds: units kept out of every build, whatever their sidecar says, until the hold is lifted by removing it
# here. A unit matches by its path in the corpus (or a path under it) or by its sidecar's source URL.
HOLDS = {
    'aquinas-opera-omnia': {
        'units': ('01_git_repos/AquinasOperaOmnia',),
        'source_urls': ('github.com/Geremia/AquinasOperaOmnia',),
        'reason': ('held until a verified, named source edition first published on or before the line is recorded: '
                   'the rights note also names a 1947 printing, and the Latin comes from an unnamed digital source'),
    },
}

# Collections excluded by policy whatever their sidecar says (copyrighted modern magisterium).
EXCLUDED_COLLECTIONS = {'17_modern_magisterium'}

# Series whose later volumes are in copyright. A collection-level year range is not enough for these: each file
# needs its own volume year before it can pass (CSEL after 1930 is De Gruyter's; Sources Chretiennes, CCSL, and CCCM
# are modern throughout; the Leonine and Quaracchi editions run on past the line).
WATCH_SERIES = re.compile(r'(?i)\bCSEL\b|Corpus Scriptorum Ecclesiasticorum|Sources Chr[eé]tiennes|\bCCSL\b|\bCCCM\b|'
                          r'Corpus Christianorum|\bLeonin[ae]\b|Quaracchi')

_YEAR = re.compile(r'(?<![\d.])(1[0-9]{3}|20[0-9]{2})(?![\d])(\+)?')
_CENTURY = re.compile(r'(?i)\b(\d{1,2})(?:st|nd|rd|th)[ -]century\b')
_DECADE = re.compile(r'\b(1[0-9])00s\b')


@dataclass
class Verdict:
    tier: str
    decision: str
    cutoff_year: int
    reasons: list = field(default_factory=list)
    flags: list = field(default_factory=list)
    first_published_year: object = None   # int or None
    cutoff_verified: bool = False
    cutoff_basis: object = None           # 'date', 'dedication', or None (not a public-domain tier)
    rights_basis: object = None           # a key of rights_rule.BASES, or None
    attribution_required: bool = False
    attribution_text: object = None
    license_claim: object = None
    license_url: object = None
    hold: object = None                   # a key of HOLDS, or None

    @property
    def public_build(self):
        return self.decision == 'admit'

    def as_dict(self):
        d = asdict(self)
        d['public_build'] = self.public_build
        return d


def latest_year(text):
    """The latest year a free-text date field names, or None when it names none or is open-ended ("1900+").

    Centuries count as their last year ("13th century" is 1300) and decades as their last year ("1700s" is 1799).
    """
    if text is None:
        return None
    s = str(text)
    years = []
    for m in _YEAR.finditer(s):
        if m.group(2):          # "1900+" leaves the range open: the date check cannot confirm it
            return None
        years.append(int(m.group(1)))
    years += [int(c) * 100 for c in _CENTURY.findall(s)]
    years += [int(d) * 100 + 99 for d in _DECADE.findall(s)]
    return max(years) if years else None


def classify_license(claim, url=None):
    """Return (tier, flags) from a license string alone, before any date check. Unrecognized terms are unverified."""
    c = f'{claim or ""} {url or ""}'.lower()
    flags = []
    if not c.strip() or re.search(r'unclear|varies|see individual|check repo|unknown', c):
        return 'unverified', flags
    if re.search(r'copyright(ed)?\b|all rights reserved|referenced only|script[- ]only|©', c) and 'public domain' not in c:
        return 'script-only', flags
    if re.search(r'by-nc-sa|nc-sa|noncommercial-sharealike', c):
        return 'CC-BY-NC-SA', flags
    if re.search(r'non-?commercial|by-nc\b|cc by-nc|\bnc\b', c):
        return 'NC-other', flags
    if re.search(r'cc[- ]by[- ]4\.0|creativecommons\.org/licenses/by/4\.0', c):
        if re.search(r'eula|additional', c):
            flags.append('additional-terms')
        return 'CC-BY-4.0', flags
    if re.search(r'\bcc0\b|unlicense|public domain dedication|publicdomain/zero', c) and not re.search(r'\bif\b', c):
        return 'PD', flags + ['pd-dedication']   # a conditional dedication ("CC0 if from ...") falls through to the date check
    if 'creativecommons.org' in c or re.search(r'\bcc[- ]by', c):
        return 'unverified', flags + ['license-not-in-allowed-list']
    if 'public domain' in c:
        return 'PD', flags
    return 'unverified', flags


def _quality_flags(sidecar, cutoff):
    flags = []
    later = [y for y, _ in _YEAR.findall(str(sidecar.get('license_details') or '')) if int(y) > cutoff]
    if later:
        flags.append('later-year-in-rights-details')   # e.g. a later printing named as a "reprint": worth a human look
    fmt = str(sidecar.get('format') or '').lower()
    if 'pdf' in fmt:
        flags.append('pdf-source')   # a PDF is among the upstream formats: OCR artifacts are possible
    if 'epub' in fmt:
        flags.append('epub-source')
    blob = ' '.join(str(sidecar.get(k) or '') for k in ('license', 'license_details'))
    if re.search(r'(?i)pre-1928|before 1928', blob):
        flags.append('upstream-uses-1928-line')
    if re.search(r'(?i)deceased\s*>?\s*70|70\+? years', blob):
        flags.append('upstream-life-plus-70-reasoning')
    if re.search(r'(?i)migne', str(sidecar.get('license_details') or '')) and not re.search(
            r'(?i)migne|patrologia', ' '.join(str(sidecar.get(k) or '') for k in ('source_name', 'description'))):
        flags.append('boilerplate-rights-claim')
    return flags


def hold_for(unit='', sidecar=None):
    """The key of the owner hold covering this unit path (or a file path under it) or this sidecar, or None."""
    u = str(unit or '').strip('/')
    urls = ' '.join(str((sidecar or {}).get(k) or '') for k in ('source_url', 'upstream_url')).lower()
    for key, h in HOLDS.items():
        if any(u == p or u.startswith(p + '/') for p in h['units']) or any(s.lower() in urls for s in h['source_urls']):
            return key
    return None


def gate(sidecar, *, path='', collection='', file_year=None, today=None):
    """Decide one file or unit. `sidecar` is the upstream record (dict) or None; `file_year` is a per-file edition
    year when the adapter knows one (it overrides the sidecar's collection-level dates)."""
    today = today or datetime.date.today()
    cutoff = rights_rule.pd_last_year(today)
    path_years = [int(y) for y, _ in _YEAR.findall(path or '')]
    late_path = [y for y in path_years if y > cutoff]

    def verdict(tier, reasons, **kw):
        return Verdict(tier=tier, decision=DECISION[tier], cutoff_year=cutoff, reasons=reasons, **kw)

    if collection in EXCLUDED_COLLECTIONS:
        return verdict('script-only', [f'collection policy: {collection} is copyrighted modern magisterium'],
                       license_claim=(sidecar or {}).get('license'))
    if not sidecar:
        hold = hold_for(path)
        if hold:
            return verdict('needs-cutoff-review', ['no provenance sidecar', f'owner hold ({hold}): {HOLDS[hold]["reason"]}'],
                           hold=hold, flags=['owner-hold'])
        if late_path:
            return verdict('needs-cutoff-review', ['no provenance sidecar', f'path names {late_path[0]}, after {cutoff}'])
        return verdict('unverified', ['no provenance sidecar: rights cannot be read, so the file fails closed'])

    claim, url = sidecar.get('license'), sidecar.get('license_url')
    tier, flags = classify_license(claim, url)
    flags += _quality_flags(sidecar, cutoff)
    credit = sidecar.get('credit') or {}
    attr_req = bool(sidecar.get('attribution_required'))
    attr = (sidecar.get('attribution_text') or '').strip() or None
    common = dict(flags=flags, license_claim=claim, license_url=url, attribution_required=attr_req or tier == 'CC-BY-4.0',
                  attribution_text=attr)
    reasons = [f'upstream license: {claim}']

    hold = hold_for(path, sidecar)
    if hold:
        return verdict('needs-cutoff-review', reasons + [f'owner hold ({hold}): {HOLDS[hold]["reason"]}'], hold=hold,
                       **{**common, 'flags': flags + ['owner-hold']})

    if tier == 'PD':
        if 'pd-dedication' in flags:
            return verdict('PD', reasons + ['public-domain dedication named in the license'], cutoff_verified=True,
                           cutoff_basis='dedication', rights_basis='open-license', **common)
        year = file_year if file_year is not None else latest_year(credit.get('publication_year'))
        if year is None and file_year is None and not credit.get('publication_year'):
            year = latest_year(sidecar.get('license'))
        if file_year is None and WATCH_SERIES.search(' '.join(str(sidecar.get(k) or '') for k in ('source_name', 'description'))):
            return verdict('needs-cutoff-review', reasons + [
                'series continues past the line: each file needs its own volume year (collection-level dates only)'],
                first_published_year=year, **common)
        if year is None:
            given = credit.get('publication_year')
            why = (f'edition date "{given}" is open-ended or names no year' if given else
                   'no edition year: the claim dates the author or the work, not the edition the text follows')
            return verdict('needs-cutoff-review', reasons + [why], **common)
        if year > cutoff:
            return verdict('needs-cutoff-review', reasons + [f'edition year {year} is after {cutoff}'],
                           first_published_year=year, **common)
        if late_path:
            return verdict('needs-cutoff-review', reasons + [f'path names {late_path[0]}, after {cutoff}'],
                           first_published_year=year, **common)
        return verdict('PD', reasons + [f'edition year {year} is on or before {cutoff}'], first_published_year=year,
                       cutoff_verified=True, cutoff_basis='date', rights_basis='pd-date', **common)

    if tier == 'CC-BY-4.0':
        if not attr:
            return verdict('unverified', reasons + ['CC BY 4.0 without an attribution text to carry'], **common)
        return verdict('CC-BY-4.0', reasons + ['attribution text recorded and required on every passage'],
                       rights_basis='open-license', **common)
    if tier in ('CC-BY-NC-SA', 'NC-other'):
        return verdict(tier, reasons + ['non-commercial terms: link-only, never fetched or stored'], **common)
    if tier == 'script-only':
        return verdict(tier, reasons + ['copyrighted: excluded from ingestion'], **common)
    return verdict('unverified', reasons + ['license unclear or outside the allowed list'], **common)


def normalize_tier(name):
    name = TIER_ALIASES.get(name, name)
    if name not in TIERS:
        raise ValueError(f'unknown license tier {name!r}')
    return name

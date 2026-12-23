"""The hosting rule, stated once (owner rule change, November 15, 2026; docs/PROJECT-RULES.md rule 1).

There is no fixed publication-date cutoff. A full text is hosted only when that edition's basis for
hosting is recorded with evidence. Public domain in the United States by date is the usual basis:
a work first published in the year `pd_last_year()` or earlier is out of US copyright (95 years from
publication), and the line moves forward one year every January 1. A later edition needs one of the
other recorded bases. Unknown rights fail closed.

Import `pd_last_year`, `pd_by_date`, and `RULE_SENTENCE` instead of writing a year into copy, asserts,
or tests. Stable rights-code IDs that name 1931 (for example `U1a_1931_63_...`) are historical
classification labels and stay as they are.
"""
import datetime
import re

TERM = 95  # 17 U.S.C. 304(b): 95 years from publication, running to the end of the calendar year

# The recorded bases a hosted edition may carry (provenance `rightsBasis`; README of bibliotheca-texts).
BASES = {
    'pd-date': 'Public domain in the United States by date of first publication',
    'pd-nonrenewal': 'Public domain in the United States: no renewal (US work, 1931 to 1963; renewal search and URAA check recorded)',
    'pd-defect': 'Public domain in the United States: published without notice or with a defective notice (evidence recorded)',
    'open-license': 'Open license (the license is named and its text retained)',
    'permission': 'Permission granted (the grant is quoted and dated)',
}


def pd_last_year(today=None):
    """The last first-publication year that is public domain in the US by date (1930 during 2026)."""
    return (today or datetime.date.today()).year - TERM - 1


def pd_by_date(year, today=None):
    return year is not None and int(year) <= pd_last_year(today)


def pd_enters(year):
    """January 1 on which a work first published in `year` enters the US public domain by date."""
    return datetime.date(int(year) + TERM + 1, 1, 1)


def rule_sentence(today=None):
    y = pd_last_year(today)
    return (f'We host a full text only when that edition’s basis is recorded with evidence. Public domain in the '
            f'United States by date is the usual basis: in {y + 1 + TERM}, that means first published in {y} or earlier, '
            f'and the line moves forward one year each January 1. A later edition is hosted only with written '
            f'evidence of another basis (no renewal, a defective notice, an open license, or the holder’s '
            f'permission). When we cannot confirm a book’s rights, we do not host it.')


RULE_SENTENCE = rule_sentence()


# --- pd-nonrenewal (owner prompt, November 15, 2026; Part 1) -------------------------------------------------------
# A US work first published 1931 to 1963 whose copyright was never renewed. The structured evidence lives in the
# edition's source record (data/sources/<edition>.json) under `nonRenewal`; the edition keeps `rightsEvidence` as plain
# sentences. `nonrenewal_problems()` returns every way a record falls short; an empty list means it passes.
NONRENEWAL_YEARS = (1931, 1963)
NO_RENEWAL = 'no renewal found'
HATHI_CODES = {'pd', 'pdus', 'ic', 'icus', 'und', 'op', 'orph', 'nobody', 'pd-pvt', 'cc-zero', 'cc-by-4.0'}


def nonrenewal_problems(ev):
    """Problems with a `nonRenewal` evidence record (dict); [] when it passes."""
    if not isinstance(ev, dict) or not ev:
        return ['missing evidence']
    p = []
    year = ev.get('firstPublicationYear')
    if not isinstance(year, int) or not NONRENEWAL_YEARS[0] <= year <= NONRENEWAL_YEARS[1]:
        p.append('first publication year must be 1931 to 1963')
    if ev.get('firstPublicationCountry') != 'US':
        p.append('first publication must be in the United States (firstPublicationCountry "US")')
    for k in ('firstPublicationPlace', 'firstPublicationPublisher'):
        if not str(ev.get(k, '')).strip():
            p.append(f'{k} missing')
    searches = ['stanford', 'nypl'] + (['copyrightOffice'] if isinstance(year, int) and year >= 1950 else [])
    for k in searches:  # a renewal for a 1950 or later book fell due in 1978 or later: the Copyright Office's own records
        s = ev.get(k) or {}
        if s.get('result') != NO_RENEWAL or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(s.get('checked', ''))):
            p.append(f'{k} search missing, dated wrong, or not "{NO_RENEWAL}"')
    if ev.get('hathitrust') is not None and ev['hathitrust'] not in HATHI_CODES:
        p.append('hathitrust rights code not a HathiTrust code (quote it exactly, or leave it out)')
    if len(str(ev.get('uraa', '')).strip()) < 40:
        p.append('URAA line missing: say how first publication abroad was ruled out')
    if not str(ev.get('scan', '')).strip():
        p.append('scan missing: name the printing the hosted text follows')
    return p


# --- Three-layer rights intake schema (underlying work / translation / editorial apparatus) -------------------------
# Forces factual extraction without any prose verdict escape slot. Models fill the facts; `evaluate_intake()` computes
# hostability deterministically and fails closed on any missing, ambiguous, foreign-only, or in-copyright layer.
RENEWAL_NOTICE_VALUES = ('y', 'n', 'unchecked')
LAYER_PRESENCE_VALUES = ('present', 'absent', 'unknown')
LAYER_STATUS_VALUES = ('pd_us', 'pd_foreign', 'in_copyright', 'open_license', 'permission', 'unknown')
NULL_REASONS = ('not_on_page', 'illegible', 'page_missing')
INTAKE_LAYERS = ('underlyingWork', 'translationLayer', 'editorialApparatus')


def intake_problems(record):
    """Validate a typed three-layer rights intake record (dict); returns [] when valid."""
    if not isinstance(record, dict) or not record:
        return ['missing intake record']
    p = []
    if 'verdict' in record:
        p.append('verdict field forbidden: rules engine computes status from facts')

    imprint_year = record.get('imprintYear')
    if imprint_year is None:
        if record.get('nullReason') not in NULL_REASONS:
            p.append(f'imprintYear is null without valid nullReason in {NULL_REASONS}')
    elif not isinstance(imprint_year, int) or isinstance(imprint_year, bool):
        p.append('imprintYear must be an int or null')

    copy_years = record.get('copyrightYears')
    if not isinstance(copy_years, list) or any(
        not isinstance(y, int) or isinstance(y, bool) for y in copy_years
    ):
        p.append('copyrightYears must be a list of ints')

    claimant = record.get('claimant')
    if claimant is not None and not isinstance(claimant, str):
        p.append('claimant must be a string or null')

    if record.get('renewalNotice') not in RENEWAL_NOTICE_VALUES:
        p.append(f'renewalNotice must be one of {RENEWAL_NOTICE_VALUES}')

    for layer_name in INTAKE_LAYERS:
        layer = record.get(layer_name)
        if not isinstance(layer, dict):
            p.append(f'{layer_name} must be an object')
            continue
        presence = layer.get('present')
        if presence not in LAYER_PRESENCE_VALUES:
            p.append(f'{layer_name}.present must be one of {LAYER_PRESENCE_VALUES}')
            continue
        if presence == 'present':
            if layer.get('status') not in LAYER_STATUS_VALUES:
                p.append(f'{layer_name}.status must be one of {LAYER_STATUS_VALUES}')
            year = layer.get('year')
            if year is not None and (not isinstance(year, int) or isinstance(year, bool)):
                p.append(f'{layer_name}.year must be an int or null')
            if not str(layer.get('evidence', '')).strip():
                p.append(f'{layer_name}.evidence missing')
    return p


def evaluate_intake(record, today=None):
    """Deterministically evaluate a three-layer rights intake record. Always fails closed."""
    problems = intake_problems(record)
    if problems:
        return {
            'hostable': False,
            'basis': None,
            'blockingLayers': [],
            'problems': problems,
        }

    blocking = []
    bases_used = []
    for layer_name in INTAKE_LAYERS:
        layer = record[layer_name]
        presence = layer['present']
        if presence == 'absent':
            continue
        if presence == 'unknown':
            blocking.append(layer_name)
            continue

        status = layer['status']
        year = layer.get('year')
        if status == 'pd_us':
            if year is not None and pd_by_date(year, today):
                bases_used.append('pd-date')
            elif year is not None and NONRENEWAL_YEARS[0] <= year <= NONRENEWAL_YEARS[1]:
                nr_probs = nonrenewal_problems(layer.get('nonRenewal'))
                if not nr_probs:
                    bases_used.append('pd-nonrenewal')
                else:
                    blocking.append(layer_name)
            else:
                blocking.append(layer_name)
        elif status == 'open_license':
            bases_used.append('open-license')
        elif status == 'permission':
            bases_used.append('permission')
        else:
            blocking.append(layer_name)

    if blocking:
        return {
            'hostable': False,
            'basis': None,
            'blockingLayers': blocking,
            'problems': [],
        }

    basis = None
    for candidate in ('permission', 'open-license', 'pd-nonrenewal', 'pd-date'):
        if candidate in bases_used:
            basis = candidate
            break
    return {
        'hostable': True,
        'basis': basis,
        'blockingLayers': [],
        'problems': [],
    }

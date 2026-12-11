# -*- coding: utf-8 -*-
"""Quercetin interventional-trial census for Paper 1, Section 4.3.

Input   raw_all.json   the unmodified ClinicalTrials.gov response, retrieved
                       2026-12-10 for interventional studies whose intervention
                       field matches "quercetin" (132 records).
Output  census.csv     one row per retrieved record, with the screening verdict
        census.json    the tallies quoted in the text and in Table 2

Screening rule: a record is counted only if the string "quercetin"
(case-insensitive) appears in at least one of its intervention NAMES. Records
in which quercetin appears only in accompanying text, or as an unnamed
constituent of a proprietary formulation, are retrieved by the registry query
but excluded here.
"""
import json, csv, collections, os

HERE = os.path.dirname(os.path.abspath(__file__))
IMPLAUSIBLE = 100000          # enrollment figures at or above this are treated as registry errors
# Keyword screen for oncology relevance. It is deliberately wide, because its
# job is to catch candidates for review, not to decide them: a trial of
# quercetin for mucositis in patients with blood dyscrasias is an oncology
# trial and names no cancer at all.
ONC = ('cancer', 'carcinom', 'neoplas', 'tumor', 'tumour', 'leukem', 'lymphom',
       'myelom', 'glioma', 'sarcom', 'melanom', 'oncolog', 'malignan', 'squamous',
       'chemotherap', 'car-t', 'radiotherap', 'mucositis', 'dyscrasia',
       'stem cell transplant', 'fanconi')

# Reviewed classification of the oncology records by the purpose quercetin
# serves in each, which is the distinction Table 2 turns on. Every record the
# keyword screen flags must appear here or in NOT_ONCOLOGY, so that a later
# re-run of the search reports any new trial instead of dropping it silently.
PURPOSE = {
    'NCT04733534': 'senolytic', 'NCT05724329': 'senolytic', 'NCT06355037': 'senolytic',
    'NCT06940297': 'senolytic', 'NCT07025226': 'senolytic', 'NCT02652052': 'senolytic',
    'NCT00003365': 'chemoprevention', 'NCT01538316': 'chemoprevention',
    'NCT03476330': 'chemoprevention', 'NCT01720147': 'chemoprevention',
    'NCT02989129': 'supportive', 'NCT01732393': 'supportive',
    'NCT06615752': 'cytotoxic', 'NCT05680662': 'cytotoxic',
    'NCT01912820': 'pharmacokinetic',
    'NCT05456022': 'encapsulated',
    'NCT00455416': 'dietary',
}
# Flagged by the keyword screen on a word used in a non-oncology sense.
NOT_ONCOLOGY = {'NCT04578158', 'NCT07182526'}

# Quercetin is the antineoplastic agent itself in none of them. In three it is
# given to patients who have a haematological malignancy, for another purpose.
HAEM_SETTING = {'NCT01732393', 'NCT02652052', 'NCT06940297'}
STOPPED = {'WITHDRAWN', 'TERMINATED', 'SUSPENDED'}


def named(rec):
    return any('quercetin' in (i or '').lower() for i in rec.get('interventions') or [])


def flagged(rec):
    hay = (' '.join(rec.get('conditions') or []) + ' ' + rec.get('title', '') + ' '
           + ' '.join(rec.get('interventions') or [])).lower()
    return any(k in hay for k in ONC)


def oncology(rec):
    return rec['nct_id'] in PURPOSE


def main():
    raw = json.load(open(os.path.join(HERE, 'raw_all.json')))
    items = raw['items']

    with open(os.path.join(HERE, 'census.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['nct_id', 'quercetin_named', 'oncology', 'status', 'phase',
                    'enrollment', 'start_date', 'conditions', 'interventions', 'title'])
        for r in items:
            w.writerow([r['nct_id'], int(named(r)), int(named(r) and oncology(r)),
                        r['status'], '/'.join(r.get('phase') or []),
                        r.get('enrollment') if r.get('enrollment') is not None else '',
                        r.get('start_date') or '',
                        '; '.join(r.get('conditions') or []),
                        '; '.join(r.get('interventions') or []),
                        r.get('title', '')])

    inc = [r for r in items if named(r)]
    ph = collections.Counter()
    for r in inc:
        for p in r.get('phase') or ['MISSING']:
            ph[p] += 1
    usable = [r for r in inc
              if r.get('enrollment') is not None and r['enrollment'] < IMPLAUSIBLE]

    out = {
        'registry': 'ClinicalTrials.gov',
        'retrieved': '2026-12-10',
        'query': 'intervention = quercetin; study type = interventional; no other filter',
        'records_retrieved': len(items),
        'quercetin_named_among_interventions': len(inc),
        'excluded_not_named': len(items) - len(inc),
        'phase_tallies': {k: ph[k] for k in
                          ['EARLY_PHASE1', 'PHASE1', 'PHASE2', 'PHASE3', 'PHASE4', 'NA']
                          if ph[k]},
        'enrollment_records_usable': len(usable),
        'enrollment_sum_usable': sum(r['enrollment'] for r in usable),
        'enrollment_no_figure': [r['nct_id'] for r in inc if r.get('enrollment') is None],
        'enrollment_implausible': [[r['nct_id'], r['enrollment']] for r in inc
                                   if (r.get('enrollment') or 0) >= IMPLAUSIBLE],
        'stopped_early': [[r['nct_id'], r['status'], r.get('enrollment'),
                           r.get('start_date')] for r in inc if r['status'] in STOPPED],
        'oncology_records': sorted(r['nct_id'] for r in inc if oncology(r)),
        'oncology_by_purpose': {},
        'haematological_setting': sorted(HAEM_SETTING),
        'antineoplastic_in_haematological_malignancy': 0,
        'in_cll_by_any_route': 0,
        'status_tallies': dict(collections.Counter(r['status'] for r in inc).most_common()),
    }

    # Every flagged record must have been reviewed, or the classification is
    # out of date with the search and Table 2 would be quietly wrong.
    unreviewed = sorted(r['nct_id'] for r in inc
                        if flagged(r) and r['nct_id'] not in PURPOSE
                        and r['nct_id'] not in NOT_ONCOLOGY)
    if unreviewed:
        raise SystemExit('unreviewed oncology candidates, classify them in '
                         'PURPOSE or NOT_ONCOLOGY: ' + ', '.join(unreviewed))

    by = collections.defaultdict(list)
    for r in inc:
        if oncology(r):
            by[PURPOSE[r['nct_id']]].append(r)
    for k, v in by.items():
        ph = sorted({p for r in v for p in (r.get('phase') or ['NA'])})
        out['oncology_by_purpose'][k] = {
            'n': len(v), 'phases': ph,
            'nct': sorted(r['nct_id'] for r in v),
            'enrollment': sum(r['enrollment'] for r in v
                              if r.get('enrollment') is not None
                              and r['enrollment'] < IMPLAUSIBLE)}
    json.dump(out, open(os.path.join(HERE, 'census.json'), 'w'), indent=1)
    for k, v in out.items():
        print(f'{k}: {v}')


if __name__ == '__main__':
    main()

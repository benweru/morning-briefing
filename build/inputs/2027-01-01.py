import json, os, re, sys, datetime as dt

D = '2027-01-01'
live = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json', encoding='utf-8'))
dr = live['dropped']
sh = [{'name': n, 'ok': s['ok'], 'pulled': s['pulled'], 'fresh': s['fresh'], 'kept': s['kept'], 'error': s.get('error')} for n, s in live['sources'].items()]
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json', encoding='utf-8'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name': 'MyJobMag personalised (signed-in browser)', 'ok': True, 'pulled': mj['total_listings'], 'fresh': None, 'kept': 0, 'error': None})
news = json.load(open(f'/workspace/build/inputs/news-{D}.json', encoding='utf-8'))
prep = '/workspace/briefing-prep-2027-01-01'
canon = json.load(open(f'{prep}/canonical.json', encoding='utf-8'))

def dr_row(url, title, company, loc, reason, code, posted='', via='', ver=''):
    return dict(url=url, title=title, company=company, location_as_stated=loc, reason=reason, reason_code=code,
                posted=posted, salary_as_shown='', experience_asked='', found_via=via, verified=ver, note='')

def card(rank, tier, url, title, company, loc, posted, salary, exp, fit, gaps, via, ver, local=False, employer_deadline=None):
    d = dict(rank=rank, tier=tier, url=url, title=title, company=company, location_as_stated=loc, posted=posted,
             salary_as_shown=salary, experience_asked=exp, found_via=via, verified=ver, fit=fit, gaps=gaps,
             hand_checked='Hand-checked 1 Jan')
    if local:
        d['local'] = True
    if employer_deadline is not None:
        d['employer_deadline'] = employer_deadline
    return d

WF = 'Wellfound (signed-in browser pass)'
WFV = f'Wellfound posting opened in box browser {D}'
hand_jobs = [
    card(1, 'top', 'https://wellfound.com/jobs/5403850-project-ml-genai-winter-intern', 'Project ML & GenAI – Winter Intern', 'ASPIRE10X',
         'Remote only; hires remotely Everywhere (company in India and the United Kingdom)', '2026-12-26', 'Not shown',
         'Internship; currently enrolled in or recently graduated from a CS, Data Science, AI or related programme',
         'Supports ML and GenAI projects with Python, data preprocessing, LLM prompt engineering and information extraction, agentic workflows and proof-of-concept integration: matches your Agentic AI Workflow Engine capstone, your capstone fine-tuning, and the LLM integrations in the n8n loan pipeline at Kwara.',
         'A full-time remote internship with no pay shown; it wants PyTorch, TensorFlow or scikit-learn and cloud platforms (AWS, Azure, GCP), and the work is on biomedical and drug-discovery data, which is not on your CV. Posted about 6 days ago with no closing date shown.',
         WF, WFV),
]

hand_dropped = [
    dr_row('https://wellfound.com/jobs/5377133-founding-mobile-ai-agent-engineer', 'Founding Mobile AI Agent Engineer', 'Lusor',
           'Remote (Everywhere)', 'Same Wellfound listing (job 5377133) already shown on 23 December as "Remote Developer - Mobile AI Agent Workflows"; retitled and marked reposted today, not a new role', 'other', '2026-12-31', WF, WFV),
    dr_row('https://jobicy.com/jobs/173461-software-engineer-ii-risk-engineering', 'Software Engineer II, Risk Engineering', 'Flex',
           'Anywhere', 'The posting says Flex is looking for a Senior Software Engineer for this Risk Engineering role', 'experience', '2026-12-30', 'Jobicy', f'Jobicy posting opened {D}'),
    dr_row('https://jobicy.com/jobs/173561-cloud-field-engineer-2', 'Cloud Field Engineer', 'Canonical', 'Anywhere',
           'Stale: Canonical employer posting first published 2024-07-24 (Greenhouse job 6132532), more than 30 days before this briefing; Jobicy lists 2026-12-30', 'stale', '2024-07-24', 'Jobicy', f'Canonical Greenhouse posting checked {D}'),
    dr_row('https://www.myjobmag.co.ke/job/information-technology-communications-authority-of-kenya-6', 'Information Technology - Attachment', 'Communications Authority of Kenya', 'Nairobi, KE',
           'Attachment role (the listing title is "Information Technology - Attachment"); attachments are for students, and you have graduated', 'requirement', '2026-12-30', 'MyJobMag', f'Posting listed in Kenya scan {D}'),
]
hand_dropped.append(dr_row('https://www.fuzu.com/kenya/jobs/operations-assistant-it-support-operations-world-university-service-of-canada',
    'Operations Assistant (IT Support & Operations) at World University Service of Canada | Fuzu', 'Company not named in posting', 'Kakuma, Kenya',
    'Fuzu copy of the WUSC Operations Assistant (IT Support & Operations) role already shown on 25 December from MyJobMag', 'other', '2026-12-26', 'Fuzu', f'Posting page opened {D}'))
_fuzu = {
    'Software Engineer - Solutions Engineering': 'https://www.fuzu.com/kenya/jobs/software-engineer-solutions-engineering-canonical-43d5b770',
    'Software Maintenance Engineer': 'https://www.fuzu.com/kenya/jobs/software-maintenance-engineer-canonical-9c07c2e9',
    'Software Engineer - Cloud Images': 'https://www.fuzu.com/kenya/jobs/software-engineer-cloud-images-canonical-d9373b55',
    'Software Engineer - Edge AI': 'https://www.fuzu.com/kenya/jobs/software-engineer-edge-ai-canonical',
    'Software Engineer - App Stores': 'https://www.fuzu.com/kenya/jobs/software-engineer-app-stores-canonical-27ee7b17',
    'Software Engineer - Digital Workplace': 'https://www.fuzu.com/kenya/jobs/software-engineer-digital-workplace-canonical-b108a4a9',
}
kl = json.load(open(f'/workspace/job-search-plus/out/kenya-live-{D}.json', encoding='utf-8'))
_klby = {j['url']: j for j in kl['jobs']}
for t, u in _fuzu.items():
    g = canon[t][0]
    first = g['first'][:10]
    hand_dropped.append(dr_row(u, t, 'Canonical', _klby[u]['location'],
        f'Stale: Canonical employer posting first published {first} (Greenhouse job {g["id"]}), more than 30 days before this briefing; Fuzu lists {_klby[u]["posted"]}',
        'stale', first, 'Fuzu', f'Canonical Greenhouse posting checked {D}'))

_hv = f'Himalayas posting opened in box browser {D}'
_up = dr_row('https://himalayas.app/companies/utility-profit/jobs/full-stack-software-engineer-ai-automation',
    'Full Stack Software Engineer — AI & Automation', 'Utility Profit',
    'Fully remote: open to candidates worldwide, with a strong preference for candidates based in Mexico or the United States because of team collaboration and time-zone overlap.',
    'Stale: Himalayas says open since 2026-09-21, more than 30 days before this briefing, although still accepting applications until 2027-02-28. Also too senior: Himalayas lists Senior and the description asks for a mid-to-senior engineer with substantial experience shipping and supporting production web applications; you have about 1 year.',
    'stale', 'Himalayas open since 2026-09-21', 'Himalayas', _hv)
_up['salary_as_shown'] = 'Competitive salary paid in USD.'
_up['experience_asked'] = 'Mid-to-senior; substantial experience shipping and supporting production web applications'
hand_dropped.append(_up)
_ch = dr_row('https://himalayas.app/companies/call-a-human/jobs/ai-engineer',
    'AI Engineer', 'Call a Human',
    'Open to candidates from all countries. Hiring timezones: Americas +/- 0 hours, and 1 other timezone; UTC offsets -11, -10, -9, -8, -7, -6, -5, -4, -3.50, -3, -2, 0, 12, 13, 14.',
    "Hiring timezones exclude Kenya (UTC+3); the posting says you must be able to work during the core hours of one of the listed timezones and requires Monday to Friday, 9 to 5 US Eastern.",
    'location', '2026-12-30', 'Himalayas', _hv)
_ch['salary_as_shown'] = '$1,000 – $12,000 per month'
hand_dropped.append(_ch)

feed_jobs = []
feed_health = {
    'MyJobMag personalised': {
        'pulled': mj['total_listings'], 'pulled_is_approximate': False, 'kept': len(feed_jobs),
        'signed_in': bool(mj.get('signed_in')), 'error': None,
    },
}
extra_src = ['Wellfound (signed-in browser)', 'MyJobMag personalised (signed-in browser)', 'Fuzu']
extra_cov = [
    {'source': 'MyJobMag personalised (signed-in browser)', 'read': mj['pages_read'], 'total': mj['pages_total'], 'unit': 'pages',
     'complete': mj['pages_read'] == mj['pages_total'] and bool(mj.get('signed_in')),
     'note': f"{mj['total_listings']} listings across {mj['pages_read']} of {mj['pages_total']} pages (signed in)"},
    {'source': 'Wellfound (signed-in browser)', 'read': wf['results_read'], 'total': wf['cards_loaded'], 'unit': 'results',
     'complete': bool(wf.get('complete')) and wf['results_read'] == wf['cards_loaded'],
     'note': f"{wf['cards_loaded']} job cards read to the end of the list, {wf['within_last_week']} from the last week"},
]
sh.append({'name': 'Wellfound (signed-in browser, remote everywhere, 0-5 years)', 'ok': True, 'pulled': wf['results_read'], 'fresh': wf['within_last_week'],
           'kept': sum(1 for j in hand_jobs if j['found_via'] == WF), 'error': None})

run = {
    'schema_version': 1,
    'run_date': D,
    'checked_at': dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
    'sources': {
        'jobs': list(live['sources'].keys()) + extra_src,
        'news': sorted({s['source'] for g in news['groups'] for s in g['stories']}),
    },
    'search_health': {
        'window_days': live['window_days'],
        'pulled': live['pulled'],
        'kept_after_filters': len(live['kept']),
        'fresh_shortlisted': len(hand_jobs),
        'generated_by': 'job-search-plus/live/remote_live.py + browser pass',
        'sources': sh,
        'coverage': live['coverage'] + extra_cov,
    },
    'counts': {
        'pulled': live['pulled'],
        'pulled_is_approximate': False,
        'filtered_out': {
            'older_than_30_days': dr['older_than_window'] + dr['repost_over_30d'],
            'senior_title': dr['senior_or_excluded'],
            'not_target_role': dr['not_target_role'],
            'location_or_timezone': dr['location'],
        },
        'filtered_out_is_approximate': False,
    },
    'method': {
        'filtering_summary': (
            f"The live search pulled {live['pulled']:,} postings across all {len(live['coverage'])} covered sources; "
            f"{dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, "
            f"{dr['senior_or_excluded']:,} senior or excluded titles, {dr['not_target_role']:,} not target roles and "
            f"{dr['location']:,} failed Kenya eligibility. "
            f"The signed-in browser pass read the MyJobMag personalised feed to its last page ({mj['pages_read']} of {mj['pages_total']}, {mj['total_listings']} listings) "
            f"and all {wf['cards_loaded']} Wellfound job cards ({wf['within_last_week']} from the last week)."
        ),
    },
    'jobs': hand_jobs,
    'dropped': hand_dropped,
    'news': news,
    'feed_health': feed_health,
    'feed_jobs': feed_jobs,
}
json.dump(run, open(f'/workspace/briefing-site/data/runs/{D}.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('Wrote run JSON:', D, 'hand_jobs:', len(hand_jobs), 'hand_dropped:', len(hand_dropped), 'feed_jobs:', len(feed_jobs))

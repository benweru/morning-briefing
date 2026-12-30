import json, os, datetime as dt

D = '2026-12-30'
live = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json', encoding='utf-8'))
dr = live['dropped']
sh = [{'name': n, 'ok': s['ok'], 'pulled': s['pulled'], 'fresh': s['fresh'], 'kept': s['kept'], 'error': s.get('error')} for n, s in live['sources'].items()]
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json', encoding='utf-8'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name': 'MyJobMag personalised (signed-in browser)', 'ok': True, 'pulled': mj['total_listings'], 'fresh': None, 'kept': 0, 'error': None})
news = json.load(open(f'/workspace/build/inputs/news-{D}.json', encoding='utf-8'))

def dr_row(url, title, company, loc, reason, code, posted='', via='', ver=''):
    return dict(
        url=url, title=title, company=company, location_as_stated=loc,
        reason=reason, reason_code=code, posted=posted,
        salary_as_shown='', experience_asked='', found_via=via, verified=ver, note=''
    )

def card(rank, tier, url, title, company, loc, posted, salary, exp, fit, gaps, via, ver, local=False, employer_deadline=None):
    d = dict(
        rank=rank, tier=tier, url=url, title=title, company=company,
        location_as_stated=loc, posted=posted, salary_as_shown=salary,
        experience_asked=exp, found_via=via, verified=ver, fit=fit, gaps=gaps,
        hand_checked='Hand-checked 30 Dec',
    )
    if local:
        d['local'] = True
    if employer_deadline is not None:
        d['employer_deadline'] = employer_deadline
    return d


WF = 'Wellfound (signed-in browser pass)'
WFV = f'Wellfound posting opened in box browser {D}'
hand_jobs = [
    card(1, 'stretch', 'https://wellfound.com/jobs/5434364-founding-full-stack-engineer-typescript-react-node-js', 'Founding Full-Stack Engineer (TypeScript / React / Node.js)', 'BurlStack',
         'Remote only; hires remotely Everywhere', '2026-12-29', '$90k – $140k • No equity',
         '3+ years building and shipping production web applications with TypeScript, React, and Node.js',
         'Wants someone to ship a web dashboard and backend APIs, design PostgreSQL data models and integrate Docker: matches your full-stack work as Full Stack, AI & Automation Engineer at Kwara, your Python APIs and n8n automation there, PostgreSQL and Docker, and React/TypeScript from Chumz.',
         'Asks 3+ years with TypeScript, React and Node.js against your about 1-2 years; Node.js is not on your CV, your React/TypeScript experience is from Chumz, and this is a pre-launch startup building CI/CD and release tooling.',
         WF, WFV),
    card(2, 'stretch', 'https://wellfound.com/jobs/5431971-mid-level-software-developer', 'Mid-level Software Developer', 'Ghost Ace',
         'Fully remote, open to people anywhere in the world; hires remotely Everywhere', '2026-12-28',
         '$130k – $160k • 0.75% – 1.0% equity', '3+ years of professional web development',
         'Wants end-to-end web features across the database, API and page, including payments and testing: matches your full-stack work at Kwara, APIs, webhooks and UAT loan simulator there, and React, Next.js and TypeScript from Chumz.',
         'Asks 3+ years of professional web development and strong React, Next.js, Node.js and TypeScript; you have about 1-2 years, Node.js is not on your CV, and neither are Cloudflare Workers, Stripe or Clerk (your payments work is the M-PESA wallet prototype).',
         WF, WFV),
    card(3, 'evergreen', 'https://himalayas.app/companies/moneyhash/jobs/integrations-support-engineer-remote-emea', 'Integrations Support Engineer [Remote | EMEA]', 'MoneyHash',
         '[Remote | EMEA]; Remote-first across EMEA time zones (Himalayas country list includes Kenya)',
         'Himalayas listed 2026-10-08', 'Not shown', 'Mid-level; payment provider integration experience required',
         'Scopes payment integrations from API documentation, JSON payloads and webhook specifications: builds on your fintech work as Full Stack, AI & Automation Engineer at Kwara, where you built Python APIs and n8n loan-pipeline integrations, and on your M-PESA wallet prototype; you also used Notion for your team\'s Kanban board at Kwara.',
         'This is a contractor role and you will not write code; it calls hands-on scoping or delivering of payment provider integrations non-negotiable, also wants experience managing external contractors or vendors, and your CV does not show MENA/GCC payment integrations. Himalayas listed it on 8 Oct 2026; apply before 26 Feb 2027.',
         'Himalayas API', f'Himalayas and Rippling postings opened in box browser {D}', employer_deadline='Not shown'),
]
hand_jobs[2]['note'] = 'Himalayas says Apply before Feb 26, 2027; Rippling shows no deadline. Employer page: https://ats.rippling.com/moneyhash/jobs/6f17968b-6a59-4779-89dd-a8fab661bc07'

hand_dropped = [
    dr_row('https://wellfound.com/jobs/5432004-full-stack-software-engineering-intern', 'Full-Stack Software Engineering Intern', 'Voushify',
           'Fully remote; hires remotely Everywhere', 'Student-only: unpaid internship requiring candidates currently pursuing a bachelor’s or master’s degree; Ben has graduated', 'requirement', '2026-12-28', WF, WFV),
    dr_row('https://wellfound.com/jobs/5435133-devops-sre-data-engineer', 'DevOps / SRE / Data Engineer', 'Opalina Technologies',
           'Phoenix, AZ / Charlotte, NC (USA); Hybrid / Remote', 'US citizens or Green Card holders only; asks 5+ years', 'location', '2026-12-29', WF, WFV),
    dr_row('https://himalayas.app/companies/deccan-ai/jobs/ai-safety-evaluator-japanese', 'AI Safety Evaluator – Japanese', 'Deccan AI',
           'Required Location: Taguig, Philippines; Work Mode: Fully Remote', 'Needs native or near-native Japanese and must live in Taguig, Philippines', 'location', '2026-12-28', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/deccan-ai/jobs/ai-safety-evaluator-indonesian', 'AI Safety Evaluator – Indonesian', 'Deccan AI',
           'Required Location: Taguig, Philippines; Work Mode: Fully Remote', 'Needs native or near-native Indonesian and must live in Taguig, Philippines', 'location', '2026-12-28', 'Himalayas API', ''),
    dr_row('https://wellfound.com/jobs/5433337-1057-ai-engineer', '#1057 - AI Engineer', 'Venon Solutions',
           'Latin America only', 'Latin America only', 'location', '2026-12-24', WF, ''),
]

import sys, re, importlib.util
sys.path.insert(0, '/workspace/build')
import briefing_lib as bl
seen = bl.already_surfaced('/workspace/briefing-site', D)
au, ap = bl.applied_keys()
prep = '/workspace/briefing-prep-2026-12-30'
employer_pages = {}
_pages = json.load(open(f'{prep}/local-chunk-pages/fetched.json', encoding='utf-8'))
_canon = json.load(open(f'{prep}/local-chunk-pages/canonical.json', encoding='utf-8'))
for _k, _v in _canon.items():
    employer_pages[_pages[_k]['url']] = _v

feed_jobs = []
feed_excluded = []
for f in json.load(open(f'{prep}/feed_jobs.json', encoding='utf-8')):
    e = employer_pages.get(f['url'], {})
    info = e.get('info') or {}
    eurl = e.get('final') or ''
    urls = [u for u in [f['url'], eurl] if u]
    first = info.get('posted') or f.get('posted')
    age = bl.expiry_reason(dict(f, posted=first), D)
    applied = any(bl.normalise_url(u) in au for u in urls) or bl._ct_loose(bl._ct_key(f['company'], f['title']), ap)
    prior = bl.seen_blocks(seen, urls, f['company'], f['title'], first)
    if applied:
        feed_excluded.append(dict(title=f['title'], company=f['company'], source=f['source'], url=f['url'], reason='already applied'))
    elif prior[0]:
        feed_excluded.append(dict(title=f['title'], company=f['company'], source=f['source'], url=f['url'], reason='shown in an earlier briefing'))
    elif age:
        hand_dropped.append(dr_row(f['url'], f['title'], f['company'], info.get('location') or f['location'],
            f'Stale: {f["company"]} employer page first posted {first}, more than 30 days before this briefing (older than 30 days); {f["source"]} lists {f["posted"]}',
            age[0], first, f['source'], f'Employer page {eurl} checked {D}'))
    else:
        feed_jobs.append(f)

# Other Canonical listings from the same Fuzu check whose employer pages are also older than 30 days.
_feed_urls = {f['url'] for f in json.load(open(f'{prep}/feed_jobs.json', encoding='utf-8'))}
for _u, _e in employer_pages.items():
    if _u in _feed_urls:
        continue
    _p = next(p for p in _pages.values() if p.get('url') == _u)
    _info = _e.get('info') or {}
    _age = bl.expiry_reason(dict(posted=_info.get('posted') or ''), D)
    if _age:
        hand_dropped.append(dr_row(_u, _p['title'], _p['company'], _info.get('location') or _p.get('location') or '',
            f'Stale: employer page first posted {_info["posted"]}, more than 30 days before this briefing; Fuzu lists {_p["posted"]}',
            _age[0], _info['posted'], 'Fuzu', f'Employer page {_e.get("final")} checked {D}'))

# Exclude blocked platforms and roles whose closing date has passed across today's candidate pools.
kl = json.load(open(f'/workspace/job-search-plus/out/kenya-live-{D}.json', encoding='utf-8'))
cands = {c['url']: c for c in json.load(open(f'{prep}/candidates.json', encoding='utf-8'))}
_decided = {j['url'] for j in hand_jobs + hand_dropped + feed_jobs + feed_excluded}
for j in live['kept'] + kl['jobs'] + bp['wellfound']['roles'] + mj['listings']:
    u = j.get('url')
    if not u or u in _decided or not u.startswith('http'):
        continue
    c = cands.get(u, {})
    en = c.get('enrich') or {}
    own = ' '.join(str(x or '') for x in [j.get('company'), u, j.get('source'), j.get('desc'), j.get('description'), c.get('desc'), en.get('jd'), en.get('apply_url')])
    reason = code = None
    if re.search(r'micro1', own, re.I):
        reason, code = 'micro1 listing; micro1 listings are excluded', 'other'
    elif re.search(r'rhevia\.app', own, re.I):
        reason, code = 'Application routes through rhevia.app, which charges applicants a fee', 'other'
    else:
        deadline = j.get('expires') or j.get('deadline') or en.get('deadline')
        if isinstance(deadline, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', deadline) and deadline < D:
            reason, code = f'Closed: closing date {deadline} has passed', 'closed'
    if not reason:
        continue
    if bl.seen_blocks(seen, [u], j.get('company'), j.get('title'), j.get('posted'))[0]:
        continue
    posted = j.get('posted') or ''
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', posted):
        posted = ''
    hand_dropped.append(dr_row(u, j.get('title') or '', j.get('company') or 'Company not named in posting',
                               str(j.get('location') or ''), reason, code, posted, j.get('source') or 'Live search', ''))
    _decided.add(u)

# Kenya-based employers and Kenya locations belong in the Kenya section.
for j in hand_jobs:
    if bl.kenya_reason(j) and not (bl.is_remote_first(j.get('company')) and re.search(r'remote|home[- ]based|anywhere|worldwide', j['location_as_stated'], re.I)):
        j['local'] = True

# Additional findings from the first build of today's run.
hand_jobs.insert(2, card(3, 'stretch', 'https://himalayas.app/companies/yestonite-ltd/jobs/backend-developer', 'Backend Developer', 'Yestonite LTD',
    'Remote, from any country we can work with; open to candidates from all countries', '2026-12-28', 'Not shown',
    'At least three years of backend work in production with Node.js and TypeScript',
    'Builds APIs, PostgreSQL database changes and payment and notification features, and prefers Docker: matches your Python APIs, PostgreSQL and webhooks at Kwara, TypeScript from Chumz, Docker and your M-PESA wallet prototype.',
    'Asks at least three years of production backend work with Node.js and TypeScript (you have about 1-2 years; Node.js is not on your CV); freelance to start, paid per project. Apply before 27 Jan 2027.',
    'Himalayas API', 'Himalayas posting read 2026-12-30'))
for _i, _j in enumerate(hand_jobs, 1):
    _j['rank'] = _i

hand_dropped += [
    dr_row('https://www.brightermonday.co.ke/listings/software-engineer-secure-container-images-j6r5de', 'Software Engineer - Secure Container Images', 'Canonical', 'Kenya',
           'Stale: Canonical employer posting first published 2026-08-14, more than 30 days before this briefing; BrighterMonday lists 2026-12-30', 'stale', '2026-08-14', 'BrighterMonday', 'Canonical Greenhouse posting checked 2026-12-30'),
    dr_row('https://www.brightermonday.co.ke/listings/technical-product-marketing-manager-cybersecurity-x82wnn', 'Technical Product Marketing Manager - Cybersecurity', 'Canonical', 'Kenya',
           'Manager-level product marketing role, not an engineering target; Canonical employer posting first published 2025-04-10', 'other', '2025-04-10', 'BrighterMonday', 'Canonical Greenhouse posting checked 2026-12-30'),
    dr_row('https://www.brightermonday.co.ke/listings/product-manager-ai-aiml-mlops-8m5k2n', 'Product Manager - AI (AI/ML & MLOps)', 'Canonical', 'Kenya',
           'Product Manager role, not an engineering target; Canonical employer posting first published 2025-02-18', 'other', '2025-02-18', 'BrighterMonday', 'Canonical Greenhouse posting checked 2026-12-30'),
    dr_row('https://www.fuzu.com/kenya/jobs/software-engineer-python-container-images-canonical-80df7b7e', 'Software Engineer - Python - Container Images', 'Canonical', 'Remote',
           'Stale: Canonical employer page first posted 2024-08-30, more than 30 days before this briefing; Fuzu lists 2026-12-29, and the role was shown on 1 December', 'stale', '2024-08-30', 'Fuzu', 'Employer page https://canonical.com/careers/6222476 checked 2026-12-30'),
    dr_row('https://www.fuzu.com/kenya/jobs/software-engineer-cloud-sustaining-engineering-canonical-de53e4c2', 'Software Engineer, Cloud - Sustaining Engineering', 'Canonical', 'Remote',
           'Stale: Canonical employer page first posted 2021-07-09, more than 30 days before this briefing; Fuzu lists 2026-12-28, and the role was shown on 4 December', 'stale', '2021-07-09', 'Fuzu', 'Employer page https://canonical.com/careers/3062022 checked 2026-12-30'),
    dr_row('https://www.fuzu.com/kenya/jobs/software-engineer-data-infrastructure-kafka-canonical-f4c3fc18', 'Software Engineer - Data Infrastructure - Kafka', 'Canonical', 'Remote',
           'Stale: Canonical employer page first posted 2023-07-24, more than 30 days before this briefing; Fuzu lists 2026-12-28, and the role was shown on 13 October', 'stale', '2023-07-24', 'Fuzu', 'Employer page https://canonical.com/careers/5218601 checked 2026-12-30'),
    dr_row('https://jobwebkenya.com/jobs/assistant-system-administrator-home-business-sacco-2/', 'Assistant System Administrator at Home Business Sacco', 'Home Business Sacco', 'Nairobi, KE',
           'Duplicate aggregator copy of the Home Business Sacco Assistant System Administrator role already in Roles in Nairobi from MyJobMag personalised', 'other', '2026-12-30', 'KenyaBlog-jobwebkenya.com', 'Posting page opened 2026-12-30'),
    dr_row('https://www.myjobmag.co.ke/job/business-intelligence-and-data-analytics-assistant-united-nations-environment-programme-unep', 'Business Intelligence and Data Analytics Assistant', 'United Nations Environment Programme (UNEP)', 'Nairobi, KE',
           'Asks at least five years of progressively responsible experience in business analysis, data analytics or information systems', 'experience', '2026-12-29', 'MyJobMag', 'Posting page opened 2026-12-30'),
]

feed_health = {
    'MyJobMag personalised': {
        'pulled': mj['total_listings'],
        'pulled_is_approximate': False,
        'kept': sum(1 for f in feed_jobs if f['source'] == 'MyJobMag personalised'),
        'signed_in': bool(mj.get('signed_in')),
        'error': None,
    },
}

extra_src = ['Wellfound (signed-in browser)', 'MyJobMag personalised (signed-in browser)', 'Fuzu']
extra_cov = [
    {
        'source': 'MyJobMag personalised (signed-in browser)',
        'read': mj['pages_read'],
        'total': mj['pages_total'],
        'unit': 'pages',
        'complete': mj['pages_read'] == mj['pages_total'] and bool(mj.get('signed_in')),
        'note': f"{mj['total_listings']} listings across {mj['pages_read']} of {mj['pages_total']} pages (signed in as benweru.cs@gmail.com)",
    },
]

# Previously surfaced dropped rows are removed at the start of publishing, which would let these
# old Canonical roles return as apparent reposts. Route them through the feed expiry check instead.
_old_canonical = {
    'https://www.fuzu.com/kenya/jobs/software-engineer-python-container-images-canonical-80df7b7e': '2026-12-29',
    'https://www.fuzu.com/kenya/jobs/software-engineer-cloud-sustaining-engineering-canonical-de53e4c2': '2026-12-28',
    'https://www.fuzu.com/kenya/jobs/software-engineer-data-infrastructure-kafka-canonical-f4c3fc18': '2026-12-28',
}
for _d in list(hand_dropped):
    if _d['url'] in _old_canonical:
        hand_dropped.remove(_d)
        feed_jobs.append(dict(title=_d['title'], company=_d['company'], location=_d['location_as_stated'],
                              source='Fuzu', url=_d['url'],
                              posted=f"Fuzu {_old_canonical[_d['url']]} (Canonical employer page first posted {_d['posted']})",
                              salary_as_shown='Not shown', employer_deadline='Not shown', fit_note=_d['reason']))

sh.append({'name': 'Wellfound (signed-in browser, remote everywhere, 0-5 years)', 'ok': True, 'pulled': wf['results_read'], 'fresh': wf['within_last_week'], 'kept': sum(1 for j in hand_jobs if j['found_via'] == 'Wellfound (signed-in browser pass)'), 'error': None})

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

run['feed_excluded'] = feed_excluded
json.dump(run, open(f'/workspace/briefing-site/data/runs/{D}.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('Wrote run JSON:', D, 'hand_jobs:', len(hand_jobs), 'hand_dropped:', len(hand_dropped), 'feed_jobs:', len(feed_jobs))

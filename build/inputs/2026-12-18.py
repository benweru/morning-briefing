import json, os, datetime as dt
D = '2026-12-18'
live = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json', encoding='utf-8'))
dr = live['dropped']
sh = [{'name': n, 'ok': s['ok'], 'pulled': s['pulled'], 'fresh': s['fresh'], 'kept': s['kept'], 'error': s.get('error')} for n, s in live['sources'].items()]
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json', encoding='utf-8'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name': 'Wellfound (signed-in browser, remote everywhere, 0-5 years)', 'ok': True, 'pulled': wf['results_read'], 'fresh': wf['within_last_week'], 'kept': 0, 'error': None})
sh.append({'name': 'MyJobMag personalised (signed-in browser)', 'ok': True, 'pulled': mj['total_listings'], 'fresh': None, 'kept': 0, 'error': None})
news = json.load(open(f'/workspace/build/inputs/news-{D}.json', encoding='utf-8'))

def dr_row(url, title, company, loc, reason, code, posted='', via='', ver=''):
    return dict(
        url=url, title=title, company=company, location_as_stated=loc,
        reason=reason, reason_code=code, posted=posted,
        salary_as_shown='', experience_asked='', found_via=via, verified=ver, note=''
    )

def card(rank, tier, url, title, company, loc, posted, salary, exp, fit, gaps, via, ver):
    return dict(
        rank=rank, tier=tier, url=url, title=title, company=company,
        location_as_stated=loc, posted=posted, salary_as_shown=salary,
        experience_asked=exp, found_via=via, verified=ver, fit=fit, gaps=gaps
    )

hand_jobs = [
    card(
        1, 'top',
        'https://wellfound.com/jobs/4662941-full-stack-engineer-python-typescript',
        'Full-Stack Engineer (Python & TypeScript)',
        'BirthdayMessaging.io',
        'Remote only • Everywhere (Worldwide)',
        '2026-12-11',
        'Not shown',
        'Junior to mid (no minimum years stated)',
        'Wants Python (FastAPI, Django or Flask), TypeScript, React or Next.js, PostgreSQL or MySQL, authentication, third-party APIs and testing: directly matches your FastAPI/Python, React/TypeScript, PostgreSQL and webhook/API work at Kwara and your Strathmore capstone.',
        'Wellfound tags the listing as an Internship and states no salary range; confirm whether it is paid full-time or an internship before investing time.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-18',
    ),
    card(
        2, 'stretch',
        'https://himalayas.app/companies/scopic/jobs/remote-machine-learning-engineer',
        'Remote Machine Learning Engineer',
        'Scopic',
        'Remote • Worldwide (open to all countries)',
        '2026-12-17',
        'Hourly contractor rate (negotiable, no PTO)',
        '4+ years production software + 3+ years ML/deep learning',
        'Wants Python, TypeScript, LLM agents, RAG, MCP and cloud deployment: matches your Python/TypeScript stack, Kwara LLM integrations and Agentic AI Workflow Engine capstone; open until 2027-02-15.',
        'Asks 4+ years of production software engineering and 3+ years of ML/deep learning, above your ~1 year of commercial experience; contractor role with no PTO.',
        'Himalayas (live search)',
        'Himalayas posting opened in box browser 2026-12-18',
    ),
    card(
        3, 'stretch',
        'https://wellfound.com/jobs/5374010-mobile-engineer-react-native',
        'Mobile Engineer (React Native)',
        'Loxala',
        'Remote only • Everywhere (Worldwide)',
        '2026-12-17',
        '$70k – $110k • No equity',
        '3+ years of React Native',
        'Wants TypeScript, React Native, real-time chat, push notifications and App Store/Google Play releases: builds on your React/TypeScript frontend work at Chumz and Flutter mobile experience.',
        'Requires 3+ years of dedicated React Native experience and mobile store shipping, whereas your mobile work is Flutter and your React work is web.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-18',
    ),
]

hand_dropped = [
    dr_row(
        'https://wellfound.com/jobs/5314661-ai-automation-engineer-development-partner-ai-agents-integrations-remote-only-contract',
        'AI Automation Engineer / Development Partner — AI Agents & Integrations (Remote Only, Contract)',
        'VeloceCloud Systems', 'Remote only • Everywhere',
        'Posting is closed ("The job listing is no longer available" on Wellfound)',
        'closed', '2026-12-17', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened 2026-12-18',
    ),
    dr_row(
        'https://wellfound.com/jobs/5314886-ai-full-stack-engineer',
        'AI Full Stack Engineer',
        'Aupply', 'Remote (India) / Everywhere',
        'Equity-only (2–10%, no cash salary until revenue grows) and description specifies Remote (India)',
        'other', '2026-12-15', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened 2026-12-18',
    ),
    dr_row(
        'https://wellfound.com/jobs/4664560-full-stack-developer',
        'Full stack developer',
        'éditor', 'Remote only • Everywhere',
        'Unpaid internship asking 2+ years experience (equity only "may be discussed")',
        'other', '2026-12-17', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened 2026-12-18',
    ),
    dr_row(
        'https://wellfound.com/jobs/5319121-founding-engineer-full-stack',
        'Founding Engineer (Full-Stack)',
        'FOURØ', 'Remote only • Everywhere (4h US Eastern overlap)',
        'Requires 5+ years experience and is equity-first (5–10%) after a 1–2 month trial',
        'experience', '2026-12-16', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened 2026-12-18',
    ),
    dr_row(
        'https://wellfound.com/jobs/1175081-backend-developer-to-combat-climate-change',
        'Backend Developer to Combat Climate Change!',
        'ACT Cooperative Corporation AS', 'Remote only • Everywhere (CET preferred)',
        'Equity-only part-time (1–3%, 10h/wk) requiring 2–3 years of Kotlin, Java and Neo4j',
        'stack', '2026-12-11', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened 2026-12-18',
    ),
    dr_row(
        'https://himalayas.app/companies/mercor/jobs/analytical-evaluator-ai-feedback-2924227414',
        'Analytical Evaluator - AI Feedback',
        'Mercor', 'Africa (excl. Kenya on Himalayas)',
        'Kenya is excluded from Himalayas eligible country list (lists Nigeria, Ghana, Rwanda, Tanzania, South Africa but not Kenya)',
        'location', '2026-12-12', 'BorderlessJobs / Himalayas', 'Himalayas posting opened 2026-12-18',
    ),
    dr_row(
        'https://himalayas.app/companies/alignerr/jobs/german-workspace-evaluator-gmail-and-google-workspace-ai-review',
        'German Workspace Evaluator: Gmail and Google Workspace AI Review',
        'Alignerr', 'Worldwide',
        'Requires fluent German language skills',
        'requirement', '2026-12-17', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-18',
    ),
    dr_row(
        'https://himalayas.app/companies/alignerr/jobs/french-workspace-evaluator-gmail-and-google-workspace-ai-review',
        'French Workspace Evaluator: Gmail and Google Workspace AI Review',
        'Alignerr', 'Worldwide',
        'Requires fluent French language skills (Ben does not speak French)',
        'requirement', '2026-12-17', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-18',
    ),
    dr_row(
        'https://himalayas.app/companies/volga-partners/jobs/russian-language-tax-accounting-auditing-specialist-sme-ai-evaluator',
        'Russian Language | Tax, Accounting & Auditing Specialist (SME) - AI Evaluator',
        'Volga Partners', 'Russian Federation',
        'Requires Russian language and tax/accounting SME background; located in Russia',
        'location', '2026-12-17', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-18',
    ),
    dr_row(
        'https://job-boards.greenhouse.io/vercel/jobs/6288853004',
        'Software Engineer, Full-Stack',
        'Vercel', 'Hybrid - San Francisco, New York City',
        'Hybrid in San Francisco / New York City only (not remote open to Kenya)',
        'location', '2026-12-16', 'Greenhouse boards (live search)', 'Greenhouse listing checked 2026-12-18',
    ),
    dr_row(
        'https://wellfound.com/jobs/4881497-frontend-developer-internship-la-restaurant-os-remote',
        'Frontend Developer Internship LA (Restaurant OS) - Remote',
        'ZOVU', 'Remote only • Los Angeles, Los Angeles County',
        'US/Los Angeles-scoped internship',
        'location', '2026-12-17', 'Wellfound (signed-in browser pass)', 'Wellfound listing checked 2026-12-18',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/associate-professor-computer-science-africa-nazarene-university-anu-1',
        'Associate Professor - Computer Science',
        'Africa Nazarene University (ANU)', 'Nairobi, KE',
        'Senior academic professorship requiring a PhD and extensive university teaching/research experience',
        'experience', '2026-12-16', 'MyJobMag (live search)', 'MyJobMag listing checked 2026-12-18',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/professor-computer-science-africa-nazarene-university-anu-1',
        'Professor - Computer Science',
        'Africa Nazarene University (ANU)', 'Nairobi, KE',
        'Full Professor academic role requiring a PhD and senior university research/teaching track record',
        'experience', '2026-12-16', 'MyJobMag (live search)', 'MyJobMag listing checked 2026-12-18',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/content-developers-kenya-institute-of-supplies-examination-board-kiseb',
        'Content Developers',
        'Kenya Institute of Supplies Examination Board (KISEB)', 'Nairobi, KE',
        'Exam curriculum content writing role in procurement/supplies rather than software engineering',
        'other', '2026-12-16', 'MyJobMag (live search)', 'MyJobMag listing checked 2026-12-18',
    ),
]

feed_jobs = [
    {
        'url': 'https://www.fuzu.com/kenya/jobs/bi-analyst-intern-peach-cars-c9fd875f-0259-4433-9ae1-d405087ea755',
        'title': 'BI Analyst Intern',
        'company': 'Peach Cars',
        'location': 'Nairobi, Kenya (Hybrid)',
        'posted': '2026-12-16',
        'employer_deadline': '2026-12-23',
        'source': 'Fuzu',
        'fit': 'Graduate-eligible entry-level BI role (explicitly welcomes data training completed after graduation) using SQL, Excel/Sheets and BI dashboards (Power BI/Metabase), matching your Strathmore CS/Data Science background and PostgreSQL/SQL work.',
        'gaps': 'Focuses on BI dashboards and reporting rather than full-stack software engineering or AI automation; hybrid in Nairobi.',
    },
]

feed_health = {
    'MyJobMag personalised': {
        'pulled': mj['total_listings'],
        'pulled_is_approximate': False,
        'kept': 4,
        'signed_in': bool(mj.get('signed_in')),
        'error': None,
    },
}

extra_src = ['Wellfound (signed-in browser)', 'MyJobMag personalised (signed-in browser)']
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

news = json.load(open(f'/workspace/build/inputs/news-{D}.json', encoding='utf-8'))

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
            f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, "
            f"{dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']:,} senior or excluded titles, "
            f"{dr['not_target_role']:,} not target roles and {dr['location']:,} failed Kenya eligibility. "
            f"The signed-in browser pass read the MyJobMag personalised feed to its last page ({mj['pages_read']} of {mj['pages_total']}) "
            f"and all {wf['cards_loaded']} Wellfound job cards, {wf['within_last_week']} of them from the last week. "
            f"Himalayas reached page 62 (1,812 postings back to 2026-10-02) before hitting an IncompleteRead on page 63."
        ),
    },
    'jobs': hand_jobs,
    'dropped': hand_dropped,
    'news': news,
    'feed_health': feed_health,
    'feed_jobs': feed_jobs,
}

json.dump(run, open(f'/workspace/briefing-site/data/runs/{D}.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('Wrote refined run JSON:', D, 'hand_jobs:', len(hand_jobs), 'hand_dropped:', len(hand_dropped))

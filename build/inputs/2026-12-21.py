import json, os, datetime as dt
D = '2026-12-21'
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
        'https://wellfound.com/jobs/5377074-agentic-ai-associate',
        'Agentic AI Associate',
        'SHJE',
        'Remote only • Everywhere (Worldwide; Singapore business hours)',
        '2026-12-20',
        'S$1,800 – S$2,500/mo (3-month renewable contract; potential conversion to S$4,000/mo full-time)',
        'Fresh graduate / self-taught welcome (no minimum)',
        'Wants TypeScript or Python, AI model APIs, agentic coding tools, Linux, Docker, Cloudflare, databases and client demos: directly matches your Python/TypeScript stack, Kwara LLM/webhook integrations, Docker and Agentic AI Workflow Engine capstone.',
        'Starts as a 3-month contract requiring Singapore business hours (UTC+8, 5 hours ahead of EAT), plus client-support responsibilities.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-21',
    ),
    card(
        2, 'top',
        'https://himalayas.app/companies/vhive/jobs/operations-ai-specialist',
        'Operations AI Specialist',
        'vHive',
        'Remote • EMEA / Europe time zones (CET/EET ±2h; Kenya explicitly listed)',
        '2026-12-20',
        'Not shown',
        'Mid-level (professional experience required)',
        'Wants AI agents and automations, API and MCP integrations, JSON/CSV pipelines, databases, scripting and a portfolio of real agents/tools: matches your Kwara n8n/LLM automation pipeline, API/webhook work and Agentic AI capstone; EAT fits the CET/EET ±2h window; open until 2027-02-18.',
        'Targets mid-level professional experience and notes geospatial/data-operations as a plus, whereas your commercial experience is ~1 year in fintech.',
        'Himalayas (live search)',
        'Himalayas posting opened in box browser 2026-12-21',
    ),
    card(
        3, 'top',
        'https://himalayas.app/companies/wansom-ai/jobs/ai-engineer-llm-applications',
        'AI Engineer (LLM Applications)',
        'Wansom AI',
        'Remote • Worldwide (open to all countries)',
        '2026-12-18',
        'Not shown',
        'Mid-level (full-time)',
        'Wants retrieval, drafting and summarization systems, data pipelines and LLM output evaluation: aligns closely with your Agentic AI Workflow Engine capstone (validated LLM extraction) and Kwara LLM/feedback-summarisation work; open until 2027-02-14.',
        'Mid-level role focused on legal/regulatory research coverage where you do not yet have domain experience, and salary is not disclosed.',
        'Himalayas (live search)',
        'Himalayas posting opened in box browser 2026-12-21',
    ),
    card(
        4, 'top',
        'https://wellfound.com/jobs/5376923-ai-engineer-data-scientist-generative-ai-agentic-ai',
        'AI Engineer / Data Scientist – Generative AI & Agentic AI',
        'Afterwalk',
        'Remote only • Worldwide (India time zone preferred)',
        '2026-12-20',
        '₹6L – ₹9.6L/yr (₹50,000–80,000/mo) • No equity',
        'No minimum required (projects or coursework welcome)',
        'Wants Python, ML/NLP basics, generative and agentic workflows, and multimodal pipelines turning unstructured notes/photos/voice into structured reports: directly matches your Python stack and Agentic AI Workflow Engine capstone.',
        'Compensation is INR-benchmarked (₹6L–₹9.6L/yr, modest in USD/KES terms) and India time zone (UTC+5:30) is preferred.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-21',
    ),
    card(
        5, 'stretch',
        'https://wellfound.com/jobs/5329135-founding-software-engineer',
        'Founding Software Engineer',
        'Factum',
        'Remote only • Everywhere (Worldwide; 3–4h overlap with 10am–2pm US Central)',
        '2026-12-17',
        '$1,200 – $1,600/mo (~20 hrs/wk contract; $250 paid 1-week trial) • No equity',
        '2+ years',
        'Wants Next.js, React, TypeScript, Supabase/PostgreSQL, Vercel and Stripe with links to shipped work: matches your React/TypeScript frontend work at Chumz, PostgreSQL/API work at Kwara and shipped portfolio projects.',
        'Asks 2+ years of experience (above your ~1 year commercial tenure), starts part-time (~20 hrs/wk) with no equity, and requires evening EAT overlap with US Central hours.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-21',
    ),
    card(
        6, 'stretch',
        'https://himalayas.app/companies/banco-plata-s-a-institucion-de-banca-multiple/jobs/product-security-engineer-junior',
        'Product Security Engineer - Junior+',
        'Banco Plata, S.A., Institución de Banca Múltiple',
        'Remote • Worldwide (open to all countries)',
        '2026-12-19',
        'Not shown',
        'Entry-level (1 year minimum)',
        'Fintech role asking for 1+ year experience with web/API/mobile security reviews, OWASP Top 10, auth/access control, LLM/AI-agent security and Python automation: fits your fintech background at Kwara, Python/API experience and CCNA networking foundation; open until 2027-02-17.',
        'Dedicated product security / threat-modelling focus rather than pure feature engineering, and no salary range is listed.',
        'Himalayas (live search)',
        'Himalayas posting opened in box browser 2026-12-21',
    ),
    card(
        7, 'stretch',
        'https://jobs.ashbyhq.com/ElevenLabs/ce3d5a59-fb8c-482b-bc3f-60e44576c5e0',
        'Full-Stack Engineer (Backend Leaning) - Platform Engineering',
        'ElevenLabs',
        'Remote • Global (UK, EU & US main focus; open to exceptional candidates elsewhere)',
        '2026-12-18',
        'Not shown',
        'Not stated (high-bar product engineering)',
        'Backend-leaning full-stack role building workspace security, admin tooling, analytics and integrations for ElevenAgents: matches your full-stack Python/TypeScript/API experience and interest in AI agent platforms.',
        'Highly competitive $22B AI lab whose primary hiring hubs are UK, EU and US, so landing as an early-career engineer from Kenya is a stretch.',
        'Ashby boards (live search)',
        'Ashby posting verified via JSON-LD 2026-12-21',
    ),
    card(
        8, 'stretch',
        'https://jobs.ashbyhq.com/ElevenLabs/e4e0450f-d139-4f8e-b210-2f326a680d90',
        'Full-Stack Engineer (Backend Leaning) - Payments Engineering',
        'ElevenLabs',
        'Remote • Global (UK, EU & US main focus; open to exceptional candidates elsewhere)',
        '2026-12-18',
        'Not shown',
        'Not stated (high-bar product engineering)',
        'Backend-leaning full-stack payments role covering APIs, billing/payments reliability and system design: builds on your fintech/loan-pipeline API and webhook experience at Kwara.',
        'Lists Kubernetes experience and primarily hires in UK/EU/US hubs, making it a stretch at ~1 year of commercial experience.',
        'Ashby boards (live search)',
        'Ashby posting verified via JSON-LD 2026-12-21',
    ),
    card(
        9, 'stretch',
        'https://jobspresso.co/job/mysql-database-support-engineer-percona/',
        'MySQL Database Support Engineer',
        'Percona',
        'Remote • Worldwide (open anywhere in the world)',
        '2026-12-20',
        'Not shown',
        'Mid-level (explicitly not entry-level)',
        'Globally remote database engineering support role using Linux, SQL/MySQL troubleshooting and customer-facing technical problem solving: builds on your SQL/PostgreSQL backend work and Linux familiarity.',
        'Posting explicitly states it is not an entry-level role and expects deep MySQL high-availability/replication expertise plus SLA-bound operations (Kubernetes desirable).',
        'Jobspresso worldwide (live search)',
        'Jobspresso posting verified 2026-12-21',
    ),
    card(
        10, 'stretch',
        'https://wellfound.com/jobs/5376806-backend-developer',
        'Backend Developer',
        'Scalora Academy',
        'Onsite or remote • Greater Noida • Remote (Everywhere)',
        '2026-12-20',
        'Not shown • No equity',
        'Internship',
        'Wants Python (FastAPI/Django) or Node.js, REST APIs, PostgreSQL/MySQL, MongoDB, JWT/RBAC, testing and OpenAPI: matches your FastAPI/Python, PostgreSQL and REST API stack directly.',
        'Listed as an internship with no salary disclosed; confirm compensation and full-time conversion path before spending time on it.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-21',
    ),
]

hand_dropped = [
    dr_row(
        'https://jobs.micro1.ai/post/bb55ec4e-3cb8-4bbc-87fb-63cb8740d17a',
        'Deployment Strategist, Enterprise AI',
        'micro1', 'Remote (mentions national pay range)',
        'Senior customer-facing consulting/deployment-strategy role (McKinsey/BCG/Bain plus), not a software engineering role',
        'other', '2026-12-18', 'micro1 (live search)', 'micro1 posting opened in box browser 2026-12-21',
    ),
    dr_row(
        'https://wellfound.com/jobs/5370173-software-engineer-clone',
        'Software Engineer',
        'Huntlark', 'Remote only • United States',
        'Description restricts location to anywhere in the United States only',
        'location', '2026-12-18', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-21',
    ),
    dr_row(
        'https://wellfound.com/jobs/4697976-founding-ai-ml-engineer',
        'Founding AI/ML Engineer',
        'Taskclan', 'Remote only • Everywhere',
        'Unpaid equity-only role (1.5-2.5% equity, no cash) asking 3+ years PyTorch/GPU fine-tuning',
        'experience', '2026-12-14', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-21',
    ),
    dr_row(
        'https://jobicy.com/jobs/162979-platform-engineer-compute',
        'Platform Engineer - Compute',
        'Supabase', 'Remote • Global',
        'Asks 5+ years cloud infrastructure and distributed systems at scale',
        'experience', '2026-12-18', 'Jobicy (live search)', 'Jobicy posting verified 2026-12-21',
    ),
    dr_row(
        'https://remote4africa.com/jobs/data-analyst-121',
        'Data Analyst',
        'EULER', 'Remote (US working hours)',
        'Asks 5+ years B2B SaaS data analytics experience plus US working hours',
        'experience', '2026-12-18', 'Remote4Africa (live search)', 'Remote4Africa posting verified 2026-12-21',
    ),
    dr_row(
        'https://jobs.ashbyhq.com/Mastra/240b10d9-566a-4d43-9589-80e93c9dc2a9',
        'Security Engineer',
        'Mastra', 'Remote • European time zones',
        'Founding Security Engineer owning GCP/Kubernetes/Terraform cloud infra security',
        'experience', '2026-12-17', 'OpenToAfrica / Ashby (live search)', 'Ashby posting verified 2026-12-21',
    ),
    dr_row(
        'https://himalayas.app/companies/novacard/jobs/middle-qa-engineer-2',
        'Middle+ QA Engineer (2)',
        'Novacard', 'Russian Federation',
        'Location restricted to Russian Federation',
        'location', '2026-12-20', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-21',
    ),
    dr_row(
        'https://himalayas.app/companies/the-cool-company/jobs/ai-ml-engineer',
        'AI/ML Engineer',
        'The COOL Company', 'Ethiopia',
        'Location restricted to Ethiopia',
        'location', '2026-12-20', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-21',
    ),
    dr_row(
        'https://himalayas.app/companies/reinsurance-group-of-america/jobs/quality-assurance-specialist-global-underwriting-philosophy-18-months-fixed-t',
        'Quality Assurance Specialist, Global Underwriting Philosophy (18 months, fixed term)',
        'Reinsurance Group of America', 'Remote • EMEA',
        'Insurance underwriting QA role, not software/tech',
        'other', '2026-12-18', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-21',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/graduate-internship-kpmg-1',
        'Graduate Internship',
        'KPMG', 'Nairobi, Kenya',
        'Posting expired on 2026-12-18 on MyJobMag',
        'closed', '2026-12-18', 'MyJobMag personalised (signed-in browser)', 'MyJobMag posting checked 2026-12-21',
    ),
    dr_row(
        'https://wellfound.com/jobs/5034722-ai-ml-intern-llms-agentic-ai-voice-ai',
        'AI/ML Intern – LLMs, Agentic AI & Voice AI',
        'Lupira', 'Remote only • Everywhere (Noida, India)',
        'Unpaid 4-month internship (Stipend: Unpaid, no equity)',
        'other', '2026-12-20', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-21',
    ),
    dr_row(
        'https://wellfound.com/jobs/5377029-backend-developer-internship-remote',
        'Backend Developer Internship (Remote)',
        'Glynac AI', 'Remote only • Everywhere (US/Asia preferred timezones)',
        '3-month internship with no salary or equity shown (lists only completion certificate and recommendation letter)',
        'other', '2026-12-20', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-21',
    ),
    dr_row(
        'https://arc.dev/remote-jobs/j/q7u912krzw',
        'AI Developer',
        'Arc', 'Worldwide',
        'Arc job URL redirects to generic Remote Jobs landing page (listing closed or removed)',
        'closed', '2026-12-18', 'Arc.dev (live search)', 'Arc URL checked 2026-12-21',
    ),
    dr_row(
        'https://www.linkedin.com/jobs/view/associate-product-manager-at-peach-cars-ke-4502042267',
        'Associate Product Manager',
        'Peach Cars KE', 'Nairobi, Kenya',
        'Asks 6-8 years overall professional experience (3-4 years PM)',
        'experience', '2026-12-17', 'LinkedIn (Kenya scan)', 'LinkedIn posting verified 2026-12-21',
    ),
]

feed_jobs = [
    {
        'title': 'Business Analyst Intern',
        'company': 'Britam',
        'location': 'Nairobi, Kenya',
        'source': 'MyJobMag personalised',
        'url': 'https://www.myjobmag.co.ke/job/business-analyst-intern-britam-1',
        'posted': '2026-12-10',
        'employer_deadline': '2027-01-09',
        'fit': 'Open to recent graduates in Britam Digital team for requirements gathering, solution design, testing and product delivery: matches your CS degree and fintech delivery experience at Kwara.',
        'gaps': 'Internship focused on business analysis and requirements workshops rather than hands-on software engineering.',
        'hand_checked': True,
    },
    {
        'title': 'Snowflake/DBT Engineer',
        'company': 'Plan International',
        'location': 'Nairobi, Kenya',
        'source': 'MyJobMag personalised',
        'url': 'https://www.myjobmag.co.ke/job/snowflake-dbt-engineer-plan-international',
        'posted': '2026-12-16',
        'employer_deadline': 'Not shown',
        'fit': 'Cloud data engineering role building ELT pipelines with SQL, dbt, Snowflake and CI/CD: builds on your Python/SQL data work and software engineering practices.',
        'gaps': 'Asks hands-on Snowflake, dbt and SAP S/4HANA integration experience, which are not yet in your production stack.',
        'hand_checked': True,
    },
]

feed_health = {
    'MyJobMag personalised': {
        'pulled': mj['total_listings'],
        'pulled_is_approximate': False,
        'kept': len(feed_jobs),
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
            f"Himalayas reached browse page 94 (1,992 postings back to 2026-12-01) before hitting an IncompleteRead on page 95 after resuming from checkpoint."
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

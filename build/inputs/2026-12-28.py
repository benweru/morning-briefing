import json, os, datetime as dt

D = '2026-12-28'
live = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json', encoding='utf-8'))
dr = live['dropped']
sh = [{'name': n, 'ok': s['ok'], 'pulled': s['pulled'], 'fresh': s['fresh'], 'kept': s['kept'], 'error': s.get('error')} for n, s in live['sources'].items()]
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json', encoding='utf-8'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name': 'Wellfound (signed-in browser, remote everywhere, 0-5 years)', 'ok': True, 'pulled': wf['results_read'], 'fresh': wf['within_last_week'], 'kept': 2, 'error': None})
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
        hand_checked='Hand-checked 28 Dec',
    )
    if local:
        d['local'] = True
    if employer_deadline is not None:
        d['employer_deadline'] = employer_deadline
    return d


WF = 'Wellfound (signed-in browser pass)'
WFV = 'Wellfound posting opened in box browser 2026-12-28'
hand_jobs = [
    card(1, 'top', 'https://wellfound.com/jobs/5389544-full-stack-ai-engineer', 'Full-Stack AI Engineer', 'OSA',
         'Onsite or remote, Lausanne; hires remotely Everywhere (preferred timezone: Central European Time)', '2026-12-24',
         'Not shown', '2+ years ("At least 2-4 years of hands-on production experience")',
         'Wants production Python and TypeScript plus daily use of AI coding tools (Cursor, Claude Code, Codex): matches your Python APIs and loan pipeline at Kwara, TypeScript/React from Chumz and your LLM work on the Agentic AI Workflow Engine.',
         'Asks 2-4 years in production (you have about 1 year) and ML frameworks such as PyTorch, scikit-learn or Hugging Face beyond your fine-tuning project; CET working hours are preferred, and the posting also asks for a CV by email to hello@withosa.com.',
         WF, WFV),
    card(2, 'stretch', 'https://wellfound.com/jobs/5404673-aspire10x-research-scientist-ai-machine-learning-pharma-healthcare', 'ASPIRE10X Research Scientist – AI & Machine Learning (Pharma & Healthcare)', 'ASPIRE10X',
         'Remote only; hires remotely Everywhere', '2026-12-26', 'Not shown', '1+ years',
         'Wants Python, LLMs/NLP, RAG and agentic AI workflows with 1+ years: your Agentic AI Workflow Engine (fine-tuned Hermes 2 Pro vs FLAN-T5) and Kwara LLM integrations cover the LLM and agent side.',
         "Asks for a Master's or PhD, PyTorch/TensorFlow/scikit-learn depth and life-sciences or pharma knowledge; you have a BSc and no healthcare domain work, and salary is not shown.",
         WF, WFV),
    card(3, 'stretch', 'https://himalayas.app/companies/everything/jobs/devops-engineer', 'DevOps Engineer', 'Everything',
         'Hong Kong, hybrid or remote, full-time, worldwide candidates welcome (Himalayas: open to candidates from all countries)', '2026-12-26',
         '$100K per year', 'Mid-level',
         'Wants hands-on automation and monitoring with an ownership mindset, open worldwide at $100K: your Kwara automation (n8n loan pipeline, webhooks) and Docker are relevant starting points.',
         'Centres on cloud platforms, containers, CI/CD and infrastructure as code; you have Docker only, with no AWS/GCP/Azure, Kubernetes or Terraform on your CV. Applies by CV through the listing; closes 22 Jan 2027.',
         'Himalayas API', 'Himalayas posting opened 2026-12-28'),
    card(4, 'stretch', 'https://himalayas.app/companies/searadar/jobs/data-analyst', 'Data analyst', 'SEARADAR',
         'Remote; open to candidates from all countries, worldwide hiring timezones', '2026-12-26', 'Not shown', 'Mid-level',
         'Wants SQL, Python, Pandas and NumPy to research customer data and build dashboards and calculators: matches your Python and PostgreSQL work at Kwara and your Data Science certificate.',
         'A data-analyst role rather than engineering; lists BigQuery, Redash and Plotly that are not on your CV, and is pitched at mid-level against your about 1 year. Closes 24 Feb 2027.',
         'Himalayas API', 'Himalayas posting opened 2026-12-28'),
    card(5, 'stretch', 'https://jobicy.com/jobs/171838-alliances-field-engineer-2', 'Alliances Field Engineer', 'Canonical',
         'Anywhere (Canonical: distributed team in 70+ countries)', '2026-12-26', 'Not shown', 'Open level',
         'Wants Python and bash, a CS degree and interest in customer-facing demos of Ubuntu, LXD, Juju and Snaps: you have Python, a BSc in Informatics and Computer Science and a CCNA.',
         'Asks extensive Linux, Kubernetes and Ceph experience and cloud solution design, plus travel up to 30%; you have Docker only and no cloud platform or Linux administration on your CV. Apply before 25 Jan 2027.',
         'Jobicy API', 'Jobicy posting opened 2026-12-28'),
    card(6, 'stretch', 'https://jobspresso.co/job/postgresql-database-support-engineer-percona/', 'PostgreSQL Database Support Engineer', 'Percona',
         'Remote; "you can be located anywhere in the world"', '2026-12-26', 'Not shown', 'Not stated (says it is not an entry-level role)',
         'Wants hands-on PostgreSQL, query and index tuning and methodical troubleshooting with customers in English: builds on your PostgreSQL at Kwara and the wallet double-entry ledger.',
         'Expects deep DBA skills (pgBackRest/WAL-G backups, replication and high availability, Linux administration) and says it is not entry-level; your PostgreSQL use is as an application developer.',
         'Jobspresso worldwide', 'Jobspresso posting opened 2026-12-28'),
]

hand_dropped = [
    dr_row('https://wellfound.com/jobs/5431612-software-developer-ai-evaluation', 'Software Developer (AI Evaluation)', 'Scrini Ai', 'Remote only; Everywhere', 'Posting says it is a micro1 referral listing; micro1 listings are excluded', 'other', '2026-12-27', WF, WFV),
    dr_row('https://wellfound.com/jobs/5431586-sde-intern-full-stack', 'SDE Intern (Full-Stack)', 'Velosta', 'Remote, from anywhere in India (IST hours)', 'India only', 'location', '2026-12-26', WF, WFV),
    dr_row('https://wellfound.com/jobs/5412418-machine-learning-engineer', 'Machine Learning Engineer', 'ShopNavi', 'Remote, India', 'India only; asks 3+ years', 'location', '2026-12-26', WF, WFV),
    dr_row('https://wellfound.com/jobs/5389495-founding-full-stack-engineer-react-capacitor-aws', 'Founding Full-Stack Engineer (React, Capacitor, AWS)', 'Storehouse Vault', 'Remote only (Eastern Time preferred)', 'Equity-only cofounder role (15-25% equity, no salary) and the posting text is cut off', 'other', '2026-12-24', WF, WFV),
    dr_row('https://wellfound.com/jobs/5389040-backend-engineer', 'Backend engineer', 'Protocol Nine', 'Onsite or remote, Pune; Everywhere', 'Asks 5-6 years with Go/Kafka and OAuth/SAML/SCIM', 'experience', '2026-12-24', WF, WFV),
    dr_row('https://wellfound.com/jobs/5431607-senior-software-engineer-ai-training', 'Senior Software Engineer (AI Training)', 'Company not named in posting', 'Remote only; Everywhere', 'Senior title', 'experience', '2026-12-27', WF, ''),
    dr_row('https://wellfound.com/jobs/5431599-senior-ml-engineer-ai-training', 'Senior ML Engineer (AI Training)', 'Company not named in posting', 'Remote only; Everywhere', 'Senior title', 'experience', '2026-12-27', WF, ''),
    dr_row('https://wellfound.com/jobs/5388897-senior-software-engineer', 'Senior Software Engineer', 'Reemoat', 'Remote only; Everywhere', 'Senior title', 'experience', '2026-12-24', WF, ''),
    dr_row('https://wellfound.com/jobs/5379581-senior-full-stack-engineer-verve-for-advertisers-vfa-contract', 'Senior Full Stack Engineer - Verve for Advertisers (VFA) (contract)', 'Captify', 'Remote only; Everywhere', 'Senior title', 'experience', '2026-12-22', WF, ''),
    dr_row('https://himalayas.app/companies/clera/jobs/founding-harness-engineer-1864797819', 'Founding Harness Engineer', 'Clera', 'Fully remote from Latin America or Eastern Europe', 'Latin America or Eastern Europe only; asks 4-10+ years', 'location', '2026-12-26', 'Himalayas API', 'Himalayas posting opened 2026-12-28'),
    dr_row('https://himalayas.app/companies/seamless-assist/jobs/automation-ai-developer-1714352207', 'Automation & AI Developer', 'Seamless Assist', 'Venezuela only', 'Venezuela only', 'location', '2026-12-25', 'Himalayas API', 'Himalayas posting opened 2026-12-28'),
    dr_row('https://remoteOK.com/remote-jobs/remote-full-stack-software-engineer-skycell-ag-1139530', 'Full Stack Software Engineer', 'SkyCell AG', 'Poland, Spain and Romania only', 'Open only to candidates in Poland, Spain and Romania', 'location', '2026-12-26', 'RemoteOK', ''),
    dr_row('https://jobspresso.co/job/ai-researcher-tether/', 'AI Researcher', 'Tether', 'Remote', 'Neuroimaging research role; asks 3+ years and prefers a PhD', 'experience', '2026-12-25', 'Jobspresso worldwide', 'Jobspresso posting opened 2026-12-28'),
    dr_row('https://himalayas.app/companies/g2i-inc/jobs/software-engineer-machine-learning-and-accelerators-ai-task-creation', 'Software Engineer, Machine Learning and Accelerators (AI Task Creation)', 'G2i Inc.', 'Worldwide contractor', 'Asks real depth in ML infrastructure and GPU/accelerator programming', 'stack', '2026-12-25', 'Himalayas API', 'Himalayas posting opened 2026-12-28'),
    dr_row('https://himalayas.app/companies/g2i-inc/jobs/software-engineer-data-databases-and-storage-ai-task-creation', 'Software Engineer, Data, Databases and Storage (AI Task Creation)', 'G2i Inc.', 'Worldwide contractor', 'Asks real depth in databases and storage systems', 'stack', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/g2i-inc/jobs/software-engineer-medical-devices-ai-task-creation', 'Software Engineer, Medical Devices (AI Task Creation)', 'G2i Inc.', 'Worldwide contractor', 'Asks real depth in medical devices', 'stack', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/g2i-inc/jobs/software-engineer-bioinformatics-ai-task-creation', 'Software Engineer, Bioinformatics (AI Task Creation)', 'G2i Inc.', 'Worldwide contractor', 'Asks real depth in bioinformatics', 'stack', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/g2i-inc/jobs/software-engineer-physics-ai-task-creation', 'Software Engineer, Physics (AI Task Creation)', 'G2i Inc.', 'Worldwide contractor', 'Asks real depth in physics', 'stack', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/g2i-inc/jobs/software-engineer-navigation-and-positioning-ai-task-creation', 'Software Engineer, Navigation and Positioning (AI Task Creation)', 'G2i Inc.', 'Worldwide contractor', 'Asks real depth in navigation and positioning', 'stack', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/g2i-inc/jobs/software-engineer-quantum-computing-ai-task-creation', 'Software Engineer, Quantum Computing (AI Task Creation)', 'G2i Inc.', 'Worldwide contractor', 'Asks real depth in quantum computing', 'stack', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/deccan-ai/jobs/ai-safety-evaluator-italian', 'AI Safety Evaluator – Italian', 'Deccan AI', 'Worldwide', 'Needs Italian; your languages are English and Swahili', 'requirement', '2026-12-26', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/deccan-ai/jobs/ai-safety-evaluator-french', 'AI Safety Evaluator – French', 'Deccan AI', 'Worldwide', 'Needs French; your languages are English and Swahili', 'requirement', '2026-12-26', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/rapiddev/jobs/sales-engineer', 'Sales Engineer', 'RapidDev', 'Worldwide', 'Sales role, not a target role', 'other', '2026-12-27', 'Himalayas API', ''),
    dr_row('https://jobs.ashbyhq.com/centreforeffectivealtruism/db0c5c3e-6f8d-4e50-93f7-94b7365535db', 'Associate Program Officer, Transformative AI Fund', 'Centre for Effective Altruism', 'Remote, open to candidates in Africa', 'Grant programme role, not engineering', 'other', '2026-12-23', 'Ashby API', ''),
    dr_row('https://himalayas.app/companies/applaudo/jobs/qa-functional-engineer', 'QA Functional Engineer', 'Applaudo', 'El Salvador', 'El Salvador only', 'location', '2026-12-27', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/conduent/jobs/infrastructure-systems-engineer-ii', 'Infrastructure Systems Engineer II', 'Conduent', 'Guatemala', 'Guatemala only', 'location', '2026-12-26', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/pact-belize/jobs/development-of-data-quality-assurance-framework-and-protocols-for-pact-individu', 'Development of Data Quality Assurance Framework and Protocols for PACT', 'PACT Belize', 'Belize', 'Belize only; consultancy', 'location', '2026-12-26', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/brazino777/jobs/part-time-qa-tester-8983581793', 'Part Time QA Tester', 'Brazino777', 'Dominican Republic', 'Dominican Republic only', 'location', '2026-12-26', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/seamless-assist/jobs/ai-fluent-operations-coordinator-executive-assistant', 'AI-Fluent Operations Coordinator / Executive Assistant', 'Seamless Assist', 'Guatemala', 'Guatemala only; not engineering', 'location', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/seamless-assist/jobs/ai-fluent-operations-coordinator-8297684551', 'AI-Fluent Operations Coordinator', 'Seamless Assist', 'Albania', 'Albania only; not engineering', 'location', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/power-digital-marketing/jobs/reporting-analyst-consumer-services-6001411716', 'Reporting Analyst, Consumer Services', 'Power Digital Marketing', 'Ecuador', 'Ecuador only', 'location', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/consultec-ti/jobs/process-analyst', 'Process Analyst', 'Consultec-TI', 'Ecuador', 'Ecuador only', 'location', '2026-12-25', 'Himalayas API', ''),
    dr_row('https://himalayas.app/companies/stylitics/jobs/client-support-specialist-ai-image-studio', 'Client Support Specialist, AI Image Studio', 'Stylitics', 'North Macedonia', 'North Macedonia only', 'location', '2026-12-25', 'Himalayas API', ''),
]

feed_jobs = []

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
            f"The live search pulled {live['pulled']:,} postings across all 20 sources with 100% coverage; "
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

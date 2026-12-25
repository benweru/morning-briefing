import json, os, datetime as dt

D = '2026-12-25'
live = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json', encoding='utf-8'))
dr = live['dropped']
sh = [{'name': n, 'ok': s['ok'], 'pulled': s['pulled'], 'fresh': s['fresh'], 'kept': s['kept'], 'error': s.get('error')} for n, s in live['sources'].items()]
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json', encoding='utf-8'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name': 'Wellfound (signed-in browser, remote everywhere, 0-5 years)', 'ok': True, 'pulled': wf['results_read'], 'fresh': wf['within_last_week'], 'kept': 5, 'error': None})
sh.append({'name': 'MyJobMag personalised (signed-in browser)', 'ok': True, 'pulled': mj['total_listings'], 'fresh': None, 'kept': 1, 'error': None})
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
        hand_checked='Hand-checked 25 Dec',
    )
    if local:
        d['local'] = True
    if employer_deadline is not None:
        d['employer_deadline'] = employer_deadline
    return d

hand_jobs = [
    # --- REMOTE ROLES OPEN TO KENYA (TOP FIT) ---
    card(
        1, 'top',
        'https://wellfound.com/jobs/5388908-senior-software-engineer-clone',
        'Middle Software Engineer',
        'Reemoat',
        'Remote only • Everywhere (2–7pm Dubai / 1–6pm EAT overlap)',
        '2026-12-24',
        'Not stated (contract)',
        '2+ years',
        'Wants production TypeScript, React, Node.js, Linux/git, testing and advanced use of AI coding agents with a 1–6pm EAT overlap: directly matches your TypeScript/React/Node stack at Kwara and Chumz plus daily AI coding-agent workflows.',
        'Asks 2+ years production TypeScript (above your ~1 year commercial tenure), salary is not stated, it is a contract role, and applications go by email to jobs@reemoat.com rather than Wellfound.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-25',
    ),
    card(
        2, 'top',
        'https://wellfound.com/jobs/5388916-middle-software-engineer-clone',
        'Software Engineer Intern',
        'Reemoat',
        'Remote only • Everywhere (2–7pm Dubai / 1–6pm EAT overlap)',
        '2026-12-24',
        'Not stated (internship)',
        'No minimum stated',
        'Wants TypeScript, React, Node.js, Git and testing with no experience floor and a 1–6pm EAT timezone overlap: squarely matches your full-stack TypeScript/React/Node experience from Kwara and Chumz.',
        'Compensation is not stated on the listing (confirm whether paid before committing), it is an internship-level title, and applications go by email to jobs@reemoat.com.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-25',
    ),
    # --- REMOTE ROLES OPEN TO KENYA (STRETCH) ---
    card(
        3, 'stretch',
        'https://wellfound.com/jobs/5377287-machine-learning-engineer-ai-matching',
        'Machine Learning Engineer (AI Matching)',
        'Loxala',
        'Remote only • Everywhere (Worldwide)',
        '2026-12-24',
        '$120k – $140k • No equity',
        '3+ years',
        'Wants Python, FastAPI, PostgreSQL, LLMs, embeddings and NLP: aligns closely with your FastAPI/Python/PostgreSQL backend work at Kwara and LLM/agentic workflow capstone.',
        'Asks 3+ years of production ML experience including ranking, recommendation and search systems, above your ~1 year commercial tenure and limited production ML-ranking depth.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-25',
    ),
    card(
        4, 'stretch',
        'https://wellfound.com/jobs/5385940-co-founder-software-engineer',
        'Co-Founder & Software Engineer',
        'Texorigo',
        'Remote only • Everywhere (Worldwide)',
        '2026-12-23',
        '$60k – $100k • 0.0% – 1.0% equity',
        '3+ years',
        'Wants Python/TypeScript, APIs, databases, LLM/ML model integration, cloud/containers/CI/CD and React/Next.js: closely matches your full-stack, LLM-integration and automation work across Kwara and your capstone.',
        'Asks 3+ years experience and co-founder-level ownership, which is a step above your ~1 year of commercial software engineering experience.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-25',
    ),
    card(
        5, 'stretch',
        'https://wellfound.com/jobs/5389624-frontend-engineer',
        'Frontend Engineer',
        'SKT AI LABS',
        'Remote only • Everywhere (9am–6pm UTC+5 / 7am–4pm EAT)',
        '2026-12-24',
        '$13k – $34k • No equity (listed as internship)',
        'Open to freshers',
        'Wants React, TypeScript, HTML/CSS and UI performance work and explicitly welcomes freshers: directly matches your React/TypeScript frontend experience at Kwara and Chumz.',
        'Listed as an internship despite the Frontend Engineer title, requires 9am–6pm UTC+5 hours (7am–4pm EAT), and nudges candidates to apply via an external site (sktailabs.in/careers).',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-25',
    ),
    # --- KENYA JOB CARDS (LOCAL: TRUE) ---
    card(
        6, 'stretch',
        'https://www.myjobmag.co.ke/job/odoo-erp-developer-amara-capital-limited',
        'Odoo ERP Developer',
        'Amara Capital Limited',
        'Nairobi County, Kenya (Hybrid)',
        '2026-12-24',
        'Not stated (contract)',
        'Not stated',
        'Hybrid Nairobi Python/ERP developer contract configuring modules, building custom features and integrating third-party APIs: aligns with your Python backend and API integration work at Kwara.',
        'Specifically asks for strong proficiency in Odoo ERP module customization and workflow configuration, which is not currently on your CV.',
        'MyJobMag (public + personalised)',
        'MyJobMag posting opened 2026-12-25',
        local=True,
        employer_deadline='2027-01-23',
    ),
    card(
        7, 'stretch',
        'https://www.myjobmag.co.ke/job/data-analyst-phoenix-capital',
        'Data Analyst',
        'Phoenix Capital',
        'Nairobi, Kenya',
        '2026-12-23',
        'Not stated',
        '3+ years',
        'Wants SQL, Python (pandas), report automation and lending/financial-services metrics for a Nairobi lender: builds directly on your CS degree, Python/SQL skills and SACCO fintech experience at Kwara.',
        'Asks at least 3 years of data analysis/BI experience and production Power BI (DAX/Power Query) dashboards, above your ~1 year commercial tenure.',
        'MyJobMag (public listings)',
        'MyJobMag posting opened 2026-12-25',
        local=True,
        employer_deadline='2027-01-22',
    ),
    card(
        8, 'stretch',
        'https://www.myjobmag.co.ke/job/junior-technical-support-and-customer-care-personnel-oracom-group',
        'Junior Technical Support & Customer Care Personnel',
        'Oracom Group',
        'Nairobi, Kenya',
        '2026-12-23',
        'Not stated',
        'Junior / BSc CS',
        'Wants a BSc in Computer Science, Linux command-line proficiency, networking, ticketing systems and basic scripting/programming: directly matches your CS degree and Linux/scripting background.',
        'Customer-facing technical support and troubleshooting role rather than software or AI engineering.',
        'MyJobMag (public listings)',
        'MyJobMag posting opened 2026-12-25',
        local=True,
        employer_deadline='2027-01-22',
    ),
    card(
        9, 'stretch',
        'https://www.myjobmag.co.ke/job/operations-assistant-it-support-and-operations-world-university-service-of-canada',
        'Operations Assistant (IT Support & Operations)',
        'World University Service of Canada (WUSC)',
        'Nairobi, Kenya (Hybrid)',
        '2026-12-24',
        'Not stated',
        '2–4 years',
        'Hybrid Nairobi IT support and operations role with global IT team mentorship and enterprise systems management: matches your CS degree and hands-on IT/systems skills.',
        'Splits time heavily with office administration, facilities, procurement and logistics rather than software engineering, and asks 2–4 years experience.',
        'MyJobMag (public listings)',
        'MyJobMag posting opened 2026-12-25',
        local=True,
        employer_deadline='2027-01-03',
    ),
]

hand_dropped = [
    dr_row(
        'https://wellfound.com/jobs/5389210-forward-deployed-ai-engineer-intern-ai-agents-full-stack-automation',
        'Forward Deployed AI Engineer Intern | AI Agents, Full Stack & Automation',
        'Tecavy', 'Remote only • Everywhere',
        'Unpaid internship ("unpaid, with a bonus at their discretion")',
        'other', '2026-12-24', 'Wellfound (signed-in browser)', 'Wellfound posting opened 2026-12-25',
    ),
    dr_row(
        'https://wellfound.com/jobs/5389676-cybersecurity-research-development-intern',
        'Cybersecurity Research & Development Intern',
        'BroskiesHub', 'Chennai / Remote (Everywhere)',
        'Unpaid 3-month internship requiring delivery of research reports and an MVP whose IP the company keeps',
        'other', '2026-12-24', 'Wellfound (signed-in browser)', 'Wellfound posting opened 2026-12-25',
    ),
    dr_row(
        'https://wellfound.com/jobs/3610613-full-stack-developer',
        'Full Stack Developer',
        'CHAAMO', 'Remote only • Everywhere',
        'Equity-only / unpaid (5–10% equity, salary only after stable cash flow) and asks 3+ years',
        'other', '2026-12-18', 'Wellfound (signed-in browser)', 'Wellfound posting opened 2026-12-25',
    ),
    dr_row(
        'https://wellfound.com/jobs/5377344-founding-engineer',
        'Founding Engineer',
        'dvrlpplus', 'Miami / Greater Boston (Hybrid)',
        'Location restricted to hybrid Greater Boston or Miami with no visa sponsorship, and asks 5+ years',
        'location', '2026-12-22', 'Wellfound (signed-in browser)', 'Wellfound posting opened 2026-12-25',
    ),
    dr_row(
        'https://wellfound.com/jobs/5377303-software-engineer-scoring-pipeline-and-platform',
        'Software Engineer – Scoring Pipeline and Platform',
        'TackleTEK', 'Camberley, UK (Hybrid)',
        'Location restricted to UK only (requires UK driving licence, weekly Camberley office attendance and UK travel; no visa sponsorship)',
        'location', '2026-12-22', 'Wellfound (signed-in browser)', 'Wellfound posting opened 2026-12-25',
    ),
    dr_row(
        'https://wellfound.com/jobs/5372254-software-developer-net-or-typescript',
        'Software Developer, .NET or TypeScript',
        'NIBA Consulting', 'Europe or US',
        'Location restricted to Europe or the US and requires ability to travel to the US',
        'location', '2026-12-18', 'Wellfound (signed-in browser)', 'Wellfound posting opened 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/revercorp-nigeria-ltd/jobs/software-engineer-mobile',
        'Software Engineer (Mobile)',
        'Revercorp Nigeria Ltd', 'Worldwide',
        'Asks 5–8 years professional mobile development with strong native Android/Kotlin experience',
        'experience', '2026-12-24', 'Himalayas (live search)', 'Himalayas posting opened 2026-12-25',
    ),
    dr_row(
        'https://job-boards.greenhouse.io/gitlab/jobs/8998998002',
        'Engineering & Product Enablement Partner',
        'GitLab', 'Remote',
        'Senior technical L&D / enablement partner role building multi-year roadmaps with executives, not a software/AI engineering role',
        'other', '2026-12-23', 'Greenhouse (live search)', 'Greenhouse posting opened 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-systems-compilers-and-runtimes-ai-task-creation',
        'Software Engineer, Systems, Compilers and Runtimes (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on OS kernel, compiler or language runtime engineering (plus 7 sibling G2i niche-domain AI Task Creation listings)',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas posting opened 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-robotics-and-manufacturing-ai-task-creation',
        'Software Engineer, Robotics and Manufacturing (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on robotics and manufacturing systems engineering',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas G2i series checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-aerospace-ai-task-creation',
        'Software Engineer, Aerospace (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on aerospace engineering experience',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas posting opened 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-electronic-design-automation-ai-task-creation',
        'Software Engineer, Electronic Design Automation (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on EDA/hardware design tooling experience',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas G2i series checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-weather-and-climate-ai-task-creation',
        'Software Engineer, Weather and Climate (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on atmospheric/climate modeling experience',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas G2i series checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-graphics-media-and-signal-processing-ai-task-creation',
        'Software Engineer, Graphics, Media and Signal Processing (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on graphics/DSP engineering experience',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas G2i series checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-chemistry-and-materials-science-ai-task-creation',
        'Software Engineer, Chemistry and Materials Science (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on chemistry and materials science experience',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas G2i series checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/g2i-inc/jobs/software-engineer-embedded-systems-ai-task-creation',
        'Software Engineer, Embedded Systems (AI Task Creation)',
        'G2i Inc.', 'Worldwide',
        'Specialist frontier-AI benchmark authoring requiring deep hands-on embedded firmware/hardware engineering experience',
        'other', '2026-12-25', 'Himalayas (live search)', 'Himalayas G2i series checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/deccan-ai/jobs/ai-safety-evaluator-spanish',
        'AI Safety Evaluator – Spanish (Remote)',
        'Deccan AI', 'Worldwide',
        'Requires Spanish fluency',
        'other', '2026-12-24', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/yestonite-ltd/jobs/ai-content-creator',
        'AI Content Creator',
        'Yestonite LTD', 'Worldwide',
        'Content creation role, not software or AI engineering',
        'other', '2026-12-24', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/deccan-ai/jobs/ai-safety-evaluator-portuguese',
        'AI Safety Evaluator – Portuguese',
        'Deccan AI', 'Worldwide',
        'Requires Portuguese fluency (and sibling Spanish evaluator requires Spanish)',
        'other', '2026-12-24', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/eco-mail/jobs/technical-operations-engineer-mid-level-aws',
        'Technical Operations Engineer, Mid-Level (AWS)',
        'Eco-Mail', 'Albania, Kosovo, North Macedonia',
        'Location restricted to Albania, Kosovo, North Macedonia',
        'location', '2026-12-24', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/peerboard/jobs/full-stack-developer',
        'Full stack developer',
        'Peerboard', 'Russian Federation',
        'Location restricted to Russian Federation',
        'location', '2026-12-24', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/xsolla/jobs/platform-engineer',
        'Platform Engineer',
        'Xsolla', 'Azerbaijan',
        'Location restricted to Azerbaijan',
        'location', '2026-12-24', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/bighand/jobs/customer-support-analyst',
        'Customer Support Analyst',
        'BigHand', 'Lebanon',
        'Location restricted to Lebanon',
        'location', '2026-12-24', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/peerislands/jobs/data-engineer',
        'Data Engineer',
        'PeerIslands', 'Cayman Islands',
        'Location restricted to Cayman Islands',
        'location', '2026-12-23', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/bolder-apps/jobs/full-stack-web-developer',
        'Full-Stack Web Developer',
        'Bolder Apps', 'Uzbekistan',
        'Location restricted to Uzbekistan',
        'location', '2026-12-23', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/improvado/jobs/revops-engineer-8671527011',
        'RevOps Engineer',
        'Improvado', 'Ecuador',
        'Location restricted to Ecuador',
        'location', '2026-12-23', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://himalayas.app/companies/stefanini/jobs/backend-developer-7426358188',
        'Backend Developer',
        'Stefanini', 'Panama',
        'Location restricted to Panama',
        'location', '2026-12-23', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-25',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/technical-support-intern-oracom-group',
        'Technical Support Intern',
        'Oracom Group', 'Nairobi, Kenya',
        'Unpaid internship ("Transport facilitation will be offered" only; MyJobMag mirror of Oracom Web Solutions internship dropped 23 Dec)',
        'other', '2026-12-23', 'MyJobMag (public + personalised)', 'MyJobMag posting opened 2026-12-25',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/internship-programme-department-of-finance-economic-planning-ict-and-revenue-county-government-of-nyandarua',
        'Internship Programme - Department of Finance, Economic Planning, ICT & Revenue',
        'County Government of Nyandarua', "Ol'Kalou, Nyandarua County, Kenya",
        "Located outside Nairobi in Ol'Kalou, Nyandarua County and requires hand delivery or registered mail in a sealed envelope",
        'location', '2026-12-23', 'MyJobMag (public listings)', 'MyJobMag posting opened 2026-12-25',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/welding-and-automation-engineer-msvl-group',
        'Welding & Automation Engineer',
        'MSVL Group', 'Nairobi, Kenya',
        'Industrial welding and mechanical automation engineering, not software/AI engineering',
        'other', '2026-12-23', 'MyJobMag (public listings)', 'MyJobMag listing checked 2026-12-25',
    ),
    dr_row(
        'https://www.brightermonday.co.ke/listings/web-developer-it-specialist-0kwn7d',
        'Web Developer & IT Specialist',
        'Suqafuran Ltd', 'Nairobi, Kenya',
        'Asks Senior level with 7 years experience',
        'experience', '2026-12-18', 'BrighterMonday (render.py)', 'BrighterMonday posting opened 2026-12-25',
    ),
    dr_row(
        'https://www.linkedin.com/jobs/view/data-analyst-%E2%80%93-nairobi-at-yellow-pages-kenya-4506169973',
        'Data Analyst – Nairobi',
        'Phoenix Capital (via Yellow Pages Kenya)', 'Nairobi, Kenya',
        'Duplicate LinkedIn repost of the Phoenix Capital Data Analyst card already listed from MyJobMag',
        'other', '2026-12-24', 'LinkedIn (Kenya scan)', 'LinkedIn posting opened 2026-12-25',
    ),
    dr_row(
        'https://www.linkedin.com/jobs/view/operations-assistant-it-support-operations-at-world-university-service-of-canada-wusc-eumc-4504690925',
        'Operations Assistant (IT Support & Operations)',
        'World University Service of Canada (WUSC)', 'Nairobi, Kenya',
        'Duplicate LinkedIn mirror of the WUSC Operations Assistant card already listed from MyJobMag',
        'other', '2026-12-23', 'LinkedIn (Kenya scan)', 'LinkedIn posting checked 2026-12-25',
    ),
]

feed_jobs = [
    {
        'title': 'Digital Platforms Engineer',
        'company': 'PACIS Insurance',
        'location': 'Nairobi, Kenya',
        'source': 'MyJobMag personalised',
        'url': 'https://www.myjobmag.co.ke/job/digital-platforms-engineer-pacis-insurance',
        'posted': '2026-12-24',
        'employer_deadline': 'Not shown',
        'fit': 'Wants a BSc in Computer Science/SE/IT, API integrations, cloud platforms, Python/Power Automate/AWS Lambda automation and CI/CD/DevOps practices: aligns well with your Python, API integration and workflow-automation work at Kwara.',
        'gaps': 'Expects proven experience leading or mentoring a software development team alongside the Head of ICT, which is a step above your ~1 year commercial tenure.',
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

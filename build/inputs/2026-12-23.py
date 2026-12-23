import json, os, datetime as dt
D = '2026-12-23'
live = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json', encoding='utf-8'))
dr = live['dropped']
sh = [{'name': n, 'ok': s['ok'], 'pulled': s['pulled'], 'fresh': s['fresh'], 'kept': s['kept'], 'error': s.get('error')} for n, s in live['sources'].items()]
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json', encoding='utf-8'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name': 'Wellfound (signed-in browser, remote everywhere, 0-5 years)', 'ok': True, 'pulled': wf['results_read'], 'fresh': wf['within_last_week'], 'kept': 6, 'error': None})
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
        hand_checked='Hand-checked 23 Dec',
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
        'https://wellfound.com/jobs/5377133-remote-developer-mobile-ai-agent-workflows',
        'Remote Developer - Mobile AI Agent Workflows',
        'Lusor',
        'Remote only • Everywhere (Worldwide)',
        '2026-12-22',
        '$100k – $130k • 0.5% – 1.0% equity',
        '1+ years',
        'Wants TypeScript/Python, MCP and agentic automation workflows at 1+ years experience: directly matches your Python/TypeScript stack, MCP/agentic workflow capstone and Kwara automation engineering.',
        'Includes mobile device automation (ADB, WebDriverAgent) where you have less production exposure than web/API automation, and asks applicants to engage with their socials to skip the cover letter.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-23',
    ),
    card(
        2, 'top',
        'https://wellfound.com/jobs/5382242-forward-deployed-engineer-contract-clone',
        'Forward Deployed AI Engineer (LLMs / Agents) - Remote',
        'LearnTube.ai (backed by Google)',
        'Onsite or remote • Mumbai • Remote (Everywhere)',
        '2026-12-22',
        '₹20L – ₹50L • No equity (contract)',
        '2+ years',
        'Wants Python, FastAPI, LangGraph/LangChain, RAG, MCP tools, Docker and cloud deployments: lines up closely with your FastAPI/Python backend work at Kwara, Docker experience and Agentic AI Workflow Engine capstone.',
        'Asks 2+ years experience (above your ~1 year commercial tenure), is structured as a remote contract with INR-denominated compensation, and routes applicants through an external fast-track challenge.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-23',
    ),
    card(
        3, 'top',
        'https://wellfound.com/jobs/5382235-ai-software-engineer-clone',
        'Forward Deployed Engineer - Remote',
        'LearnTube.ai (backed by Google)',
        'Onsite or remote • Mumbai • Remote (Everywhere)',
        '2026-12-22',
        '₹20L – ₹50L • No equity (contract)',
        '2+ years',
        'Wants Python/Node.js backend services, REST APIs, PostgreSQL, Docker, cloud plus LLM APIs and RAG: directly matches your Kwara full-stack/API/PostgreSQL work and LLM integrations.',
        'Asks 2+ years experience, is a remote contract with INR pay range, and uses the same external fast-track challenge link as the sibling AI role.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-23',
    ),
    card(
        4, 'top',
        'https://wellfound.com/jobs/5377146-software-developer',
        'Software Developer',
        'SKT AI LABS',
        'Remote only • Everywhere (9am–6pm IST overlap)',
        '2026-12-22',
        '₹97k – ₹10L • No equity (period not stated)',
        '1+ years',
        'Wants 1+ years with React/TypeScript, Node.js and Python: matches your full-stack TypeScript/React and Python API experience across Kwara and Chumz.',
        'Requires 9am–6pm IST overlap (6:30am–3:30pm EAT), lists Rust as a bonus you do not have, and does not clarify whether the ₹97k–₹10L figure is monthly or annual.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-23',
    ),
    card(
        5, 'top',
        'https://wellfound.com/jobs/5382645-backend-engineer-intern',
        'Backend Engineer (INTERN)',
        'SKT AI LABS',
        'Remote only • Everywhere (IST working hours)',
        '2026-12-22',
        '₹25,000 – ₹67,000 • No equity (1-month internship, extendable to 6 months)',
        '1+ years',
        'Wants 1+ years with Python/TypeScript backend services, SSE/WebSockets and queues: fits your Python API, webhook and backend pipeline experience at Kwara.',
        'Starts as a 1-month internship (extendable to 6 months) on IST hours with modest INR stipend and unspecified pay period.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-23',
    ),
    card(
        6, 'top',
        'https://job-boards.greenhouse.io/wikimedia/jobs/8506527',
        'Data Scientist II, Community Growth',
        'Wikimedia Foundation',
        'Remote • Global (Kenya explicitly listed on Himalayas mirror)',
        '2026-12-21',
        'Not shown (6-month contract, potential extension or conversion)',
        'Bachelor\'s degree or equivalent data analysis experience',
        'Wants working proficiency in SQL and Python for structured data cleaning, merging, validation and recurring analytics workflows: matches your CS degree, Python/SQL pipeline work and data-ops background at Chumz.',
        '6-month contract focused on movement-affiliate analytics and spreadsheet/reporting workflows rather than software or AI application engineering, and salary is not disclosed.',
        'Greenhouse / Himalayas (live search)',
        'Greenhouse posting opened 2026-12-23',
    ),
    # --- REMOTE ROLES OPEN TO KENYA (STRETCH) ---
    card(
        7, 'stretch',
        'https://wellfound.com/jobs/5377470-frontend-engineer',
        'Frontend Engineer',
        'Dinari',
        'Onsite or remote • San Mateo • Remote (Everywhere)',
        '2026-12-22',
        '$120k – $180k (visa sponsorship available)',
        '2+ years + CS degree',
        'Wants a CS degree and React/TypeScript frontend engineering for a fintech/tokenized-securities product: aligns with your Strathmore CS degree, React/TypeScript frontend work and fintech domain background.',
        'Asks 2+ years frontend experience plus blockchain familiarity you have not shipped professionally, and likely expects US Pacific overlap hours.',
        'Wellfound (signed-in browser pass)',
        'Wellfound posting opened in box browser 2026-12-23',
    ),
    card(
        8, 'stretch',
        'https://jobicy.com/jobs/151014-associate-linux-support-engineer',
        'Associate Linux Support Engineer',
        'Canonical',
        'Remote • Anywhere',
        '2026-12-22',
        'Not shown',
        'Midweight (Linux troubleshooting + foundational programming/cloud)',
        'Wants Linux troubleshooting, strong English communication and foundational capability in at least two of programming, networking, server administration or cloud: matches your CS degree, programming and Docker/Linux workflow; open until 2027-01-22.',
        'Customer-facing technical support role with a weekend rotation and twice-yearly travel rather than pure software/AI engineering.',
        'Jobicy (live search)',
        'Jobicy posting opened 2026-12-23',
    ),
    card(
        9, 'stretch',
        'https://himalayas.app/companies/sofueled/jobs/front-end-developer-remote',
        'Front End Developer | Remote',
        'Sofueled',
        'Remote • Worldwide',
        '2026-12-22',
        'Not shown',
        '3+ years React.js',
        'Wants hands-on React.js, state management, API integrations and cloud deployments: builds on your React/TypeScript frontend and API integration experience.',
        'Asks 3+ years React.js (above your ~1 year commercial tenure) plus AWS, Svelte and Storyblok experience you do not yet have.',
        'Himalayas (live search)',
        'Himalayas posting opened 2026-12-23',
    ),
    card(
        10, 'stretch',
        'https://himalayas.app/companies/oakode/jobs/robotics-and-software-engineering-intern-remote-position-fortune-100-brand',
        'Robotics and Software Engineering Intern (remote position) - Fortune 100 brand',
        'Oakode',
        'Remote • Worldwide (open to graduates from all countries)',
        '2026-12-22',
        'Not shown',
        'Students and graduates welcome',
        'Explicitly welcomes CS graduates worldwide for Python software development, debugging, data analysis and technical documentation; open until 2027-02-20.',
        'Centers on robotics hardware/ROS/Arduino/Raspberry Pi and C++ rather than web/LLM systems, and does not state compensation.',
        'Himalayas (live search)',
        'Himalayas posting opened 2026-12-23',
    ),
    # --- KENYA ROLES (LOCAL CARDS) ---
    card(
        11, 'top',
        'https://www.myjobmag.co.ke/job/solutions-engineer-ai-and-saas',
        'Solutions Engineer – AI & SaaS',
        'DigiSasa',
        'Nairobi, Kenya (Hybrid)',
        '2026-12-21',
        'KSh 50,000 – KSh 100,000/month',
        '3 years',
        'Technical pre-sales and solutions engineering for an AI document-processing, workflow-automation and enterprise-integration SaaS platform: directly matches your LLM extraction capstone, Kwara n8n/API automation work and solutions-engineering target.',
        'Asks 3 years experience (above your ~1 year commercial tenure), focuses heavily on pre-sales demos and enterprise tenders, and lists no explicit closing date.',
        'MyJobMag (public listings)',
        'MyJobMag posting opened 2026-12-23',
        local=True,
        employer_deadline='Not shown',
    ),
    card(
        12, 'top',
        'https://www.myjobmag.co.ke/job/software-developer-kemri-wellcome-trust-research-programme-kwtrp-1',
        'Software Developer',
        'KEMRI Wellcome Trust Research Programme (KWTRP)',
        'Kilifi, Kenya',
        '2026-12-22',
        'Not shown',
        '2 – 3 years',
        'Full-time software developer designing, coding, testing, troubleshooting and documenting production information systems for a major research institution: matches your CS degree and full-stack software delivery at Kwara.',
        'Based onsite in Kilifi (relocation from Nairobi required) and asks 2–3 years experience; salary not disclosed.',
        'MyJobMag (public listings)',
        'MyJobMag posting opened 2026-12-23',
        local=True,
        employer_deadline='2027-01-15',
    ),
    card(
        13, 'stretch',
        'https://www.myjobmag.co.ke/job/officer-ict-business-applications-thika-water-and-sewerage-company-ltd',
        'Officer, ICT Business Applications',
        'Thika Water And Sewerage Company Ltd',
        'Thika, Kenya',
        '2026-12-22',
        'Not shown',
        '3 years',
        'Full-time ICT business-applications role supporting enterprise software systems with a BSc/BA qualification: reachable from Nairobi/Thika corridor and aligns with your CS degree and production systems background.',
        'Asks 3 years experience in enterprise ICT business applications (public-utility environment) rather than modern Python/AI product engineering.',
        'MyJobMag (public listings)',
        'MyJobMag posting opened 2026-12-23',
        local=True,
        employer_deadline='2027-01-12',
    ),
    card(
        14, 'stretch',
        'https://www.myjobmag.co.ke/job/software-qa-mobile-application-testing-qa-thejitu-com',
        'Software QA (Mobile Application Testing QA)',
        'TheJitu.com',
        'Nyeri, Kenya',
        '2026-12-21',
        'Not shown',
        '3 years (mandatory mobile application testing)',
        'Includes API testing with Postman (REST/SOAP), SQL database validation and Agile E2E testing: overlaps with your API, SQL and software testing skills.',
        'Mandatory 3 years of dedicated mobile application testing plus TestRail experience, and based in Nyeri.',
        'MyJobMag / Fuzu (public listings)',
        'MyJobMag posting opened 2026-12-23',
        local=True,
        employer_deadline='2027-01-28',
    ),
]

hand_dropped = [
    dr_row(
        'https://wellfound.com/jobs/5380776-ai-ml-engineer',
        'Ai & ML Engineer',
        'Agent42 Labs', 'Onsite or remote • Chennai • Remote (Everywhere)',
        'Posting returned 404 ("We couldn\'t find this job") on Wellfound',
        'closed', '2026-12-22', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-23',
    ),
    dr_row(
        'https://wellfound.com/jobs/5377208-ai-developer-generative-ai-ai-agents-automation',
        'AI Developer – Generative AI, AI Agents & Automation',
        'ExtraCompass', 'Remote only • Everywhere',
        'Marked "no longer available" on Wellfound',
        'closed', '2026-12-22', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-23',
    ),
    dr_row(
        'https://wellfound.com/jobs/5377200-ai-engineering-intern-generative-ai-intelligent-automation',
        'AI Engineering Intern – Generative AI & Intelligent Automation',
        'ExtraCompass', 'Remote only • Everywhere',
        'Marked "no longer available" on Wellfound',
        'closed', '2026-12-22', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-23',
    ),
    dr_row(
        'https://wellfound.com/jobs/5384606-voice-ai-conversational-ai-engineer-internship',
        'Voice AI & Conversational AI Engineer Internship',
        'Lupira', 'Remote only • Everywhere (Noida, India)',
        'Unpaid 4-month internship aimed at freshers and current students',
        'other', '2026-12-22', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-23',
    ),
    dr_row(
        'https://wellfound.com/jobs/5269068-design-engineer-ui-ux-front-end-gandiva-ai-colosseum',
        'Design Engineer (UI/UX + Front-end) - Gandiva.ai + Colosseum',
        'Gilgamesh', 'Remote only • Everywhere (Bengaluru)',
        'Equity-only (1–3%, no salary) and asks 5+ years React/TypeScript front-end',
        'experience', '2026-12-16', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-23',
    ),
    dr_row(
        'https://wellfound.com/jobs/3544360-back-end-developer-identity-and-access-management-equity-opportunity-pinion-the-civic-engagement-platform',
        'Back End Developer, Identity and Access Management - Equity Opportunity',
        'PINION', 'Remote only • Everywhere',
        'Equity-only opportunity (1.0%–10.0%, no cash salary)',
        'other', '2026-12-16', 'Wellfound (signed-in browser pass)', 'Wellfound browser pass verified 2026-12-23',
    ),
    dr_row(
        'https://wellfound.com/jobs/3844626-ai-automation-specialist-healthcare-billing-revenue-cycle',
        'AI Automation Specialist – Healthcare Billing & Revenue Cycle',
        'MVM Health Pain Vein and Wellness', 'Remote only • Everywhere (US preferred, 8am–5pm ET)',
        'US preferred on 8am–5pm Eastern Time with healthcare RCM required and company header showing CLOSED',
        'location', '2026-12-22', 'Wellfound (signed-in browser pass)', 'Wellfound posting opened in box browser 2026-12-23',
    ),
    dr_row(
        'https://arc.dev/remote-jobs/j/q8yhdly4bx',
        'Full-Stack Developer',
        'Arc', 'Worldwide',
        'Arc job URL redirects to generic Remote Jobs landing page (listing closed or removed)',
        'closed', '2026-12-22', 'Arc.dev (live search)', 'Arc URL checked 2026-12-23',
    ),
    dr_row(
        'https://www.fuzu.com/kenya/jobs/technical-support-intern-oracom-web-solutions',
        'Technical Support Intern',
        'Oracom Web Solutions', 'Nairobi, Kenya',
        'Unpaid internship ("This is an unpaid internship for someone who wants to learn")',
        'other', '2026-12-22', 'Fuzu (public IT category)', 'Fuzu posting opened 2026-12-23',
    ),
    dr_row(
        'https://www.linkedin.com/jobs/view/sales-engineer-at-socomec-group-4504035651',
        'Sales Engineer',
        'Socomec Group', 'Nairobi, Kenya',
        'Asks Electrical Engineering degree and minimum 5 years sales experience',
        'experience', '2026-12-21', 'LinkedIn (Kenya scan)', 'LinkedIn posting opened 2026-12-23',
    ),
    dr_row(
        'https://www.linkedin.com/jobs/view/commercial-analyst-%E2%80%93-unit-economics-pricing-at-m-kopa-4505429011',
        'Commercial Analyst – Unit Economics & Pricing',
        'M-KOPA', 'Remote — Nairobi, Kenya',
        'Asks 5+ years commercial analytics / strategic finance (FP&A) experience',
        'experience', '2026-12-22', 'LinkedIn (remote, Kenya)', 'LinkedIn posting opened 2026-12-23',
    ),
    dr_row(
        'https://www.myjobmag.co.ke/job/bilingual-voice-data-and-transcription-specialist-5-day-ai-sprint-6-openings-pawa-it-solutions',
        'Bilingual Voice Data & Transcription Specialist (5-Day AI Sprint — 6 Openings)',
        'Pawa IT Solutions', 'Nairobi, Kenya',
        '5-day voice data transcription sprint, not a software or AI engineering role',
        'other', '2026-12-21', 'MyJobMag personalised / LinkedIn', 'MyJobMag posting checked 2026-12-23',
    ),
    dr_row(
        'https://himalayas.app/companies/improvado/jobs/seo-website-optimization-specialist-seo-geo-technical-analytics-2573311904',
        'SEO & Website Optimization Specialist (SEO / GEO · Technical · Analytics)',
        'Improvado', 'Montenegro',
        'Location restricted to Montenegro',
        'location', '2026-12-22', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-23',
    ),
    dr_row(
        'https://himalayas.app/companies/m365connect/jobs/executive-assistant-ai-business-operations-5073576192',
        'Executive Assistant - AI & Business Operations',
        'M365Connect', 'Rwanda',
        'Location restricted to Rwanda (and executive assistant role)',
        'location', '2026-12-22', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-23',
    ),
    dr_row(
        'https://himalayas.app/companies/quayo-mobility/jobs/full-stack-developer-5952829607',
        'Full Stack Developer',
        'QUAYO Mobility', 'Lebanon',
        'Location restricted to Lebanon',
        'location', '2026-12-21', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-23',
    ),
    dr_row(
        'https://himalayas.app/companies/xsolla/jobs/software-engineer',
        'Software Engineer',
        'Xsolla', 'Russian Federation',
        'Location restricted to Russian Federation',
        'location', '2026-12-21', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-23',
    ),
    dr_row(
        'https://himalayas.app/companies/rev-star/jobs/devops-forward-deployed-engineer-7508852730',
        'DevOps Forward Deployed Engineer',
        'Rev Star', 'Venezuela',
        'Location restricted to Venezuela',
        'location', '2026-12-22', 'Himalayas (live search)', 'Himalayas listing checked 2026-12-23',
    ),
    dr_row(
        'https://www.brightermonday.co.ke/listings/technical-support-intern-erq9e4',
        'Technical Support Intern',
        'Oracom Web Solutions', 'Nairobi, Kenya',
        'Unpaid internship (BrighterMonday mirror of the unpaid Fuzu listing)',
        'other', '2026-12-22', 'BrighterMonday (render.py)', 'BrighterMonday mirror checked 2026-12-23',
    ),
    dr_row(
        'https://www.fuzu.com/kenya/jobs/software-qa-mobile-application-testing-qa-the-jitu-com',
        'Software QA (Mobile Application Testing QA)',
        'The Jitu.com', 'Nyeri, Kenya',
        'Duplicate Fuzu mirror of TheJitu.com Software QA card already listed from MyJobMag',
        'other', '2026-12-21', 'Fuzu (public IT category)', 'Fuzu mirror checked 2026-12-23',
    ),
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
            f"and all {wf['cards_loaded']} Wellfound job cards ({wf['within_last_week']} from the last week). "
            f"Himalayas completed all 285 browse pages (6,208 postings) on resume."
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

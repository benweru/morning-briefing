import json, os, datetime as dt
D='2026-12-14'
live=json.load(open('/workspace/job-search-plus/out/remote-live-'+D+'.json'))
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
bp=json.load(open('/workspace/job-search-plus/state/browser-pass-'+D+'.json'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
JG=None
if os.path.exists('/workspace/job-search-plus/state/browser-jobgether-'+D+'.json'):
    JG=json.load(open('/workspace/job-search-plus/state/browser-jobgether-'+D+'.json'))
sh.append({'name':'Wellfound (signed-in browser, remote everywhere, 0-5 years)','ok':True,'pulled':wf['results_read'],'fresh':wf['results_read'],'kept':9,'error':None})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':mj['total_listings'],'fresh':1,'kept':0,'error':None})
news=json.load(open('/workspace/build/inputs/news-'+D+'.json'))
M='https://www.myjobmag.co.ke/job/'
feed_jobs=[dict(title='Technology and Innovation',company='Swahilipot Hub Foundation',location='Nairobi',source='MyJobMag personalised',url=M+'technology-and-innovation-swahilipot-hub-foundation',posted='2026-12-12',salary_as_shown='Not shown',deadline='2026-12-31',employer_deadline='2026-12-31',fit_note='Attachment Program, Cohort 1, 2027: practical workplace experience for students and recent graduates.',already_applied=False)]
feed_health={'MyJobMag personalised':{'pulled':mj['total_listings'],'pulled_is_approximate':False,'kept':len(feed_jobs),'signed_in':mj['signed_in'],'error':None}}
extra_cov=[
 {'source':'MyJobMag personalised (browser)','read':mj['pages_read'],'total':mj['pages_total'],'unit':'pages','complete':mj['pages_read']==mj['pages_total'],'note':f"Signed in; {mj['total_listings']} listings on {mj['pages_total']} pages"},
 {'source':'Wellfound (browser)','read':wf['results_read'],'total':wf['results_read'],'unit':'results','complete':True,'note':'Sorted by most recent ('+str(wf['total_shown'])+' results shown); every result from the last 7 days read ('+str(wf['results_read'])+'), stopping where listings reached 1 month old'},
]
if JG is not None:
    for s in JG['searches']:
        extra_cov.append({'source':'Jobgether (browser): '+s.get('label','search'),'read':s['read'],'total':s['total'],'unit':'results','complete':bool(s['complete']),'note':s.get('note','')})
extra_src=['MyJobMag personalised (signed-in browser)','MyJobMag all IT jobs (signed-in browser)','Wellfound (signed-in browser, remote everywhere)']+(['Jobgether (box browser, after the API returned 403)'] if JG is not None else [])
W='https://wellfound.com/jobs/'
VER='Wellfound posting opened in the signed-in browser on 2026-12-14'
WV='Wellfound (signed-in browser pass)'
def dr_row(url,title,company,loc,reason,code,posted='',via=WV,ver=VER):
    return dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,posted=posted,salary_as_shown='',experience_asked='',found_via=via,verified=ver,note='')
hand_dropped=[
 dr_row(W+'5310295-front-end-developer-clone','Back End Developer','AI Interview Assistant','Hires remotely: Everywhere','Asks 3+ years of Python, Django/DRF and PostgreSQL; the product feeds candidates hidden answers during live interviews.','experience','2026-12-13'),
 dr_row(W+'5310200-full-stack-developer-clone','Front End Developer','AI Interview Assistant','Hires remotely: Everywhere','Asks 3+ years of JavaScript and React; same interview-answer product as above.','experience','2026-12-13'),
 dr_row(W+'5206416-data-analyst-clone','Full Stack Developer','AI Interview Assistant','Hires remotely: Everywhere','Asks 3+ years of JavaScript and Python; same interview-answer product as above.','experience','2026-12-07'),
 dr_row(W+'4064060-ai-engineer-machine-learning-engineer-mlops','AI Engineer / Machine Learning Engineer - MLOps','KATBOTZ','Hires remotely in: Remote','Asks 3-7 years of ML and 2+ years of MLOps with Kubernetes and cloud.','experience','2026-12-13'),
 dr_row(W+'5314497-ios-developer-intern','iOS Developer Intern','ESTROC','Delhi; onsite or remote; Everywhere','iOS internship paid in rupees; no iOS/Swift on your CV.','stack','2026-12-13'),
 dr_row(W+'5308265-intern-ux-ui-designer-for-p2p-blockchain-tutoring-platform-clone','Intern UX/UI Designer for P2P blockchain tutoring platform','APOLO - P2P CRYPTO LEARNING','Remote only; Everywhere','Design internship, not engineering.','other','2026-12-13'),
 dr_row(W+'4903558-software-engineer-intern','Software Engineer Intern','SonicAI','Hires remotely: Everywhere; Maldives time preferred','Internship paid 20,000-25,000 rupees.','other','2026-12-12'),
 dr_row(W+'4145502-senior-machine-learning-engineer','Senior Machine Learning Engineer','KenkoTech Futures','Remote only; United States','United States only; senior.','location','2026-12-12'),
 dr_row(W+'5302824-software-developer-intern','Software Developer Intern','Checko','Hires remotely: Everywhere; description says Hyderabad','Six-month internship paid 10,000-15,000 rupees, Hyderabad-based.','other','2026-12-12'),
 dr_row(W+'5302452-algorithm-engineer-matching-ranking','Algorithm Engineer - Matching & Ranking','Gartally','Hires remotely: Everywhere','Asks 3+ years of ranking/ML work.','experience','2026-12-12'),
 dr_row(W+'5311544-1041-sharepoint-front-end-developer','#1041 - SharePoint & Front-End Developer','Venon Solutions','Hires remotely: Everywhere; full-time CST hours','Asks 5+ years with SharePoint Online and SPFx.','experience','2026-12-11'),
 dr_row(W+'5183882-senior-ml-scientist-edge-multilingual','Senior ML Scientist Edge/Multilingual','mymdoc','Lagos; onsite or remote; Everywhere','Senior research scientist role.','experience','2026-12-07'),
 dr_row(W+'5310344-ic3-forward-deployed-engineer','IC3 - Forward Deployed Engineer','Xpertal Global Services','Remote only; Mexico City, Mexico','Mexico only.','location','2026-12-10'),
 dr_row(W+'5311662-ic4-sr-cybersecurity-engineer-iam','IC4 - Sr Cybersecurity Engineer - IAM','Xpertal Global Services','Remote only; Mexico City, Mexico','Mexico only; senior.','location','2026-12-08'),
 dr_row(W+'5310414-full-stack-engineer','Full Stack Engineer','Triad Technology Group.','Remote only; Washington DC','United States only.','location','2026-12-10'),
 dr_row(W+'5238389-marketing-social-media-associate-entry-level-clone','Mobile Developer, Full-Stack and AI (Flutter)','DontTrace.com','Hires remotely: Everywhere; Central Time preferred','Asks 3+ years of Flutter, which is not on your CV.','stack','2026-12-09'),
 dr_row(W+'5245456-full-stack-product-engineer-react-typescript-node-or-c-net-ai-enabled','Full-Stack Product Engineer (React/TypeScript + Node or C#/.NET, AI-enabled)','Dualnova','Remote only; Latin America','Latin America only.','location','2026-12-09'),
 dr_row(W+'5274307-full-stack-software-engineer-remote-worldwide','Full-stack Software Engineer - Remote Worldwide','matcha.fm','Fully Remote (US, Canada, Europe, UK, LATAM)','Despite the title, the posting limits hiring to the US, Canada, Europe, UK and Latin America.','location','2026-12-08'),
 dr_row(W+'5243356-senior-full-stack-developer','Senior Full-Stack Developer','Sugarfield Group of Companies','Windsor; onsite or remote; Everywhere','Senior role.','experience','2026-12-08'),
 dr_row(W+'5243353-software-development-engineer-sde-intern','Software Development Engineer (SDE) Intern','Utkal Technologies','Hires remotely: Everywhere','Unpaid internship.','other','2026-12-08'),
 dr_row(W+'5243318-junior-software-engineer-ckd-clients-engineering','Junior software engineer, CKD clients engineering','Tekraken','Austin; remote on US time zones only','US time zones only; asks 2+ years with WordPress and Astro.','location','2026-12-08'),
 dr_row(W+'5243313-developer','Developer','QBA','Reston, Virginia (hybrid)','US hybrid role asking 5+ years.','location','2026-12-08'),
 dr_row(W+'5242570-founding-ai-engineer-ai-agents','Founding AI Engineer (AI Agents)','BuildG','Hires remotely: Everywhere (CT/ET)','Asks 5+ years.','experience','2026-12-07'),
 dr_row(W+'5314708-senior-web3-full-stack-desktop-engineer','Senior Web3 Full-Stack & Desktop Engineer','Onchain Atelier','Remote only; New York City','US only; senior Web3 role.','location','2026-12-07'),
 dr_row(W+'5281342-back-end-developer','Back End Developer','Ocho','Remote only; United States','United States only.','location','2026-12-07'),
 dr_row(W+'5242063-software-engineer','Software Engineer','Bankers Healthcare Group','Remote only; Florida, United States','United States only.','location','2026-12-07'),
 dr_row(W+'5210652-machine-learning-engineer-intern-unpaid','Machine Learning Engineer Intern (Unpaid)','Softsasi','Kushtia/Mymensingh; onsite or remote; Everywhere','Unpaid internship.','other','2026-12-07'),
 dr_row(W+'5246653-software-engineer-intern','Software Engineer Intern','WhenWeMeet?','Remote only; Los Angeles','US only.','location','2026-12-07'),
 dr_row(W+'5297667-founding-ai-engineer','Founding AI Engineer','Hillview Consulting Solutions','Remote only; San Francisco','US only.','location','2026-12-07'),
 dr_row(W+'5242985-senior-software-developer','Senior Software Developer','Princeton University','Remote only; New Jersey','US only; senior.','location','2026-12-07'),
 dr_row(W+'5244757-data-engineer','Data Engineer','Bayzat','Remote only; United States','United States only.','location','2026-12-07'),
 dr_row(W+'5287210-software-engineer-ii-tiny-homes-platform-engineering-remote','Software Engineer II - Tiny Homes Platform Engineering (Remote)','Home Depot','Remote only; Atlanta, Georgia','US only.','location','2026-12-07'),
 dr_row(W+'5292244-staff-software-engineer-supply-chain-warehouse-execution-systems-remote','Staff Software Engineer, Supply Chain Warehouse Execution Systems (Remote)','Home Depot','Remote only; Atlanta, Georgia','US only; staff level.','location','2026-12-07'),
 dr_row(W+'5293674-senior-software-engineer-ip-r-reliability-engineering-remote','Senior Software Engineer - IP&R Reliability Engineering (Remote)','Home Depot','Remote only; Atlanta, Georgia','US only; senior.','location','2026-12-07'),
 dr_row(W+'5190005-technical-co-founder-backend','Technical Co-Founder (Backend)','LeadFlow AI','Hires remotely: Everywhere (US Eastern overlap)','Equity-only co-founder role asking 5+ years.','experience','2026-12-07'),
 dr_row(W+'4436943-ai-llm-engineer-intern','AI / LLM Engineer Intern','paygent','Hires remotely: Everywhere','Internship; pay not shown.','other','2026-12-07'),
 dr_row(W+'3182863-part-time-data-science-tutor-remote','Part-Time Data Science Tutor (Remote)','Eduflute Academy','Hires remotely: Everywhere','Part-time teaching role, not engineering.','other','2026-12-07'),
 dr_row('https://himalayas.app/companies/bright-data/jobs/experienced-backend-javascript-developer-worldwide','Experienced Backend JavaScript Developer - Worldwide','Bright Data','Open to candidates from all countries','Senior level: asks 3+ years including 2+ years of back-end JavaScript (Node.js, MongoDB, Kubernetes); first seen 2 Oct.','experience','2026-12-12','Himalayas (live search)','Himalayas posting read 2026-12-14'),
 dr_row('https://himalayas.app/companies/full-circle/jobs/full-stack-developer-ai-first-2108971814','Full Stack Developer (AI-First)','Full Circle','Bosnia and Herzegovina only; CST','Bosnia and Herzegovina only.','location','2026-12-12','Himalayas (live search)','Himalayas posting read 2026-12-14'),
]
M2='MyJobMag all IT jobs (signed-in browser)'; MV='MyJobMag posting opened in the signed-in browser on 2026-12-14'
for slug,t,c,why,code in [
 ('lead-software-developer-gateway-solution-architect-corus-international-2','Lead Software Developer / Gateway Solution Architect','CORUS International','Asks 10 years including 3+ as lead or architect.','experience'),
 ('cybersecurity-and-cloud-infrastructure-specialist-corus-international-2','Cybersecurity and Cloud Infrastructure Specialist','CORUS International','Asks 8 years of cybersecurity and cloud infrastructure.','experience'),
 ('team-leader-digital-platform-and-systems-architecture-lead-corus-international-2','Team Leader / Digital Platform and Systems Architecture Lead','CORUS International','Asks a Master\'s and 10 years leading digital platforms.','experience'),
 ('gis-geospatial-platform-integration-specialist-corus-international-2','GIS / Geospatial Platform Integration Specialist','CORUS International','Asks a Master\'s in GIS and 7 years of GIS integration.','experience'),
 ('data-engineer-api-dashboard-and-interoperability-specialist-corus-international-2','Data Engineer / API, Dashboard and Interoperability Specialist','CORUS International','Asks 8 years of data systems and APIs.','experience'),
 ('business-analyst-user-requirements-and-institutional-readiness-specialist-corus-international-2','Business Analyst / User Requirements and Institutional Readiness Specialist','CORUS International','Asks a Master\'s and 7 years of business analysis.','experience'),
 ('senior-ict-mis-and-cyber-security-officer-cdl-human-resouce','Senior ICT, MIS & Cyber Security Officer','CDL Human Resource','Asks 5+ years of ICT including 2+ in cyber security.','experience'),
 ('service-operations-manager-safaricom-kenya','Service Operations Manager','Safaricom Kenya','Manager role asking 5+ years of operations management.','experience'),
 ('technical-sales-executives-tech-40k-nairobi-sheer-logistics','Technical Sales Executives (Tech)-40k-Nairobi','Sheer Logic','Field-based tech sales role with sales targets, not engineering or solutions consulting.','other'),
 ('project-management-officer-lolc-kenya-microfinance-bank-plc','Project Management Officer','LOLC Kenya Microfinance Bank PLC','ICT project management role asking 3-5 years; not an engineering role.','other')]:
    hand_dropped.append(dr_row(M+slug,t,c,'Nairobi',why,code,'2026-12-11' if 'corus' not in slug else '2026-12-12',M2,MV))

def card(rank,tier,url,title,company,loc,posted,salary,exp,fit,gaps,via=WV,ver=VER):
    return dict(rank=rank,tier=tier,url=url,title=title,company=company,location_as_stated=loc,posted=posted,salary_as_shown=salary,experience_asked=exp,found_via=via,verified=ver,fit=fit,gaps=gaps)
WWR='We Work Remotely (live search)'; GV='Posting opened on We Work Remotely 2026-12-14; open'
GLOC='Remote; GitLab hires in countries around the world, with location-based eligibility for some roles'
hand_jobs=[
 card(1,'top','https://weworkremotely.com/remote-jobs/gitlab-intermediate-backend-engineer-abuse-engineering','Intermediate Backend Engineer, Abuse Engineering','GitLab',GLOC,'2026-12-13','Not shown','Intermediate; no years stated',
  'Wants production Ruby on Rails and welcomes transferable experience from payments, fraud and access control, with PostgreSQL and Python as helpful extras: matches the Ruby on Rails, PostgreSQL and Python you used on the SACCO loan pipeline at Kwara.',
  'Wants hands-on abuse prevention, rate limiting or account security work, which is not on your CV. Kenya isn\'t named; confirm before applying.',WWR,GV),
 card(2,'top','https://weworkremotely.com/remote-jobs/gitlab-intermediate-backend-engineer','Intermediate Backend Engineer','GitLab',GLOC,'2026-12-13','Not shown','Intermediate; professional backend experience',
  'Wants a modern backend language with API, database and testing fundamentals and practical use of AI coding tools, with Ruby on Rails, Docker and PostgreSQL as optional extras: matches your Python and Rails APIs at Kwara, PostgreSQL, Docker and daily Cursor use.',
  'Expects you to take features from clarification to delivery independently and judge reliability and operational risk; you have about 1 year of professional experience. Kenya isn\'t named; confirm before applying.',WWR,GV),
 card(3,'stretch','https://weworkremotely.com/remote-jobs/gitlab-intermediate-backend-engineer-pipeline-authoring','Intermediate Backend Engineer, Pipeline Authoring','GitLab',GLOC+'; salary ranges given for EU countries','2026-12-13','Poland base salary range shown on the posting (EU ranges)','Intermediate; proven Ruby on Rails experience',
  'Wants Ruby and Ruby on Rails with testable code and relational databases, PostgreSQL a plus: matches the Rails and PostgreSQL work at Kwara.',
  'Asks for proven testable Rails code and GraphQL as a plus, which is not on your CV. Salary is quoted for EU countries only; Kenya isn\'t named, confirm before applying.',WWR,GV),
 card(4,'stretch','https://weworkremotely.com/remote-jobs/gitlab-fullstack-engineer-typescript-ai-engineering-duo-client-sdk','Fullstack Engineer (Typescript), AI Engineering: Duo Client SDK','GitLab',GLOC,'2026-12-12','Not shown','Not stated',
  'Wants TypeScript across frontend and backend and designing APIs other people use, on GitLab\'s AI client team: matches your TypeScript and React work and the APIs you built at Kwara.',
  'Asks for Node.js services, monorepo and ESM packaging and Vue 3, none of which are on your CV. Kenya isn\'t named; confirm before applying.',WWR,GV),
 card(5,'top',W+'5243802-software-developer-clone','Software Developer','SWARA','Hires remotely: Everywhere; visa sponsorship available','2026-12-08','$80k-$90k plus 5-10% equity','Not shown',
  'Wants Python, SQL, Next.js and LLMs: matches your Python APIs and PostgreSQL at Kwara, Next.js in the Fintech Wallet Prototype and your LLM work in the Agentic AI Workflow Engine.',
  'The listing doesn\'t state years of experience or working hours; check both before applying.'),
 card(6,'top',W+'5303906-full-stack-web-developer-clone','Full Stack Web Developer','TechOrCoffee','Bengaluru; onsite or remote; hires remotely Everywhere','2026-12-12','Rs 18L-25L','Not shown',
  'Wants Next.js and TypeScript: matches the Next.js and TypeScript work at Chumz and in the Fintech Wallet Prototype.',
  'Also asks Node.js and MongoDB; your NoSQL experience is Firebase, and Node.js is not on your CV. Pay is in rupees and the team is in Bengaluru.'),
 card(7,'stretch',W+'5299505-backend-developer','Backend Developer','Gartally','Hires remotely: Everywhere','2026-12-11','$24k','2+ years',
  'Wants Python (or Node/PHP) backends on PostgreSQL or MySQL: matches your Python APIs and PostgreSQL at Kwara.',
  'Asks 2+ years; you have about 1 year. Pay is $24k a year.'),
 card(8,'stretch',W+'5243205-software-engineer','Software Engineer','AveFold','Hires remotely: Everywhere; 10am-7pm Pacific hours','2026-12-08','Rs 60,000-80,000 (period not stated)','1+ years',
  'Wants 1+ years with Python, JavaScript, React and Next.js: matches your Python at Kwara and React/Next.js at Chumz and in the wallet prototype.',
  'Works Pacific Time hours, which is overnight in Nairobi; pay is in rupees with no period stated.'),
 card(9,'stretch',W+'5302641-ai-agent-evaluation-task-design-engineer','AI Agent Evaluation & Task Design Engineer','agent7','Hires remotely: Everywhere; company in Hyderabad','2026-12-12','Rs 10L-12L','Freshers and experienced welcome',
  'Designs and evaluates tasks for AI agents with basic Python, and welcomes freshers: matches the agent work in your Agentic AI Workflow Engine and your Python.',
  'Hyderabad-based company paying in rupees; the listing doesn\'t give working hours.'),
 card(10,'stretch',W+'2810727-software-engineer-full-stack','Software Engineer - Full Stack','SalesUP','Kolkata; onsite or remote; hires remotely Everywhere','2026-12-12','Rs 3.6L-4.8L','2+ years',
  'Wants React full-stack work: matches React and TypeScript at Chumz.',
  'Asks 2+ years with Node.js and MongoDB, which are not on your CV, a Monday-to-Saturday week on IST hours, and pays Rs 3.6L-4.8L.'),
 card(11,'stretch',W+'5243232-python-developer','Python Developer','WafyNet','Chennai; onsite or remote; hires remotely Everywhere','2026-12-08','Rs 3L-4L','1+ years',
  'Wants 1+ years of Python: matches your Python APIs at Kwara and FastAPI in the wallet prototype.',
  'Asks Django or Flask, which are not on your CV; pays Rs 3L-4L. Apply by 10 Jan 2027.'),
 card(12,'stretch',W+'5303256-ml-engineer','ML Engineer','Alpha Augmented Services','Hires remotely in: Africa, Asia; CET preferred','2026-12-12','$20k-$40k','2+ years',
  'Open to Africa and wants Python ML with PyTorch or TensorFlow: matches your capstone model fine-tuning and the Strathmore Data Science certificate.',
  'Asks 2+ years in reinforcement learning and combinatorial optimisation, which are not on your CV.'),
 card(13,'stretch',W+'4064102-ai-developer-ai-engineer-agentic-ai-llm-predictive-analytics','AI Developer / AI Engineer - Agentic AI, LLM & Predictive Analytics','KATBOTZ','Hires remotely in: Remote','2026-12-12','Not shown','2+ years of LLM/agentic work (or 3-6 years AI/ML)',
  'Wants agentic AI, LLMs, LangChain and RAG: matches your Agentic AI Workflow Engine and the LLM integrations in the Kwara loan pipeline.',
  'Asks 2+ years of LLM and agent work; you have about 1 year. Kenya isn\'t named; confirm before applying.'),
]

# ---- 14 Dec hand checks (added after the interrupted run) ----
HV='Himalayas API (posting text read 2026-12-14)'
GH='Greenhouse API listing read 2026-12-14'
_gl=[j for j in hand_jobs if j['company']=='GitLab']
hand_jobs=[j for j in hand_jobs if j['company']!='GitLab']
_glwhy={
 'gitlab-intermediate-backend-engineer-abuse-engineering':'GitLab lists this role as Remote, Canada, with core hours that overlap North American time zones and "eligible countries still to be confirmed"; Kenya is not named.',
 'gitlab-intermediate-backend-engineer':'GitLab lists this opening under specific countries (United Kingdom, Poland, Canada/United States, Israel); Kenya is not named.',
 'gitlab-intermediate-backend-engineer-pipeline-authoring':'GitLab lists this role as Remote, Poland, with EU salary bands; Kenya is not named.',
 'gitlab-fullstack-engineer-typescript-ai-engineering-duo-client-sdk':'GitLab lists this role as Remote, Canada; Kenya is not named.'}
for j in _gl:
    why=[v for k,v in _glwhy.items() if j['url'].endswith('/'+k)][0]
    hand_dropped.append(dr_row(j['url'],j['title'],'GitLab','Remote; country-specific per the Greenhouse listing',why,'location',j['posted'],WWR,GH))
for j in hand_jobs:
    if j['company']=='TechOrCoffee': j['tier']='stretch'
def mcard(title,url,exp,fit,gaps):
    return card(0,'top',url,title,'micro1','Remote; Himalayas lists no country restriction (worldwide contractor role)','2026-12-11','$65-$120 per hour (contractor, as shown on Himalayas)',exp,fit,gaps,HV,'Himalayas API posting text read 2026-12-14; expires 2027-02-09')
mic=[
 mcard('Backend Engineer','https://himalayas.app/companies/micro1/jobs/backend-engineer-6781189251','Preferred: 1+ years of backend development',
  'Wants a computing degree and hands-on backend work in Python or TypeScript, with API design and SQL or NoSQL databases as preferred: matches your Strathmore degree, the Python APIs and PostgreSQL at Kwara, and your daily Claude and Cursor use. It is an AI-training contract, not a product job, so it also suits your Agentic AI Workflow Engine experience.',
  'Requires an active paid Microsoft 365 subscription and experience using Claude with Google Workspace, Office and Claude Cowork, which are not on your CV. Pay is per accepted task, hours are not fixed, and the posting says only "Remote", so confirm Kenya is accepted when you apply.'),
 mcard('Full Stack Developer','https://himalayas.app/companies/micro1/jobs/full-stack-developer-3177419367','Preferred: 1+ years of full-stack development',
  'Wants hands-on frontend and backend work in JavaScript, TypeScript or Python, with APIs, databases and frontend-backend integration: matches React and TypeScript at Chumz, Next.js in the Fintech Wallet Prototype and the Python APIs at Kwara.',
  'Requires an active paid Microsoft 365 subscription and experience using Claude with Google Workspace, Office and Claude Cowork, which are not on your CV. Per-task contract pay, and the posting says only "Remote", so confirm Kenya is accepted when you apply.')]
hand_jobs=mic+hand_jobs
for i,j in enumerate(hand_jobs,1): j['rank']=i
hand_dropped += [
 dr_row('https://himalayas.app/companies/xperteez-technology/jobs/junior-machine-learning-engineer-remote-contract','Junior Machine Learning Engineer, Remote - Contract','Xperteez Technology','Global, fully remote','First listed 28 Nov (older than the 7-day window). Asks strong professional or research ML experience, optimising training and inference for memory and throughput; about 15 hours a week of output-paid tasks.','experience','2026-11-28',HV,HV),
 dr_row('https://himalayas.app/companies/inv/jobs/language-alignment-resource-partner-brazilian-portuguese-freelance-ai-trai','Language Alignment & Resource Partner (Brazilian Portuguese) - Freelance AI Trainer','Invisible Technologies','Worldwide contractor','Needs verified C1/C2 Brazilian Portuguese and prior annotation experience.','requirement','2026-11-28',HV,HV),
 dr_row('https://himalayas.app/companies/arkscale-ventures/jobs/launch-your-own-ai-product-monthly-allowance-from-day-one-profit-share','Launch your own AI product: monthly allowance from day one + profit share','Arkscale Ventures','Remote, from anywhere (contractor)','Not a developer job: asks for an AI product that already has active or paying users and a plan for the first 100 users.','requirement','2026-12-13',HV,HV),
 dr_row('https://opportunitiesforyoungkenyans.co.ke/2026/12/11/co-operative-bank-hiring-data-privacy-analyst-and-ict-risk-officer/','Data Privacy Analyst and ICT Risk Officer','Co-operative Bank of Kenya','Kenya','Compliance and ICT risk roles, not software engineering; the blog post only links out to the bank\'s own listings.','other','2026-12-11','Kenya blog (opportunitiesforyoungkenyans.co.ke)','Blog post opened 2026-12-14'),
 dr_row('https://www.brightermonday.co.ke/listings/data-engineer-api-dashboard-and-interoperability-specialist-k7gprx','Data Engineer / API, Dashboard and Interoperability Specialist','CORUS International','Kenya','Asks 8 years of data systems and APIs (same role as the MyJobMag listing above).','experience','2026-12-13','BrighterMonday','BrighterMonday listing read 2026-12-14'),
 dr_row('https://www.fuzu.com/kenya/jobs/geospatial-data-analysis-assistant-un-habitat','Geospatial Data Analysis Assistant','UN-Habitat','Nairobi; on-site individual contractor','Asks 2+ years of GIS and remote sensing (ArcGIS, QGIS, Google Earth Engine) and satellite image interpretation, none of which is on your CV; applications close 20 Dec.','stack','2026-12-11','Fuzu (Kenya live search)','Fuzu posting opened 2026-12-14'),
 dr_row(M+'technology-and-innovation-swahilipot-hub-foundation','Technology and Innovation (Attachment Program, Cohort 1, 2027)','Swahilipot Hub Foundation','Nairobi','Attachment programme for students and recent graduates; names no tools, team or stack to match against your CV.','other','2026-12-12','MyJobMag personalised (signed-in browser)',MV),
]
feed_jobs=[]; feed_health['MyJobMag personalised']['kept']=0
for c in live['coverage']:
  if not c['complete'] and c['source']=='Jobgether' and JG is not None:
    c['note']='Jobgether API returned 403; read in the box browser instead (see the Jobgether browser rows)'
    c['complete']=all(s['complete'] for s in JG['searches'])
hand_jobs += (JG or {}).get('cards',[])
hand_dropped += (JG or {}).get('dropped',[])
run={'schema_version':1,'run_date':D,'checked_at':dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
 'sources':{'jobs':list(live['sources'].keys())+extra_src,'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':len(hand_jobs),'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh,
   'coverage':live['coverage']+extra_cov},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']:,} senior or excluded titles, {dr['not_target_role']:,} not target roles and {dr['location']:,} failed Kenya eligibility. The signed-in browser pass read the MyJobMag personalised feed to its last page and every Wellfound result from the last 7 days."},
  'jobs':hand_jobs,'dropped':hand_dropped,'news':news,'feed_health':feed_health}
if feed_jobs: run['feed_jobs']=feed_jobs
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok', len(hand_jobs), len(hand_dropped))

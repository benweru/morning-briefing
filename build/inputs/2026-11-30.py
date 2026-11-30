# 2026-11-30 RERUN (~11:00-11:45 EAT): Ben said the morning check wasn't good enough. Every role below was
# opened by hand on the employer's page/ATS (or the board page where no employer page exists).
# Morning generator kept as inputs/2026-11-30.morning.py.txt; morning live file as out/remote-live-2026-11-30.morning.json.
import json
live = json.load(open('/workspace/job-search-plus/out/remote-live-2026-11-30.json'))   # rerun at ~10:58 EAT
D='2026-11-30'
dr=live['dropped']
sh=[]
for name,s in live['sources'].items():
    sh.append({'name':name,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')})
sh.append({'name':'LinkedIn rerun (27 keywords x Nairobi + remote-Kenya, paced with backoff)','ok':True,'pulled':467,'fresh':83,'kept':6,'error':None})
sh.append({'name':'Fuzu (public pages)','ok':True,'pulled':289,'fresh':45,'kept':2,'error':'IT category read in full (31 pages, 306 listings); keyword search is ignored by the site, so other categories were read only through the newest ~300 listings'})
sh.append({'name':'MyJobMag public (IT + sales fields)','ok':True,'pulled':1396,'fresh':58,'kept':7,'error':'Personalised feed needs a signed-in browser; used the 07:38 EAT snapshot (75 roles, pages 1-3) plus public IT and sales listings back to 22 Oct'})
sh.append({'name':'BrighterMonday + careers watchlist (render.py collectors)','ok':True,'pulled':20,'fresh':20,'kept':4,'error':None})
sh.append({'name':'Wellfound','ok':False,'pulled':0,'fresh':0,'kept':0,'error':'Not run in the rerun: browser-only by Ben\'s choice and no browser pass was available'})
RR='Rerun 30 Nov (hand-checked)'
GH='https://job-boards.greenhouse.io/canonical/jobs/'
V=lambda s: s+', '+D
HC='Hand-checked 30 Nov'
A='/workspace/apps/2026-11-30/'  # jd.md files the Nairobi entries below are taken from
jobs=[
 dict(rank=2,tier='top',hand_checked=HC,url=GH+'6401160',title='Python Software Engineer, Commercial Systems',company='Canonical',
      location_as_stated='Home based - EMEA ("This role will be based remotely in the EMEA region"); Canonical also lists it for Kenya on Fuzu',
      posted='Always-open Greenhouse req (first published 2024-11-15, updated 2026-08-05); relisted on Fuzu 2026-11-29, Fuzu closes 2026-12-06',
      salary_as_shown='Not shown',experience_asked='No years stated; Python development experience, degree, travel twice a year',
      found_via=RR+' (Fuzu, then Canonical Greenhouse)',verified=V('Open on Canonical Greenhouse board API'),
      fit='Python services that automate SaaS seat management and feed data sources into a data mesh, close to his integrations and webhook work.',
      gaps='Kenya is covered by EMEA but not named on Canonical\'s page. Canonical rejected his Graduate SWE application in October.'),
 dict(rank=6,tier='stretch',hand_checked=HC,url=GH+'6132532',title='Cloud Field Engineer',company='Canonical',
      location_as_stated='Home based - Worldwide',
      posted='Always-open Greenhouse req (first published 2024-07-24); relisted on Fuzu 2026-11-26',
      salary_as_shown='Not shown',experience_asked='No years stated; intermediate to advanced Python, Linux and networking, cloud concepts',
      found_via=RR+' (Fuzu, then Canonical Greenhouse)',verified=V('Open on Canonical Greenhouse board API'),
      fit='Customer-facing engineering in Python, between software and solutions work.',
      gaps='Expects working knowledge of Kubernetes, OpenStack and Linux networking, which his CV does not show.'),
 dict(rank=7,tier='stretch',hand_checked=HC,url=GH+'6783943',title='MLOps Field Engineer',company='Canonical',
      location_as_stated='Home based - Worldwide ("can accommodate candidates from almost any country")',
      posted='Always-open Greenhouse req (first published 2025-04-10)',
      salary_as_shown='Not shown',experience_asked='No years stated; experience in data engineering, MLOps or big data',
      found_via=RR+' (Fuzu, then Canonical Greenhouse)',verified=V('Open on Canonical Greenhouse board API'),
      fit='AI/ML infrastructure plus client demos, using Python.',
      gaps='Asks for MLOps or big-data experience and Kubernetes/Kubeflow, which he does not have.'),
]
# Kenya-based roles, hand-checked 30 Nov; every field below is from /workspace/apps/2026-11-30/<slug>/jd.md
jobs += [
 dict(rank=1,tier='top',local=True,hand_checked=HC,url='https://www.zeraki.app/jobs/ai-engineer-1',title='AI Engineer',company='Zeraki',
      location_as_stated='Nairobi, Kenya (workspace listed as Nairobi); full time',
      posted='Not shown on Zeraki\'s page; listed on aggregator sites around 13-29 Nov 2026. No closing date on Zeraki\'s page (an unofficial aggregator says 13 Dec, unconfirmed)',
      salary_as_shown='KSh 120,000-180,000 gross',
      experience_asked='1-2 years of software engineering experience, including internships; degree in CS or related field, or equivalent practical experience; solid Python or Java; SQL, REST APIs and Git',
      found_via=RR+' (careers watchlist, then Zeraki\'s own job page)',verified=V('Open on Zeraki\'s careers site; apply goes to a Criteria Corp assessment'),
      fit='Junior AI role building internal agents, AI developer tools and AI product features in Python, which matches his LLM and integrations work.',
      gaps='Zeraki\'s page shows no closing date; the role also asks for evaluation and data-privacy work he hasn\'t shown on his CV yet.'),
 dict(rank=3,tier='top',local=True,hand_checked=HC,url='https://www.brightermonday.co.ke/listings/database-software-engineer-2kqr66',title='Database Software Engineer',company='Neptune Software Ltd',
      location_as_stated='Nairobi, Kenya (applicant location: Kenya); full time, 8 to 5',
      posted='About 1 week before 30 Nov 2026 on BrighterMonday; no closing date stated',
      salary_as_shown='Confidential (not listed)',
      experience_asked='No years stated; deep SQL and DBMS proficiency (Oracle, PostgreSQL and others), ETL, Java/Python; bachelor\'s in CS, IS, Maths or related, or equivalent practical experience',
      found_via=RR+' (BrighterMonday)',verified=V('Open on BrighterMonday with Easy Apply shown (jobseeker account needed)'),
      fit='Database and ETL work for a financial-services business, using SQL and Python.',
      gaps='Asks for deep Oracle/PostgreSQL proficiency and report design, more database depth than his CV shows.'),
 dict(rank=4,tier='top',local=True,hand_checked=HC,role_anchor='full-stack-developer',url='https://www.pentapay.africa/careers',title='Full Stack Developer',company='PentaPay',
      location_as_stated='Nairobi; full time',
      posted='Not shown; no closing date stated',
      salary_as_shown='Not shown',
      experience_asked='Not stated (the careers page gives only a one-line blurb: build, test and scale core fintech features, front end to back end)',
      found_via=RR+' (careers watchlist)',verified=V('Listed as open on PentaPay\'s careers page; apply via the "Apply now" button next to this opening'),
      fit='Full-stack fintech features for a B2B payments platform, close to his full-stack and payments work.',
      gaps='No stack, years or dates published; the page has no per-role link, so use the button next to "Full Stack Developer".'),
 dict(rank=5,tier='top',local=True,hand_checked=HC,role_anchor='ml-engineer',url='https://www.pentapay.africa/careers',title='ML Engineer',company='PentaPay',
      location_as_stated='Nairobi / Hybrid-Remote',
      posted='Not shown; no closing date stated',
      salary_as_shown='Not shown',
      experience_asked='Not stated (one-line blurb: design, train and deploy ML models powering the PentaScore credit-risk score)',
      found_via=RR+' (careers watchlist)',verified=V('Listed as open on PentaPay\'s careers page; apply via the "Apply now" button next to this opening'),
      fit='Applied ML on credit-risk scoring for African fintech, using Python.',
      gaps='No years, libraries or job type published; credit-risk modelling isn\'t on his CV yet. Same careers page as the Full Stack role; use the button next to "ML Engineer".'),
]
jobs.sort(key=lambda j: j['rank'])
def drop(url,title,company,loc,reason,code,posted=None,found=RR,verified=None):
    d=dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,found_via=found)
    if posted:d['posted']=posted
    d['verified']=verified or V('Opened')
    return d
H='https://himalayas.app/companies/'
W='https://weworkremotely.com/remote-jobs/'
dropped=[
 # this morning's 8 (all were unchecked)
 drop('https://www.linkedin.com/jobs/view/full-stack-software-engineer-mapping-at-zipline-4495834856','Full Stack Software Engineer - Mapping','Zipline','Nairobi and other African cities (Zipline Greenhouse 8218312003)','The posting body is for a Senior engineer and asks for 8+ years.','experience',verified=V('Zipline Greenhouse posting read')),
 drop(W+'smartsheet-software-engineer-ii-ai-experience-remote-eligible','Software Engineer II, AI Experience (Remote Eligible)','Smartsheet','Smartsheet Greenhouse: REMOTE, USA','US-only remote; the WWR "Anywhere" tag is wrong.','location',verified=V('Smartsheet Greenhouse 8412232 read')),
 drop(W+'pinterest-solutions-engineer-ads-product-innovation','Solutions Engineer - Ads Product & Innovation','Pinterest','Pinterest Greenhouse: San Francisco / Remote, US','US-only; the WWR "Anywhere" tag is wrong.','location',verified=V('Pinterest Greenhouse 8356222 read')),
 drop(H+'energi/jobs/full-stack-developer','Full Stack Developer','Energi','Himalayas: most countries incl. Kenya','Part-time 20 h/week at $20/h, half paid in ETH/NRG locked 18 months; blockchain experience required.','stack'),
 drop(H+'bjak/jobs/ai-security-engineer-9794154810','AI Security Engineer','Bjak','Himalayas: worldwide','3+ years in application or AI security plus Malaysian SC TRM / BNM RMiT controls.','experience'),
 drop(H+'mercor/jobs/data-analyst-insights-specialist','Data Analyst - Insights Specialist','Mercor','Himalayas: many countries incl. Kenya; prefers US, Europe, UK or Canada','Contract document review in Excel/PowerPoint with 2+ years asked; not an engineering role.','other'),
 drop(H+'rise-data-labs/jobs/bengali-language-ai-training-specialist','Bengali Language AI Training Specialist','Rise Data Labs','Himalayas: worldwide','Needs Bengali fluency.','requirement'),
 drop(H+'rise-data-labs/jobs/ai-training-specialist-stem-focus','AI Training Specialist - STEM Focus','Rise Data Labs','Himalayas: worldwide','Contract data-annotation work, not an engineering role.','other'),
 # rerun live-search roles checked and rejected
 drop(H+'rise-data-labs/jobs/ai-training-specialist-arabic-fluency-required','AI Training Specialist - Arabic Fluency Required','Rise Data Labs','Himalayas: list incl. Kenya','Needs Arabic fluency.','requirement'),
 drop(H+'bjak/jobs/devsecops-engineer-6522852231','DevSecOps Engineer','Bjak','Himalayas: worldwide','3+ years DevOps/cloud security plus Malaysian regulatory controls.','experience'),
 drop(H+'anyone-ai/jobs/backend-developer-ecuador','Backend Developer (Ecuador)','Anyone AI','Ecuador','Ecuador only.','location'),
 drop(W+'airbnb-systems-engineer-tech-foundations-jira-cloud','Systems Engineer, Tech Foundations (Jira cloud)','Airbnb','Airbnb Greenhouse: Remote - Bangalore, India','India only.','location',verified=V('Airbnb Greenhouse 8312713 read')),
 drop(W+'airbnb-software-engineer-payments','Software Engineer, Payments','Airbnb','Airbnb Greenhouse: Remote, USA','US only.','location',verified=V('Airbnb Greenhouse 8274152 read')),
 drop(W+'pinterest-software-engineer-ii-epd-ads','Software Engineer II, EPD Ads','Pinterest','Pinterest Greenhouse: US offices / Remote, US','US only.','location',verified=V('Pinterest Greenhouse 8227344 read')),
 drop(W+'upstart-frontend-software-engineer-personal-loans','Frontend Software Engineer, Personal Loans','Upstart','Upstart Greenhouse: United States, Remote','US only.','location',verified=V('Upstart Greenhouse 8274702 read')),
 drop(W+'beyondtrust-site-reliability-engineer','Site Reliability Engineer','BeyondTrust','BeyondTrust Greenhouse: Remote United States','US only.','location',verified=V('BeyondTrust Greenhouse 8256040 read')),
 drop(W+'rubrik-job-board-services-engineering-leader-professional-services','Services Engineering Leader, Professional Services','Rubrik','WWR: Anywhere','Leadership role.','experience'),
 drop('https://www.linkedin.com/jobs/view/projects-engineer-%E2%80%94-infrastructure-projects-at-btn-solutions-4496072907','Projects Engineer - Infrastructure Projects','BTN Solutions','Nairobi','Physical infrastructure projects, not software.','other',found=RR+' (LinkedIn)'),
 drop(H+'xperteez-technology/jobs/junior-machine-learning-engineer-remote-contract','Junior Machine Learning Engineer, Remote - Contract','Xperteez Technology (micro1)','Global, fully remote','About 15 h/week, paid per task; looks like the micro1 Junior ML Engineer role he applied to on 13 Nov.','other'),
 drop(H+'verto/jobs/payments-analyst','Payments Analyst','Verto','Kenya','Payments operations, 12-month contract, 2-4 years in payments asked.','experience'),
 drop('https://jobs.ashbyhq.com/supabase/da282b12-4c4a-4eb1-b983-58543ed58ec5','Engineering Productivity Engineer','Supabase','Remote, Global','7+ years asked.','experience',verified=V('Supabase Ashby posting read')),
 drop('https://jobs.ashbyhq.com/supabase/62ad3b86-3a18-435a-ab29-dc62b77154e5','Product Security Engineer','Supabase','Remote, Global','Specialist security role asking for strong product-security experience.','experience',verified=V('Supabase Ashby posting read')),
 drop('https://jobs.ashbyhq.com/supabase/e1880633-5d58-4f38-833e-1bdef24d0bf9','Platform Engineer - Database','Supabase','Remote, EMEA','No longer on Supabase\'s Ashby board.','closed',verified=V('Supabase Ashby board checked')),
 drop(H+'featherless-ai/jobs/machine-learning-engineer-training-optimization-6594100484','Machine Learning Engineer - Training Optimization','Featherless AI','Himalayas: worldwide','Needs strong large-model training and multi-GPU distributed training experience.','experience'),
 drop(H+'syd-life-ai/jobs/ai-research-engineer','AI Research Engineer','Syd Life AI','Remote, anywhere','Asks for a PhD or an equivalent research record.','requirement',verified=V('careers.syd.life posting read')),
 drop(H+'syd-life-ai/jobs/qa-engineer','QA Engineer','Syd Life AI','Remote, anywhere','Mobile QA on iOS and Android; he applied to Syd Life on 24 Nov.','other'),
 drop('https://jobgether.com/offer/6b07a8351870ab7f4cca3ddf-ai-software-engineer','AI Software Engineer','Scale Army Careers','Jobgether: LATAM, Africa, Eastern Europe; US Eastern hours','4+ years asked and 9-5 EST hours. Closest Jobgether near-miss.','experience',found=RR+' (Jobgether near-miss)'),
 drop('https://www.linkedin.com/jobs/view/on-technical-sales-engineer-at-nokia-4476019713','ON Technical Sales Engineer','Nokia','Kenya','Needs Nokia 1830 PSS optical-network pre-sales experience.','stack',found=RR+' (LinkedIn)'),
 drop('https://www.linkedin.com/jobs/view/payroll-systems-analyst-at-wave-mobile-money-4488094487','Payroll Systems Analyst','Wave Mobile Money','Remote, list of countries without Kenya','Kenya not in the country list; 3+ years payroll systems.','location',found=RR+' (LinkedIn)'),
 drop('https://www.myjobmag.co.ke/job/database-developer-cigna-2','Database Developer','Cigna','Nairobi','Listed on MyJobMag (24 Nov, 2 years SQL Server) but not on Cigna\'s own Workday board, so it could not be verified.','closed',found=RR+' (MyJobMag)',verified=V('MyJobMag page read; Cigna Workday searched')),
 drop('https://endeleafinance.com/careers/flutter-mobile-engineer','Flutter Mobile Engineer','Endelea Finance','Nairobi, hybrid','Asks for solid commercial Flutter experience.','stack',found=RR+' (careers watchlist)'),
 drop('https://www.fuzu.com/kenya/jobs/data-engineer-apa-life-insurance-limited','Data Engineer','APA Life','Nairobi, on-site','3 years of data engineering asked.','experience',found=RR+' (Fuzu)'),
 drop('https://www.fuzu.com/kenya/jobs/business-systems-analyst-job-britam-corporate-staffing-services','Business Systems Analyst','Britam (via Corporate Staffing)','Nairobi, on-site','3 years asked.','experience',found=RR+' (Fuzu)'),
] + [d for d in json.load(open('/workspace/rerun-2026-11-30/run-2026-11-30.published-morning.json'))['dropped']] + [
 drop('https://riana.zohorecruit.com/jobs/Careers/676824000002014001/JUNIOR-SOFTWARE-DEVELOPER','Junior Software Developer','Riana Infotech Limited (RIANA Group)','Nairobi, Kenya, on-site; contract','closed: deadline 12 Nov','closed',verified=V('Riana\'s own careers post gives a 12 Nov 2026 deadline')),
]
news=json.load(open('/workspace/build/inputs/news-2026-11-30.json'))
def fj(title,company,loc,source,url,posted,fit,deadline=None,salary='Not shown'):
    d=dict(title=title,company=company,location=loc,source=source,url=url,posted=posted,salary_as_shown=salary,fit_note=fit,already_applied=False)
    if deadline:d['deadline']=deadline
    return d
feed_jobs=[
 fj('Application Support Engineer','Network International','Nairobi','MyJobMag personalised','https://www.myjobmag.co.ke/job/application-support-engineer-network-international-2','2026-11-26','Support role using SQL, Python and Linux with on-call shifts; asks for banking/payments/card-systems experience, so a weak fit.'),
]
feed_health={
 'Fuzu':{'pulled':289,'pulled_is_approximate':False,'kept':0,'signed_in':False,'error':'IT category read in full (306); Canonical roles moved to the main list after checking on Greenhouse; Riana dropped (deadline 12 Nov).'},
 'MyJobMag personalised':{'pulled':75,'pulled_is_approximate':False,'kept':1,'signed_in':True,'error':'07:38 EAT snapshot (pages 1-3); pages 4-5 not read.'},
}
run={'schema_version':1,'run_date':D,'checked_at':'2026-11-30T11:45:00+03:00',
 'sources':{'jobs':list(live['sources'].keys())+['LinkedIn rerun (27 keywords)','Fuzu (public, IT category in full)','MyJobMag public + personalised snapshot','BrighterMonday','Careers watchlist','Canonical Greenhouse'],
  'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':len(jobs),'generated_by':'job-search-plus/live/remote_live.py (rerun ~10:58 EAT) + hand checks','sources':sh},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"Rerun at about 11:00 EAT because the morning list was unchecked. The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']} not target roles, {dr['location']} failed Kenya eligibility, {dr['applied']} already applied to. LinkedIn was retried on all 27 keywords (Nairobi and remote-in-Kenya, paced, with backoff): 54 requests, no 429s. Fuzu's IT category was read in full and MyJobMag's public IT and sales listings back to 22 Oct. Jobgether kept 0 because every fresh role is region-locked (Europe, US, Americas, Asia) or senior; the one Africa-eligible near-miss asks for 4+ years. We Work Remotely's 'Anywhere in the World' tag was wrong for every role checked (all US, UK, India, Poland or Mexico on the employer's page). Every role on this page, and every one in Dropped, was opened by hand. Canonical's Junior Ubuntu Software Engineer and Python Engineer are still open but were shown in October briefings, so they are not repeated. Wellfound was not rerun (browser-only)."},
 'jobs':jobs,'dropped':dropped,'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

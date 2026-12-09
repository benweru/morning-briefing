import json, os, datetime as dt
D='2026-12-09'
live=json.load(open('/workspace/job-search-plus/out/remote-live-'+D+'.json'))
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
bp=json.load(open('/workspace/job-search-plus/state/browser-pass-'+D+'.json'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
WF_PARTIAL = f"{wf['results_read']} of {wf['total_shown']} results read (newest first, to the 1-week boundary); Wellfound has no date filter, so the older ones were not read"
sh.append({'name':'Wellfound (signed-in browser, remote everywhere, 0-5 years)','ok':True,'pulled':wf['results_read'],'fresh':wf['results_read'],'kept':4,'error':WF_PARTIAL})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':mj['total_listings'],'fresh':mj['total_listings'],'kept':0,'error':None})
news=json.load(open('/workspace/build/inputs/news-'+D+'.json'))

M='https://www.myjobmag.co.ke/job/'
def fj(t,c,slug,p,dl,fn,applied=False,loc='Nairobi'):
    return dict(title=t,company=c,location=loc,source='MyJobMag personalised',url=M+slug,posted=p,salary_as_shown='Not shown',deadline=dl,employer_deadline=dl,fit_note=fn,already_applied=applied)
feed_jobs=[
 fj('Networking Service Delivery Field Support Engineer (L3)','NTT Ltd','networking-service-delivery-field-support-engineer-l3-ntt-ltd','2026-12-08','Not shown','Network field support role; asks a networking certification such as Cisco.'),
 fj('Monitoring & Support Associate (Commercial)','D.Local (dLocal)','monitoring-and-support-associate-commercial-d-local','2026-12-08','Not shown','Payments monitoring and support role; asks working SQL and Excel.'),
 fj('Management Information Systems Officer II','Unclaimed Financial Assets Authority (UFAA)','management-information-systems-officer-ii-unclaimed-financial-assets-authority-ufaa','2026-12-08','Not shown','Entry-grade MIS role at a government authority.'),
 fj('Management Information Systems Officer I','Unclaimed Financial Assets Authority (UFAA)','management-information-systems-officer-i-unclaimed-financial-assets-authority-ufaa','2026-12-08','Not shown','MIS role; asks 3 years at Officer II grade.'),
 fj('Information Communication Technology Officer II','Unclaimed Financial Assets Authority (UFAA)','information-communication-technology-officer-ii-unclaimed-financial-assets-authority-ufaa','2026-12-08','Not shown','Entry-grade ICT support role at a government authority.'),
]
feed_health={'MyJobMag personalised':{'pulled':mj['total_listings'],'pulled_is_approximate':False,'kept':len(feed_jobs),'signed_in':mj['signed_in'],'error':None}}
extra_cov=[
 {'source':'MyJobMag personalised (browser)','read':mj['pages_read'],'total':mj['pages_total'],'unit':'pages','complete':mj['pages_read']==mj['pages_total'],'note':f"Signed in; {mj['total_listings']} listings on {mj['pages_total']} pages, the personalised feed ends at page {mj['pages_total']}"},
 {'source':'Wellfound (browser)','read':wf['results_read'],'total':wf['total_shown'],'unit':'results','complete':False,'note':'Read newest-first to the 1-week boundary; Wellfound shows '+str(wf['total_shown'])+' results with no date filter, so the older ones were not read'},
]
extra_src=['MyJobMag personalised (signed-in browser)','Wellfound (signed-in browser, remote everywhere)','Fuzu (public IT category)']

W='https://wellfound.com/jobs/'
VER='Wellfound posting opened in the signed-in browser on 2026-12-09'
def wj(rank,tier,slug,title,company,loc,posted,salary,exp,fit,gaps):
    return dict(rank=rank,tier=tier,url=W+slug,title=title,company=company,location_as_stated=loc,posted=posted,salary_as_shown=salary,experience_asked=exp,found_via='Wellfound (signed-in browser pass)',verified=VER,fit=fit,gaps=gaps)
hand_jobs=[
 wj(1,'top','5245490-n8n-automation-crm-migration-developer','n8n Automation & CRM Migration Developer','Josh No Code','Remote only; hires remotely Everywhere (company in Miami); fluent English','2026-12-08','Contract: $550 per project plus $50 on-time bonus; projects last 3-4 weeks','2+ years',
    'Wants deep n8n (sub-workflows, expressions, custom JS), REST APIs, webhooks, JSON and OAuth2, with JS or Python: matches the n8n loan pipeline, webhooks and LLM integrations you built at Kwara.',
    'Asks 2+ years and proven CRM-to-CRM migrations (HubSpot, Salesforce, JobTread): you have about 1 year and no CRM migration on your CV. Project-based contract with low pay, not a salaried job.'),
 wj(2,'top','2810727-software-engineer-full-stack','Software Engineer - Full Stack','SalesUP','Remote (Everywhere); fixed hours Mon-Sat 10 AM-7 PM IST; no visa sponsorship','2026-12-08 (Wellfound shows posted yesterday on an older job id, so a repost)','₹3.6L-₹4.8L per year; no equity','2+ years',
    'Wants React, JavaScript, Python/Flask for ML pieces and LLM work (OpenAI, Hugging Face) plus integrations: matches your React/TypeScript frontend work and the LLM integrations at Kwara and in the Agentic AI Workflow Engine.',
    'Main stack is Node.js and MongoDB, which are not on your CV (your NoSQL work is Firebase on Strathmover); asks 2+ years; Mon-Sat schedule and low rupee pay.'),
 wj(3,'stretch','4897619-full-stack-developer-ai-saas','Full-Stack Developer - AI SaaS','Tecavy','Remote only; hires remotely Everywhere; preferred timezone Pacific Time; no relocation or visa','2026-12-02 (Wellfound: posted 1 week ago)','₹5L-₹9L; no equity','2+ years',
    'Wants React, Next.js, TypeScript, PostgreSQL and AI-powered workflows and dashboards: matches your Fintech Wallet Prototype (Next.js, PostgreSQL ledger) and Kwara automation work.',
    'Backend is Node.js REST APIs and it wants Azure/GCP and CI/CD: no Node.js or cloud platform on your CV; asks 2+ years; Pacific Time preference means late overlap from Nairobi.'),
 wj(4,'stretch','5243205-software-engineer','Software Engineer','AveFold','Remote only; hires remotely Everywhere (San Francisco and Bengaluru); collaboration hours 10:00-19:00 Pacific','2026-12-08','₹60,000-₹80,000 (period not stated); no equity','1+ years',
    'Wants Python, JavaScript, React/Next.js, REST APIs, Git and databases to build prototypes and integrations: matches your Python APIs at Kwara and React/Next.js projects; 1+ years is within your experience.',
    'Collaboration window 10:00-19:00 Pacific is 21:00-06:00 in Nairobi; Node.js is not on your CV; low rupee pay at a founder-led agency.'),
]
def dr_row(url,title,company,loc,reason,code,posted='',via='Wellfound (signed-in browser pass)',ver=VER):
    return dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,posted=posted,salary_as_shown='',experience_asked='',found_via=via,verified=ver,note='')
hand_dropped=[
 dr_row(W+'5238389-marketing-social-media-associate-entry-level-clone','Mobile Developer, Full-Stack and AI (Flutter)','DontTrace.com','Remote only; hires Everywhere; preferred timezone Central Time','Asks 3+ years of mobile work with a live Flutter app in both stores; Flutter and Dart are not on your CV.','stack','2026-12-08'),
 dr_row(W+'5148009-software-engineer-civic-technology-platform','Software Engineer, Civic Technology Platform','Free Society','Remote only; hires Everywhere','Internship with no pay shown.','other','2026-12-02'),
 dr_row(W+'5147771-full-stack-developer-intern','Full Stack Developer Intern','SoraSignals','Remote only; hires Everywhere','Stipend internship building a crypto arbitrage platform.','other','2026-12-02'),
 dr_row(W+'5143418-technical-co-founder-ai-engineer','Technical Co-Founder / AI Engineer','Verix AI','Remote only; hires Everywhere','Co-founder role with no salary or equity shown; asks 3+ years.','other','2026-12-02'),
 dr_row(W+'2012961-ai-ml-engineer-internship-unpaid','Data Science & AI/ML Engineer Internship (Unpaid)','Voicera.io','Remote only; hires Everywhere','Unpaid internship that asks 3+ years of computer vision and deep learning.','other','2026-12-02'),
 dr_row(W+'5138116-software-engineer','Software Engineer','GC works','Remote only; hires Everywhere','First and lead engineer for the company, a senior-leaning role.','experience','2026-12-02'),
 dr_row(W+'5245456-full-stack-product-engineer-react-typescript-node-or-c-net-ai-enabled','Full-Stack Product Engineer (React/TypeScript + Node or C#/.NET, AI-enabled)','Dualnova','Remote only; Latin America','Latin America only.','location','2026-12-08'),
 dr_row(M+'health-informatics-technical-support-casual-engagement-christian-health-association-of-kenya-chak','Health Informatics Technical Support (Casual Engagement)','Christian Health Association of Kenya (CHAK)','Duty station CHAK offices, Meru; preference for Meru-based candidates','Based in Meru, not Nairobi; casual engagement.','location','2026-12-08','MyJobMag personalised (signed-in browser)','MyJobMag posting opened in the signed-in browser on 2026-12-09'),
 dr_row(M+'scrum-master-senior-supervisor-cigna','Scrum Master Senior Supervisor','Cigna','Nairobi','Senior supervisor of Scrum Masters with people management; not an engineering role.','experience','2026-12-08','MyJobMag personalised (signed-in browser)','MyJobMag posting opened in the signed-in browser on 2026-12-09'),
]
LI='LinkedIn (Kenya board lead, posting opened 2026-12-09)'
MJ='MyJobMag (Kenya board lead, posting opened 2026-12-09)'
hand_dropped += [
 dr_row('https://www.linkedin.com/jobs/view/ict-officer-at-entry-level-jobs-in-kenya-campusbiz-co-ke-4498696760','ICT Officer','Entry-level Jobs in Kenya - campusbiz.co.ke','Nairobi, Nairobi County, Kenya','Aggregator repost of National Lottery Board ICT Officer II (NLB/IOII/2/2026), already shown in the 8 December briefing.','other','2026-12-08',LI,'LinkedIn posting opened 2026-12-09'),
 dr_row('https://www.linkedin.com/jobs/view/junior-sales-engineer-at-serene-products-services-4497492637','Junior Sales Engineer','Serene Products & Services','Nairobi County, Kenya','Asks 1-2 years of sales experience, preferably in the construction industry, plus travel; you have no sales experience.','requirement','2026-12-09',LI,'LinkedIn posting opened 2026-12-09'),
 dr_row('https://www.myjobmag.co.ke/job/intern-communication-and-data-science-mashinaniworks','Intern - Communication and Data Science','MashinaniWORKS','Nairobi, KE','Eligibility limited to residents of community conservancies in Maasai Mara, coastal and northern Kenya.','requirement','2026-12-02',MJ,'MyJobMag posting opened 2026-12-09'),
 dr_row('https://www.myjobmag.co.ke/job/technical-support-operator-countrywide-id-mg-0044-mogo-finance','Technical Support Operator - Countrywide - ID: MG_0044','Mogo Finance','Nairobi, KE','Field role inspecting repossessed motorcycles and installing GPS trackers; not a software role.','stack','2026-11-26',MJ,'MyJobMag posting opened 2026-12-09'),
]
run={'schema_version':1,'run_date':D,'checked_at':dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
 'sources':{'jobs':list(live['sources'].keys())+extra_src,'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':len(hand_jobs),'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh,
   'coverage':live['coverage']+extra_cov},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']:,} not target roles and {dr['location']} failed Kenya eligibility. The signed-in browser pass read the MyJobMag personalised feed to its last page and Wellfound newest-first to the 1-week boundary."},
 'jobs':hand_jobs,'dropped':hand_dropped,'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

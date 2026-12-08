import json, os, datetime as dt
live=json.load(open('/workspace/job-search-plus/out/remote-live-2026-12-08.json'))
D='2026-12-08'
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
bp=json.load(open('/workspace/job-search-plus/state/browser-pass-2026-12-08.json'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name':'Wellfound (signed-in browser, remote everywhere, 0-5 years)','ok':True,'pulled':wf['results_read'],'fresh':wf['results_read'],'kept':0,'error':f"{wf['results_read']} of {wf['total_shown']} results read (most recent first, to the 7-day boundary); the older ones were not read"})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':136,'fresh':136,'kept':0,'error':None})
news=json.load(open('/workspace/build/inputs/news-2026-12-08.json'))

M='https://www.myjobmag.co.ke/job/'
def fj(t,c,slug,p,dl,fn,applied=False,loc='Nairobi'):
    return dict(title=t,company=c,location=loc,source='MyJobMag personalised',url=M+slug,posted=p,salary_as_shown='Not shown',deadline=dl,employer_deadline=dl,fit_note=fn,already_applied=applied)
feed_jobs=[
 fj('Information Communication Technology Officer II','Unclaimed Financial Assets Authority (UFAA)','information-communication-technology-officer-ii-unclaimed-financial-assets-authority-ufaa','2026-12-08','2026-12-29','ICT officer role at a government authority.'),
 fj('Management Information Systems Officer II','Unclaimed Financial Assets Authority (UFAA)','management-information-systems-officer-ii-unclaimed-financial-assets-authority-ufaa','2026-12-08','2026-12-29','Management information systems role at a government authority.'),
 fj('Management Information Systems Officer I','Unclaimed Financial Assets Authority (UFAA)','management-information-systems-officer-i-unclaimed-financial-assets-authority-ufaa','2026-12-08','2026-12-29','Management information systems role at a government authority.'),
 fj('Assistant ICT','Session Blue Contractors','assistant-ict-session-blue-contractors','2026-11-18','2026-12-18','Assistant ICT role.'),
 fj('Contract Support - ICT Division','KIPPRA','contract-support-divisions-information-communication-technology-kippra','2026-11-17','2026-12-30','Contract ICT support role.'),
 fj('Business Systems Analyst (1 Year Fixed Term Contract)','Britam','business-systems-analyst-1-year-fixed-term-contract-britam','2026-11-25','2026-12-25','Business systems analyst contract role.'),
 fj('Advanced Analytics Engineer','Plan International','advanced-analytics-engineer-plan-international','2026-12-01','2026-12-31','Analytics engineering role.'),
 fj('ICT Officer II','National Lottery Board','ict-officer-ii-national-lottery-board','2026-12-01','2026-12-21','ICT officer role.'),
 fj('Application Support Engineer','Network International','application-support-engineer-network-international-2','2026-11-26','2026-12-26','Application support engineering role.'),
 fj('Associate AI & Cloud Technical Architect','NTT Ltd','associate-ai-and-cloud-technical-architect-ntt-ltd','2026-12-02','2027-01-01','AI and cloud technical role.'),
 fj('Junior AI Product Development Specialist','KiliMax Software','junior-ai-product-development-specialist-kilimax-software','2026-11-19','2026-12-19','Junior AI product role; already applied 20 Nov.',True),
 fj('AI Automation & Operations Optimisation Specialist','Talent Match Africa','ai-automation-and-operations-optimisation-specialist-talent-match-africa','2026-11-25','2026-12-25','AI automation role; already applied 26 Nov.',True),
 fj('Junior Software Developer','Bridge Talent Management','junior-software-developer-bridge-talent','2026-11-10','2026-12-10','Junior developer role; already applied 11 Nov.',True),
]
feed_health={'MyJobMag personalised':{'pulled':136,'pulled_is_approximate':False,'kept':len(feed_jobs),'signed_in':True,'error':None},
             'Fuzu':{'pulled':0,'pulled_is_approximate':False,'kept':0,'signed_in':False,'error':'The signed-in Fuzu pass was not read this run; the public Fuzu IT category was read by the search script.'}}
extra_cov=[
 {'source':'MyJobMag personalised (browser)','read':mj['pages_read'],'total':mj['pages_total'],'unit':'pages','complete':True,'note':'Signed in; 136 listings on 6 pages, the personalised feed ends at page 6'},
 {'source':'Wellfound (browser)','read':wf['results_read'],'total':wf['total_shown'],'unit':'results','complete':False,'note':'Read newest-first to the 7-day boundary; Wellfound shows 244 results with no date filter, so the older ones were not read'},
 {'source':'Fuzu (signed-in browser)','read':0,'total':None,'unit':'pages','complete':False,'note':'Not read this run; the public Fuzu IT category was read to the end by the search script'},
]
extra_src=['MyJobMag personalised (signed-in browser)','Wellfound (signed-in browser, remote everywhere)','Fuzu (public IT category)']

def dr_row(url,title,company,loc,reason,code,posted=''):
    return dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,posted=posted,salary_as_shown='',experience_asked='',found_via='Wellfound (signed-in browser pass)',verified='Wellfound posting opened in the signed-in browser on 2026-12-08',note='')
W='https://wellfound.com/jobs/'
hand_dropped=[
 dr_row(W+'5206416-data-analyst-clone','Full Stack Developer','AI Interview Assistant','Remote only; hires remotely Everywhere','Asks 3+ years of experience (you have about 1 year); the product is a tool that hides answers during live job interviews, which is an ethical risk to put on your CV.','experience','2026-12-05'),
 dr_row(W+'5206317-aws-certified-developer-ai-ml-engineer','AWS Certified Developer / AI-ML Engineer','Appicenter','Onsite or remote; Bengaluru; hires remotely Everywhere; contract','Makes an AWS Developer or ML Engineer Associate certification mandatory, which you do not hold, and asks 1+ years of AWS serverless work.','requirement','2026-12-05'),
 dr_row(W+'4546260-senior-full-stack-product-engineer-react-native-node-js-next-js','Senior Full-Stack Product Engineer (React Native, Node.js, Next.js)','lestolabs.com','Onsite or remote; Palo Alto; hires remotely Everywhere','Asks 5+ years of experience at a senior level; you have about 1 year.','experience','2026-12-01'),
]
run={'schema_version':1,'run_date':D,'checked_at':dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
 'sources':{'jobs':list(live['sources'].keys())+extra_src,'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':0,'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh,
   'coverage':live['coverage']+extra_cov},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']:,} not target roles and {dr['location']} failed Kenya eligibility. The signed-in browser pass read the MyJobMag personalised feed to its last page and Wellfound newest-first to the 7-day boundary."},
 'jobs':[],'dropped':hand_dropped,'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

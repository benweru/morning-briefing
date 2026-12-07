import json, os
live=json.load(open('/workspace/job-search-plus/out/remote-live-2026-12-07.json'))
D='2026-12-07'
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
news=json.load(open('/workspace/build/inputs/news-2026-12-07.json'))
FEEDS='/workspace/job-search-plus/state/feeds-2026-12-07.json'
feed_jobs=[]; feed_health={}; extra_cov=[]; extra_jobs=[]; extra_src=[]
if os.path.exists(FEEDS):
    f=json.load(open(FEEDS))
    roles=f if isinstance(f,list) else f.get('roles') or f.get('jobs') or []
    cov=(f.get('coverage') if isinstance(f,dict) else None) or {}
    exec(open('/workspace/build/inputs/feeds_map_2026-12-07.py').read())

def dr_row(url,title,company,loc,reason,code):
    return dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,posted='',salary_as_shown='',experience_asked='',found_via='',verified='',note='')
hand_dropped=[
 dr_row('https://himalayas.app/companies/rz-hr-studio/jobs/video-editor-direct-response-ai-driven-creative','Video Editor | Direct Response & AI-Driven Creative','RZ HR Studio','Worldwide','Video editing for paid ads, not a software or AI engineering role.','stack'),
 dr_row('https://himalayas.app/companies/micro1/jobs/ai-video-evaluator','AI Video Evaluator','micro1','Worldwide','Contract video-evaluation work for a robotics project, not software or ML engineering.','stack'),
 dr_row('https://himalayas.app/companies/turing/jobs/mle-bench-data-analyst','MLE Bench - Data Analyst','Turing','Bangladesh, Brazil, Egypt, Ghana, India, Kenya, Mexico, Nigeria, Pakistan, Turkey','Asks for experienced data analysts on benchmark evaluation projects, not a software or AI engineering role.','stack'),
 dr_row('https://weworkremotely.com/remote-jobs/gitlab-backendengineer-source-code-repository-services-ruby','BackendEngineer, Source Code: Repository Services (Ruby)','GitLab','United Kingdom (GeoLocked on We Work Remotely)','We Work Remotely marks the job GeoLocked to the United Kingdom, so Kenya is not eligible.','location'),
 dr_row('https://weworkremotely.com/remote-jobs/anthropic-research-engineer-machine-learning-rl-velocity','Research Engineer, Machine Learning (RL Velocity)','Anthropic','Remote (posting lists countries; Kenya is not among them)','The posting does not list Kenya, expects staff in an office at least 25% of the time, and asks for large-scale distributed training / ML infrastructure experience.','location'),
 dr_row('https://www.linkedin.com/jobs/view/aerospace-product-support-engineer-at-wipaire-449884011','Aerospace Product Support Engineer','Wipaire','Remote (LinkedIn tag: Kenya)','Aerospace product support, not a software or AI role.','stack'),
 dr_row('https://www.myjobmag.co.ke/job/data-analyst-grade-11-office-of-the-registrar-academic-kenyatta-university','Data Analyst Grade 11: Office of the Registrar (Academic)','Kenyatta University','Nairobi','Asks 8 years of experience and a public-service grade; you have about 1 year.','experience'),
 dr_row('https://wellfound.com/jobs/5242570-founding-ai-engineer-ai-agents','Founding AI Engineer (AI Agents)','BuildG','Remote only; company Nashville; hires remotely Everywhere (working hours must be US Central Time)','Asks 5+ years of engineering experience; you have about 1 year. Also requires US Central working hours as the only job, 6 days or about 50 hours a week, and a 72-hour take-home.','experience'),
]
run={'schema_version':1,'run_date':D,'checked_at':__import__('datetime').datetime.now().astimezone().replace(microsecond=0).isoformat(),
 'sources':{'jobs':list(live['sources'].keys())+extra_src,'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':0,'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh+[x for x in extra_cov if 'name' in x and False],
   'coverage':live['coverage']+[x for x in extra_cov]},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']:,} not target roles and {dr['location']:,} failed Kenya eligibility. Himalayas was read back to 30 November because no briefing ran on 5 to 7 December. The signed-in Wellfound pass was read newest-first to the 7-day boundary, and the 7 fitting job pages were opened in the browser."},
 'jobs':extra_jobs,'dropped':hand_dropped,'news':news}
if feed_jobs:
    run['feed_jobs']=feed_jobs; run['feed_health']=feed_health
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

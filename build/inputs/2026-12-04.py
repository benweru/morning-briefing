import json
live=json.load(open('/workspace/job-search-plus/out/remote-live-2026-12-04.json'))
D='2026-12-04'
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
sh.append({'name':'Wellfound (signed-in browser, remote worldwide, 0-5 years)','ok':True,'pulled':222,'fresh':41,'kept':6,'error':'222 of 651 results read (saved search, most recent first, read back to posts two weeks old); the rest are older'})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':150,'fresh':11,'kept':6,'error':None})
news=json.load(open('/workspace/build/inputs/news-2026-12-04.json'))
def fj(t,c,u,p,fn,src='MyJobMag personalised',loc='Nairobi',dl='Not shown'):
    return dict(title=t,company=c,location=loc,source=src,url=u,posted=p,salary_as_shown='Not shown',deadline=dl,employer_deadline=dl,fit_note=fn)
M='https://www.myjobmag.co.ke/job/'
feed_jobs=[
 fj('Associate AI & Cloud Technical Architect','NTT Ltd',M+'associate-ai-and-cloud-technical-architect-ntt-ltd','2026-12-02','AI and cloud technical role.'),
 fj('Junior AI Product Development Specialist','KiliMax Software',M+'junior-ai-product-development-specialist-kilimax-software','2026-11-19','Junior AI product role, 0-3 years.'),
 fj('Junior Developer','Mezza Kenya',M+'junior-developer-mezza-kenya','2026-11-06','Junior developer role.'),
 fj('Associate Programmer - Graduate Training Programme','Tamu Group',M+'associate-programmer-graduate-training-programme-tamu-group','2026-11-13','Graduate programmer role, 0-2 years.'),
 fj('ICT Officer II, Software Development','Digital Health Agency (DHA)',M+'ict-officer-ii-software-development-digital-health-agency-dha','2026-11-11','Software development ICT officer role.'),
 fj('Application Support Engineer','Network International',M+'application-support-engineer-network-international-2','2026-11-26','Application support engineering role.'),
]
feed_health={'MyJobMag personalised':{'pulled':150,'pulled_is_approximate':True,'kept':6,'signed_in':True,'error':None}}
run={'schema_version':1,'run_date':D,'checked_at':'2026-12-04T08:30:00+03:00',
 'sources':{'jobs':list(live['sources'].keys())+['MyJobMag personalised (signed-in browser)','Wellfound (signed-in browser)','Fuzu (public IT category)'],'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':0,'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh,
   'coverage':live['coverage']+[
     {'source':'Wellfound (browser)','read':222,'total':651,'unit':'results','complete':False,'note':'Most recent first back to two weeks; older rows not read'},
     {'source':'MyJobMag personalised (browser)','read':6,'total':6,'unit':'pages','complete':True,'note':'Feed ends at page 6'},
     {'source':'Fuzu (browser)','read':10,'total':10,'unit':'pages','complete':True,'note':'IT category, 99 jobs; the script also read the public category'}]},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']} not target roles and {dr['location']} failed Kenya eligibility. The signed-in browser pass covered MyJobMag personalised, Fuzu and Wellfound."},
 'jobs':[],'dropped':[],'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

import json
live=json.load(open('/workspace/job-search-plus/out/remote-live-2026-12-03.json'))
D='2026-12-03'
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
sh.append({'name':'Wellfound (signed-in browser, remote worldwide, 0-5 years)','ok':True,'pulled':204,'fresh':60,'kept':0,'error':'about 204 of 635 results read (today back to one week ago, newest first); the rest are older; no new role could be verified with a company name'})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':546,'fresh':40,'kept':3,'error':'22 pages read; the feed runs past 200 pages and carries every MyJobMag Kenya listing, so no last page was reached'})
news=json.load(open('/workspace/build/inputs/news-2026-12-03.json'))
def fj(t,c,u,p,fn,dl='Not shown'):
    return dict(title=t,company=c,location='Nairobi',source='MyJobMag personalised',url=u,posted=p,salary_as_shown='Not shown',deadline=dl,employer_deadline=dl,fit_note=fn)
feed_jobs=[
 fj('AI & Automation Engineer','BURN','https://www.myjobmag.co.ke/job/ai-and-automation-engineer-burn','2026-12-01','Python, SQL, APIs and agentic automation role; asks 3 years.'),
 fj('Junior Software Developer','Bridge Talent Management','https://www.myjobmag.co.ke/job/junior-software-developer-bridge-talent','2026-11-10','React, Next.js and Laravel junior developer role.'),
 fj('AI Automation & Operations Optimisation Specialist','Talent Match Africa','https://www.myjobmag.co.ke/job/ai-automation-and-operations-optimisation-specialist-talent-match-africa','2026-11-25','AI and workflow automation role.'),
]
feed_health={'MyJobMag personalised':{'pulled':546,'pulled_is_approximate':False,'kept':3,'signed_in':True,'error':'22 pages read; the feed runs past 200 pages (every MyJobMag Kenya listing), so the last page was not reached'}}
run={'schema_version':1,'run_date':D,'checked_at':'2026-12-03T08:00:00+03:00',
 'sources':{'jobs':list(live['sources'].keys())+['MyJobMag personalised (signed-in browser)','Wellfound (signed-in browser)'],'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':0,'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh,
   'coverage':live['coverage']+[
     {'source':'Wellfound (browser)','read':204,'total':635,'unit':'results','complete':False,'note':'Newest first back to one week ago; older rows not read'},
     {'source':'MyJobMag personalised (browser)','read':22,'total':200,'unit':'pages','complete':False,'note':'Feed has 200+ pages of every Kenya listing; total is a lower bound'}]},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']} not target roles and {dr['location']} failed Kenya eligibility. The signed-in browser pass covered MyJobMag personalised and Wellfound.",'notes':'No new fitting micro1 role today.'},
 'jobs':[],'dropped':[],'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

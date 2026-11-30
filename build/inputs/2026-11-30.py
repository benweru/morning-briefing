import json
live = json.load(open('/workspace/job-search-plus/out/remote-live-2026-11-30.json'))
D='2026-11-30'
dr=live['dropped']
final_kept={'Himalayas':0}
sh=[]
for name,s in live['sources'].items():
    sh.append({'name':name,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')})
sh.append({'name':'Wellfound (signed-in browser pass)','ok':True,'pulled':38,'fresh':2,'kept':2,'error':'Cloudflare check on /jobs cleared; read page 1 of 55 of the remote software engineer list'})
sh.append({'name':'Fuzu (signed-in browser pass)','ok':True,'pulled':30,'fresh':9,'kept':9,'error':'About 692 listings; read about 30 titles from keyword searches'})
sh.append({'name':'MyJobMag personalised feed (signed-in browser pass)','ok':True,'pulled':25,'fresh':1,'kept':1,'error':'Read page 1 of 5'})
D2='2026-11-30'
WF='Wellfound browser pass (signed in, 30 Nov)'
jobs=[
 dict(rank=1,tier='stretch',url='https://wellfound.com/jobs/5137127-software-engineer',title='Software Engineer',company='Grist',location_as_stated='Remote only, Everywhere (Wellfound)',posted='Wellfound "6 days ago" (about 2026-11-24)',salary_as_shown='$100k-$120k',experience_asked='0 years (Wellfound)',found_via=WF,verified='Wellfound listing read, '+D2+'; posting page not opened',unchecked=True,fit='Open anywhere with no experience requirement; stack not read.',gaps='Stack not checked and posting page not opened; confirm Kenya hiring before applying.'),
 dict(rank=2,tier='stretch',url='https://wellfound.com/jobs/5135205-software-engineer',title='Software Engineer',company='Azodha',location_as_stated='Remote only, Everywhere (Wellfound)',posted='Wellfound "6 days ago" (about 2026-11-24)',salary_as_shown='$60k-$65k, no equity',experience_asked='1 year (Wellfound)',found_via=WF,verified='Wellfound listing read, '+D2+'; posting page not opened',unchecked=True,fit='1 year asked, which matches his experience; healthcare tech.',gaps='Stack not checked and posting page not opened; confirm Kenya hiring before applying.'),
]
def drop(url,title,company,loc,reason,code,posted=None,found='Live search',verified=None):
    d=dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,found_via=found)
    if posted:d['posted']=posted
    d['verified']=verified or 'Opened, '+D2
    return d
dropped=[
 drop('https://himalayas.app/companies/micro1/jobs/forward-deployed-engineer','Forward Deployed Engineer','micro1','Himalayas: open to all countries; posting text: hybrid Greater Washington D.C., 3-4 days onsite','Needs U.S. citizenship and an active TS/SCI clearance, and on-site in Washington D.C.','requirement',posted='2026-11-29',found='Himalayas (live search)',verified='Himalayas posting page fetched, '+D2),
 drop('https://himalayas.app/companies/werq-ai/jobs/fullstack-engineer','Fullstack Engineer','WerQ AI','Himalayas: open to all countries','Posting text is from early 2025 (pre April 2025 launch) and Himalayas dates it 2025-02-27; stale bumped listing.','stale',posted='2025-02-27',found='Himalayas (live search)',verified='Himalayas posting page fetched, '+D2),
 drop('https://himalayas.app/companies/hivex/jobs/backend-developer-nestjs-8881375120','Backend Developer (NestJS)','Hivex','Himalayas: open to all countries','Posted 2026-10-11, outside the 7-day window.','stale',posted='2026-10-11',found='Himalayas (live search)',verified='Himalayas posting page fetched, '+D2),
]
news=json.load(open('/workspace/build/inputs/news-2026-11-30.json'))
def fj(title,company,loc,source,url,posted,fit,deadline=None):
    d=dict(title=title,company=company,location=loc,source=source,url=url,posted=posted,salary_as_shown='Not shown',fit_note=fit,already_applied=False)
    if deadline:d['deadline']=deadline
    return d
F='https://www.fuzu.com/kenya/jobs/'
feed_jobs=[
 fj('Application Support Engineer','Network International','Nairobi','MyJobMag personalised','https://www.myjobmag.co.ke/job/application-support-engineer-network-international-2','2026-11-26','Support role using SQL, Python and Linux with on-call shifts; asks for banking/payments/card-systems experience, so a weak fit.'),
 fj('Python Software Engineer, Commercial Systems','Canonical','Remote, open to Kenya','Fuzu',F+'python-software-engineer-commercial-systems-canonical-00415b91','2026-11-29','Python engineering role; posting not checked on Canonical\'s own site.','2026-12-06'),
 fj('Python and Kubernetes Software Engineer - Data, Workflows, AI/ML & Analytics','Canonical','Remote, open to Kenya','Fuzu',F+'python-and-kubernetes-software-engineer-data-workflows-ai-ml-analytics-canonical','2026-11-29','Python plus AI/ML data workflows; posting not checked on Canonical\'s own site.','2026-12-06'),
 fj('Python Engineer','Canonical','Remote, open to Kenya','Fuzu',F+'python-engineer-canonical-9c3507fd','2026-11-29','Python role; posting not checked on Canonical\'s own site.','2026-12-06'),
 fj('Junior Ubuntu Software Engineer','Canonical','Remote, open to Kenya','Fuzu',F+'junior-ubuntu-software-engineer-canonical-bf023d25','2026-11-28','Junior-level software engineer; posting not checked on Canonical\'s own site.','2026-12-05'),
 fj('Cloud Field Engineer','Canonical','Remote, open to Kenya','Fuzu',F+'cloud-field-engineer-canonical-92365974','2026-11-26','Customer-facing solutions-type engineering role; posting not checked on Canonical\'s own site.','2026-12-03'),
 fj('MLOps Field Engineer','Canonical','Remote, open to Kenya','Fuzu',F+'mlops-field-engineer-canonical-e90c2ade','Not shown','Customer-facing AI/ML engineering role; posted date and deadline not captured.'),
]
feed_health={
 'MyJobMag personalised':{'pulled':25,'pulled_is_approximate':False,'kept':1,'signed_in':True,'error':'Read page 1 of 5 only.'},
 'Fuzu':{'pulled':30,'pulled_is_approximate':True,'kept':6,'signed_in':True,'error':'About 692 listings; keyword searches show 10 per query, about 30 titles read.'},
}
run={'schema_version':1,'run_date':D,'checked_at':'2026-11-30T08:15:00+03:00',
 'sources':{'jobs':list(live['sources'].keys())+['Fuzu (signed-in browser pass)','MyJobMag personalised feed (signed-in browser pass)','Wellfound (signed-in browser pass)','MyJobMag and LinkedIn (via Local Search Bot)'],
  'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':0,'generated_by':'job-search-plus/live/remote_live.py','sources':sh},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts of listings over 30 days old, {dr['senior_or_excluded']} were senior or excluded titles, {dr['not_target_role']} were not target roles, {dr['location']} failed Kenya eligibility, {dr['applied']} were already applied to and {dr['duplicate']} were duplicates. Jobgether returned 567 roles and 178 fresh, none kept. micro1 returned 67 roles and 9 fresh; the micro1 Forward Deployed Engineer on Himalayas needs U.S. citizenship and TS/SCI clearance, so it was dropped. Browser passes (signed in, 30 Nov): Wellfound hit a Cloudflare check on /jobs that cleared, page 1 of the remote software engineer list read (2 kept, not opened); Fuzu keyword searches read about 30 titles (Canonical remote roles open to Kenya); MyJobMag personalised page 1 of 5 read (1 weak fit). Wellfound, Fuzu and MyJobMag pass was not exhaustive."},
 'jobs':jobs,'dropped':dropped,'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

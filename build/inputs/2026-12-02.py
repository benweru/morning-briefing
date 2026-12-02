# 2026-12-02 morning run.
import json
live = json.load(open('/workspace/job-search-plus/out/remote-live-2026-12-02.json'))
D='2026-12-02'
dr=live['dropped']
sh=[]
for name,s in live['sources'].items():
    sh.append({'name':name,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')})
sh.append({'name':'Wellfound (signed-in browser, remote worldwide, 0-5 years)','ok':True,'pulled':258,'fresh':60,'kept':2,'error':'258 of 623 filtered results read (about the last 7 days); Wellfound has no 7-day filter and orders loosely by date'})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':350,'fresh':8,'kept':0,'error':'Page count could not be confirmed: one pass read 6 pages of a feed with no clear last page, a second saw one page of 18 jobs; every fitting role is already applied to'})
HC='Hand-checked 2 Dec'
V=lambda s: s+', '+D
jobs=[
 dict(rank=1,tier='stretch',hand_checked=HC,url='https://wellfound.com/jobs/5154538-software-engineer',title='Software Engineer',company='Cleanview',
      location_as_stated='Remote worldwide; needs overlap with 10am-5pm MST for calls (Wellfound)',
      posted='2026-12-02',salary_as_shown='$80-120k (Wellfound)',experience_asked='Not read in detail on Wellfound',
      employer_deadline='Not shown',found_via='Wellfound (signed-in browser)',verified=V('Wellfound page opened in the browser'),
      fit='Open to worldwide candidates and a general software engineer title, matching his full-stack Python and React work at Kwara.',
      gaps='Wants overlap with US Mountain time (6pm to 3am Nairobi), which is a hard working-hours stretch; the stack and years asked were not read in full.'),
 dict(rank=2,tier='stretch',hand_checked=HC,url='https://wellfound.com/jobs/5086091-full-stack-developer-react-next-js-c-net',title='Full Stack Developer (React/Next.js + C#/.NET)',company='Veilky',
      location_as_stated='Remote only, no time zone stated (Wellfound)',
      posted='2026-12-01',salary_as_shown='Not shown',experience_asked='Not read in detail on Wellfound',
      employer_deadline='Not shown',found_via='Wellfound (signed-in browser)',verified=V('Wellfound page opened in the browser'),
      fit='React and Next.js front end matches his React/TypeScript work.',
      gaps='Needs C#/.NET on the back end, which is not on his CV (he works in Python and FastAPI); Kenya eligibility is not stated.'),
]
def drop(url,title,company,loc,reason,code,posted=None,found='Wellfound (signed-in browser)'):
    d=dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,found_via=found)
    if posted:d['posted']=posted
    d['verified']=V('Opened in the browser')
    return d
dropped=[
 drop('https://wellfound.com/jobs/5153860-software-engineer','Software Engineer','Caspor AI','100% remote; overlap with US Eastern Time','Needs overlap with US Eastern hours and the posting was only read on Wellfound.','location'),
 drop('https://wellfound.com/jobs/5143305-founding-ai-engineer-rl-environments-evals','Founding AI Engineer (RL Environments & Evals)','Projection Labs','Not stated','Founding-level role asking 2+ years.','experience'),
 drop('https://wellfound.com/jobs/5156252-integration-developer-cemi','Integration Developer (CEMI)','Johns Hopkins Carey Net Impact','Ithaca, US listing','Asks 2-4 years and is tied to a US location.','location'),
 drop('https://wellfound.com/jobs/5137598-ai-automation-specialist','AI Automation Specialist','WebIndiaInc','Dubai, India and US; Eastern time 8am-5pm ET','Eastern-time hours.','location'),
 drop('https://wellfound.com/jobs/5137371-junior-python-developer','Junior Python Developer','Redshot Labs','Central Time 9am-5pm CT','Contract role on Central Time hours.','location'),
 drop('https://wellfound.com/jobs/5137182-ai-implementation-intern-remote-india-ist','AI Implementation Intern','A3 Tech India','India-based, IST hours','Needs India-based IST hours and a current student or recent graduate.','location'),
 drop('https://wellfound.com/jobs/5137619-founding-engineer-contract-part-time-ai-products-for-real-estate','Founding Engineer (contract, part-time)','Produktively','Dubai and London','Part-time contract at about $15/hr.','other'),
 drop('https://wellfound.com/jobs/5144879-lead-ai-engineer-full-stack','Lead AI Engineer (Full-Stack)','Platinumlist','Dubai','Lead title asking 3+ years.','experience'),
 drop('https://wellfound.com/jobs/5138116-software-engineer','Software Engineer','GC works','Miami','Asks 3+ years.','experience'),
 drop('https://wellfound.com/jobs/5138075-net-core-backend-developer-social-impact-startup-volunteer-clone','Part-Time .NET Core Backend Developer','LifeBonder','CET 9am-4pm','Part-time, equity only, 3+ years, .NET.','experience'),
 drop('https://wellfound.com/jobs/5153760-backend-devops-engineer','Backend + DevOps Engineer','Azodha','Pune with remote option; 4-hour overlap with US Eastern','Backend plus DevOps with US overlap.','location'),
]
news=json.load(open('/workspace/build/inputs/news-2026-12-02.json'))
feed_jobs=[
 dict(title='Junior AI Product Development Specialist',company='KiliMax Software',location='Nairobi',source='MyJobMag personalised',url='https://www.myjobmag.co.ke/job/junior-ai-product-development-specialist-kilimax-software',posted='2026-11-19',salary_as_shown='Not shown',deadline='Not shown',employer_deadline='Not shown',fit_note='Junior AI product role in Nairobi.',already_applied=True),
 dict(title='Junior Developer',company='Mezza Kenya',location='Nairobi',source='MyJobMag personalised',url='https://www.myjobmag.co.ke/job/junior-developer-mezza-kenya',posted='2026-11-06',salary_as_shown='Not shown',deadline='Not shown',employer_deadline='Not shown',fit_note='JavaScript, TypeScript and SQL junior developer role.',already_applied=True),
 dict(title='AI Engineers',company='Craft Silicon',location='Nairobi',source='MyJobMag personalised',url='https://www.myjobmag.co.ke/job/ai-engineers-craft-silicon',posted='2026-11-03',salary_as_shown='Not shown',deadline='Not shown',employer_deadline='Not shown',fit_note='RAG, LLM and agents role.',already_applied=True),
 dict(title='Software Developer Intern',company='Softclans Technologies Limited',location='Nairobi',source='MyJobMag personalised',url='https://www.myjobmag.co.ke/job/software-developer-intern-softclans-technologies-limited-8',posted='2026-11-25',salary_as_shown='Not shown',deadline='2026-12-09',employer_deadline='2026-12-09',fit_note='Full-time developer role for graduates.',already_applied=True),
]
feed_health={
 'MyJobMag personalised':{'pulled':350,'pulled_is_approximate':True,'kept':4,'signed_in':True,'error':'Page count could not be confirmed (one pass read 6 pages, another saw 18 jobs on one page); all fitting roles are already applied to'},
}
run={'schema_version':1,'run_date':D,'checked_at':'2026-12-02T08:30:00+03:00',
 'sources':{'jobs':list(live['sources'].keys())+['MyJobMag personalised (signed-in browser)','Wellfound (signed-in browser)'],
  'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':len(jobs),'generated_by':'job-search-plus/live/remote_live.py + browser pass + hand checks','sources':sh,
   'coverage':live['coverage']+[
     {'source':'Wellfound (browser)','read':258,'total':623,'unit':'results','complete':False,'note':'Read about the last 7 days; later results are older'},
     {'source':'MyJobMag personalised (browser)','read':1,'total':1,'unit':'pages','complete':False,'note':'Page count could not be confirmed; feed shows no last page'}]},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']} not target roles and {dr['location']} failed Kenya eligibility. The signed-in browser pass covered MyJobMag personalised and Wellfound. Two Wellfound roles passed hand checks.",
  'notes':'No new fitting micro1 role today.'},
 'jobs':jobs,'dropped':dropped,'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

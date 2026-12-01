# 2026-12-01 morning run. Remote shortlist hand-checked on employer/board pages; browser pass (Fuzu, MyJobMag personalised, Wellfound) by signed-in box browser.
import json
live = json.load(open('/workspace/job-search-plus/out/remote-live-2026-12-01.json'))
D='2026-12-01'
dr=live['dropped']
sh=[]
for name,s in live['sources'].items():
    sh.append({'name':name,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')})
sh.append({'name':'Fuzu (signed-in browser, keyword search software/developer/AI)','ok':True,'pulled':30,'fresh':12,'kept':1,'error':'Keyword searches only (10 per search); the IT category and recommended filters did not load from the URL. Recommended list (605) showed nothing relevant.'})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':75,'fresh':7,'kept':1,'error':'Pages 1-3 read; page 3 only reached 13 Nov so pages 4-5 were not read'})
sh.append({'name':'Wellfound (signed-in browser, saved remote-worldwide search)','ok':True,'pulled':70,'fresh':30,'kept':0,'error':'First ~70 of 892 results read; none fit after review (founding, lead, part-time, unpaid or intern roles)'})
HC='Hand-checked 1 Dec'
V=lambda s: s+', '+D
jobs=[
 dict(rank=1,tier='top',hand_checked=HC,url='https://job-boards.greenhouse.io/canonical/jobs/6707669',title='Junior Ubuntu Software Engineer',company='Canonical',
      location_as_stated='Home based - Worldwide (Greenhouse); Fuzu: "Remote, open to applicants in Kenya"',
      posted='Always-open Greenhouse req (first published 2025-11-07, updated 2026-08-05); relisted on Fuzu 2026-11-28',
      salary_as_shown='Not shown',experience_asked='Junior role; experience with Rust, Go, Python, Flutter or C/C++, a CS or STEM degree (or a compelling alternative path), travel twice a year for events up to two weeks',
      employer_deadline='Not shown (Fuzu says apply by 2026-12-05)',
      found_via='Fuzu (signed-in browser), then Canonical Greenhouse board API',verified=V('Open on Canonical Greenhouse board API; Fuzu page read'),
      fit='Explicitly junior and worldwide, with Python named in the stack, and his CS degree and early-career profile match the ask.',
      gaps='Open-source and Linux packaging work he has not shown; Canonical rejected his Graduate SWE application in October (a different role), and Fuzu closes 5 Dec.'),
 dict(rank=2,tier='stretch',hand_checked=HC,url='https://himalayas.app/companies/circuscompany/jobs/ai-orchestrator-ai-product-builder',title='AI Orchestrator (AI Product Builder)',company='circuscompany',
      location_as_stated='Open to candidates from all countries (Himalayas); work location negotiable',
      posted='2026-11-30 (Himalayas); apply before 2026-12-30',
      salary_as_shown='$37K-$112K per year (Himalayas); compensation negotiable',experience_asked='Mid-level per Himalayas; lead a team of AI agents across planning, design, marketing and development; send a resume, proof of skills and an AI project',
      employer_deadline='2026-12-30',
      found_via='live search (Himalayas)',verified=V('Himalayas page read, which links the employer posting; applications by email only to hello@cscom.io'),
      fit='AI agent orchestration and building AI products, which lines up with his agentic workflow engine and automation work.',
      gaps='1-year freelance contract (permanent negotiable), not a salaried job; needs an AI project submission and email application, and the scope covers design and marketing too.'),
]
def drop(url,title,company,loc,reason,code,posted=None,found='live search',verified=None):
    d=dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,found_via=found)
    if posted:d['posted']=posted
    d['verified']=verified or V('Opened')
    return d
dropped=[
 drop('https://www.linkedin.com/jobs/view/ai-automation-engineer-at-burn-4496367550','AI & Automation Engineer','BURN','Nairobi, Kenya','Skills and experience section asks for at least 3 years; he has about 1 year.','experience',posted='2026-11-30',found='local jobs file / live search (LinkedIn)',verified=V('LinkedIn posting read')),
 drop('https://himalayas.app/companies/micro1/jobs/forward-deployed-engineer','Forward Deployed Engineer','micro1','Himalayas: all countries; hybrid in Greater Washington, D.C.','Needs US citizenship and an active TS/SCI clearance.','requirement',posted='2026-11-29'),
 drop('https://jobs.micro1.ai/post/49f8dcd8-ebf2-4608-a9c3-0b63b20e3df5','Simulation Engineer, Physics Calibration & Sim-to-Real Validation','micro1','Remote (global)','Robotics physics-simulation specialist role, off his Python/web/LLM profile (new on micro1 today; title and live-search filter only, posting is a script-loaded page).','stack',posted='2026-11-30',found='live search (micro1)',verified=V('micro1 listing returned by live search; page loads by script')),
 drop('https://jobs.micro1.ai/post/53b35cc0-377e-4c11-b23f-289b0cf02a72','Engineering Education Practitioner - Learning & Assessment Specialist','micro1','Remote (global)','Education and assessment expert role, not software engineering.','stack',posted='2026-11-25',found='live search (micro1)',verified=V('micro1 listing returned by live search; page loads by script')),
 drop('https://www.fuzu.com/kenya/jobs/python-software-engineer-commercial-systems-canonical-00415b91','Python Software Engineer, Commercial Systems','Canonical','Remote, open to applicants in Kenya (Fuzu)','Already surfaced on 30 Nov; still open on Fuzu until 6 Dec, not a new role.','stale',posted='2026-11-29',found='Fuzu (signed-in browser)'),
 drop('https://www.fuzu.com/kenya/jobs/junior-software-developer-adrian-group','Junior Software Developer','Adrian Group (RIANA Group)','Nairobi, on-site','RIANA Group, which he dropped on 30 Nov; role is on-site Laravel, React and C#.','other',posted='2026-11-30',found='Fuzu (signed-in browser)'),
 drop('https://www.fuzu.com/kenya/jobs/python-and-kubernetes-software-engineer-data-workflows-ai-ml-analytics-canonical','Python and Kubernetes Software Engineer, Data, Workflows, AI/ML & Analytics','Canonical','Remote, Kenya (Fuzu)','Kubernetes-heavy senior-leaning data platform role.','experience',posted='2026-11-29',found='Fuzu (signed-in browser)',verified=V('Fuzu listing read in the browser pass')),
 drop('https://www.fuzu.com/kenya/jobs/juju-software-engineer-go-canonical-2ac71b3d','Juju Software Engineer (Go)','Canonical','Remote, Kenya (Fuzu)','Go is not on his CV.','stack',posted='2026-11-28',found='Fuzu (signed-in browser)',verified=V('Fuzu listing read in the browser pass')),
 drop('https://himalayas.app/companies/canonical/jobs/software-engineer-python-container-images','Software Engineer - Python - Container Images','Canonical','Home based - EMEA, Americas, APAC','Asks for container-based DevOps depth and seniority; always-open req (published 2024-08-30).','experience',posted='2026-11-30'),
 drop('https://himalayas.app/companies/rise-data-labs/jobs/ai-training-specialist-python-typescript-engineer','AI Training Specialist - Python/Typescript Engineer','Rise Data Labs','Open to all countries','Contract data annotation and model evaluation work, not an engineering role.','other',posted='2026-11-30'),
 drop('https://himalayas.app/companies/rise-data-labs/jobs/ai-training-specialist-python-developer','AI Training Specialist - Python Developer','Rise Data Labs','Worldwide','Contract data annotation work, not an engineering role.','other',posted='2026-11-30',verified=V('Same employer and role family as the Python/Typescript posting, opened')),
 drop('https://himalayas.app/companies/rise-data-labs/jobs/ai-training-python-coding-specialist','AI Training Python Coding Specialist','Rise Data Labs','Worldwide','Contract data annotation work, not an engineering role.','other',posted='2026-11-30',verified=V('Same employer and role family as the Python/Typescript posting, opened')),
 drop('https://wellfound.com/jobs/5147895-software-developer-technical-problem-solving-clone','Software Developer - Technical Problem Solving','CloakHQ','Remote, worldwide','Browser-automation anti-detection work; read only in the browser results list, not verified further.','other',posted='2026-11-30',found='Wellfound (signed-in browser)',verified=V('Seen in Wellfound results')),
 drop('https://wellfound.com/jobs/5145466-founding-ai-engineer-teach-the-network-to-act','Founding AI Engineer','iAM','Remote, worldwide','Founding-level role, equity 1-2%; too senior.','experience',posted='2026-11-30',found='Wellfound (signed-in browser)',verified=V('Seen in Wellfound results')),
 drop('https://wellfound.com/jobs/5145459-lead-full-stack-engineer-advanced-ai','Lead Full-Stack Engineer - Advanced AI','AppGenie','Remote, worldwide','Lead title.','experience',posted='2026-11-29',found='Wellfound (signed-in browser)',verified=V('Seen in Wellfound results')),
 drop('https://wellfound.com/jobs/3349941-startup-full-stack-engineer-founding-member','Startup - Full Stack Engineer (Founding Member)','Metry AI','Several countries','Founding-member role, equity only (0.2-0.5%), no salary shown.','other',posted='2026-11-30',found='Wellfound (signed-in browser)',verified=V('Seen in Wellfound results')),
]
news=json.load(open('/workspace/build/inputs/news-2026-12-01.json'))
feed_jobs=[
 dict(title='AI Automation & Operations Optimisation Specialist',company='Talent Match Africa',location='Nairobi',source='MyJobMag personalised',url='https://www.myjobmag.co.ke/job/ai-automation-and-operations-optimisation-specialist-talent-match-africa',posted='2026-11-25',salary_as_shown='Not shown',deadline='Not shown',fit_note='Maps workflows and builds AI and automation (Claude-based tooling, CRM and reporting) for an Australian lift company; full time in Nairobi, apply through a HubSpot form. Closing date not shown.',already_applied=False),
]
feed_health={
 'Fuzu':{'pulled':30,'pulled_is_approximate':True,'kept':1,'signed_in':True,'error':'Keyword searches (software, developer, AI), 10 listings each. One Canonical role moved to the main list after checking Greenhouse.'},
 'MyJobMag personalised':{'pulled':75,'pulled_is_approximate':True,'kept':1,'signed_in':True,'error':'Pages 1-3 read; pages 4-5 not read. The one fitting fresh role is already in the applied log.'},
}
run={'schema_version':1,'run_date':D,'checked_at':'2026-12-01T08:15:00+03:00',
 'sources':{'jobs':list(live['sources'].keys())+['Fuzu (signed-in browser)','MyJobMag personalised (signed-in browser)','Wellfound (signed-in browser)','Canonical Greenhouse'],
  'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':len(jobs),'generated_by':'job-search-plus/live/remote_live.py + browser pass + hand checks','sources':sh},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']} not target roles and {dr['location']} failed Kenya eligibility. The signed-in browser pass covered Fuzu, MyJobMag personalised and Wellfound. Two roles passed hand checks.",
  'notes':'No new fitting micro1 role today: the two micro1 listings were a robotics simulation role and an education-assessment role.'},
 'jobs':jobs,'dropped':dropped,'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

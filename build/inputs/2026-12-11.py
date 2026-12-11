import json, os, datetime as dt
D='2026-12-11'
live=json.load(open('/workspace/job-search-plus/out/remote-live-'+D+'.json'))
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
bp=json.load(open('/workspace/job-search-plus/state/browser-pass-'+D+'.json'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
sh.append({'name':'Wellfound (signed-in browser, remote everywhere, 0-5 years)','ok':True,'pulled':wf['results_read'],'fresh':14,'kept':0,'error':None})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':mj['total_listings'],'fresh':mj['total_listings'],'kept':5,'error':None})
news=json.load(open('/workspace/build/inputs/news-'+D+'.json'))
M='https://www.myjobmag.co.ke/job/'
def fj(t,c,slug,p,dl,fn):
    return dict(title=t,company=c,location='Nairobi',source='MyJobMag personalised',url=M+slug,posted=p,salary_as_shown='Not shown',deadline=dl,employer_deadline=dl,fit_note=fn,already_applied=False)
feed_jobs=[
 fj('Frontend Developer Intern','Britam','frontend-developer-intern-britam','2026-12-10','Not shown','React.js UIs with REST/GraphQL APIs; open to final-year students or graduates within the last 24 months.'),
 fj('Data Scientist Intern','Britam','data-scientist-intern-britam-1','2026-12-10','Not shown','Python or R and SQL, EDA, models and Power BI on Microsoft Fabric; open to recent graduates.'),
 fj('Backend Developer Intern','Britam','backend-developer-intern-britam','2026-12-10','Not shown','APIs in Spring Boot and Go; asks C#/.NET, Node/TypeScript, Kafka, PostgreSQL and Docker/K8s.'),
 fj('Business Analyst Intern','Britam','business-analyst-intern-britam-1','2026-12-10','Not shown','Requirements, use cases, test cases and UAT for the Digital team; open to recent graduates.'),
 fj('IT Support & Systems Intern','Kuza Asset Management','it-support-and-systems-intern-kuza-asset-management','2026-12-09','2026-12-11','IT support, PostgreSQL admin, Google Workspace and AI/automation prototypes; apply by email by 11 December.'),
]
feed_health={'MyJobMag personalised':{'pulled':mj['total_listings'],'pulled_is_approximate':False,'kept':len(feed_jobs),'signed_in':mj['signed_in'],'error':None}}
extra_cov=[
 {'source':'MyJobMag personalised (browser)','read':mj['pages_read'],'total':mj['pages_total'],'unit':'pages','complete':mj['pages_read']==mj['pages_total'],'note':f"Signed in; {mj['total_listings']} listings on {mj['pages_total']} pages"},
 {'source':'Wellfound (browser)','read':wf['results_read'],'total':wf['results_read'],'unit':'results','complete':True,'note':'Read the whole list to the end ('+str(wf['total_shown'])+' results shown, '+str(wf['results_read'])+' links loaded); every role from the last 2 days opened'},
]
extra_src=['MyJobMag personalised (signed-in browser)','MyJobMag all IT jobs (signed-in browser)','Wellfound (signed-in browser, remote everywhere)']
W='https://wellfound.com/jobs/'
VER='Wellfound posting opened in the signed-in browser on 2026-12-11'
def dr_row(url,title,company,loc,reason,code,posted='',via='Wellfound (signed-in browser pass)',ver=VER):
    return dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,posted=posted,salary_as_shown='',experience_asked='',found_via=via,verified=ver,note='')
hand_dropped=[
 dr_row(W+'5299465-ml-engineer-edge-on-device-slm','ML Engineer (Edge / On-Device SLM)','mymdoc','Lagos; onsite or remote; hires remotely Everywhere','Asks 3-5 years of ML engineering plus C++ and on-device model quantisation; not on your CV.','experience','2026-12-10'),
 dr_row(W+'5137755-founding-frontend-developer-intern-react-js-typescript-unpaid-remote-worldwide-build-a-real-product-from-day-one','Founding Frontend Developer Intern (React.js & TypeScript)','CROSSK - Creator of Whitebrinjal','Remote only; hires remotely Everywhere','Unpaid internship for final-year students or fresh graduates.','other','2026-12-10'),
 dr_row(W+'3630902-python-engineer-ndash-remote-w2','Python Engineer - GenAI Agents & MCP Servers (W2)','SIDRAM TECHNOLOGIES','Remote only; hires remotely in United States','United States only (W2 contract); asks 5+ years.','location','2026-12-10'),
 dr_row(W+'3671328-python-engineer','Python engineer (GenAI Agents & MCP Servers)','SIDRAM TECHNOLOGIES','Remote only; hires remotely in United States','United States only.','location','2026-12-10'),
 dr_row(W+'4623709-software-engineer-ai-data-systems','Software Engineer, AI & Data Systems','HireCare Services','Remote only; hires remotely in United States','United States only; asks 4+ years.','location','2026-12-10'),
 dr_row(W+'4251263-software-engineer','Software Engineer','Brightstar Lottery','Remote in support of the Lakeland, FL facility; no visa sponsorship','Posting ties the role to the Lakeland, Florida facility with no sponsorship, so effectively US-based.','location','2026-12-10'),
 dr_row(W+'5269068-design-engineer-ui-ux-front-end-gandiva-ai-colosseum','Design Engineer (UI/UX + Front-end)','Gilgamesh','Remote only; hires remotely Everywhere','Equity-only pay and asks 5+ years.','experience','2026-12-09'),
 dr_row(W+'5269031-software-developer-team-lead-clone','Senior software Developer','Genova Software Solutions FZCO','Remote only; hires remotely Everywhere; Dubai hours','Senior role asking 5+ years.','experience','2026-12-09'),
 dr_row(W+'5269024-agent7-dev-ai-training-evaluation-intern','AGENT7.DEV - AI Training & Evaluation Intern','agent7','Hyderabad; onsite or remote','For current B.Tech/engineering students only.','requirement','2026-12-09'),
 dr_row(W+'5268930-backend-ai-developer-intern-clone','Frontend Developer Intern','intelgrader','Gurgaon preferred; remote on IST hours considered','Internship with a 5,000 rupee monthly stipend, Gurgaon preferred.','other','2026-12-09'),
 dr_row(W+'5253885-ml-engineer-data-growth-and-experimentation','ML Engineer (Data, Growth and Experimentation)','Viral Patterns','Remote only; hires remotely Everywhere','Asks 4+ years of product analytics and experimentation ML.','experience','2026-12-09'),
 dr_row(W+'5245385-senior-mobile-engineer-react-native','Senior Mobile Engineer (React Native)','Serendy','Remote only; hires remotely Everywhere; CET hours','Senior part-time freelance role asking 5+ years.','experience','2026-12-09'),
 dr_row(M+'solutions-design-analyst-m-f-agl-africa-global-logistics','Solutions Design Analyst M/F','AGL- Africa Global Logistics','Nairobi','Logistics warehouse design with AutoCAD/Visio and WMS specs; not a software role.','stack','2026-12-10','MyJobMag personalised (signed-in browser)','MyJobMag posting opened in the signed-in browser on 2026-12-11'),
]

hand_jobs=[
 dict(rank=1,tier='top',url='https://tensorpass.app/careers/ai-engineer',title='AI Engineer',company='TensorPass',
  location_as_stated='Remote (anywhere); worldwide contractor-style remote, no country limit stated; posted 6 December 2026',
  posted='2026-12-06 (employer page); seen on Himalayas 2026-12-09',salary_as_shown='Not shown',experience_asked='Mid-level; no years stated',
  found_via='Himalayas (live search)',verified='TensorPass careers page opened 2026-12-11; posting open',
  fit='Wants someone who has built a product on language models, knows the OpenAI, Anthropic and Google APIs, ships TypeScript with tests, and has written an MCP server: matches the LLM integrations you built into the n8n loan pipeline at Kwara, the agentic AI work in your capstone, and your TypeScript/Next.js projects. OAuth flows are a nice to have.',
  gaps='Asks for links to a production LLM product and prompt-injection evaluation sets, and the work is TypeScript connectors with streaming and tool calls; your Kwara LLM work was integrations inside an automation pipeline, not provider connectors. No salary is shown.'),
 dict(rank=2,tier='stretch',url='https://tensorpass.app/careers/solutions-engineer',title='Solutions Engineer',company='TensorPass',
  location_as_stated='Remote (anywhere); worldwide remote, no country limit stated; posted 6 December 2026',
  posted='2026-12-06 (employer page); seen on Himalayas 2026-12-09',salary_as_shown='Not shown; equity listed',experience_asked='Mid-level; no years stated',
  found_via='Himalayas (live search)',verified='TensorPass careers page opened 2026-12-11; posting open',
  fit='Delivers AI features on customer sites in JavaScript or TypeScript and uses coding agents daily, with MCP servers or model tools as a nice to have: matches your TypeScript/React projects, the LLM integrations at Kwara, and your daily use of Cursor, Claude Code and GitHub Copilot.',
  gaps='Wants websites built for clients on Shopify, WordPress or a custom stack, plus experience scoping and selling a project to a client; no client web work or sales on your CV. French or Hebrew is a nice to have.'),
 dict(rank=3,tier='stretch',url='https://jobs.micro1.ai/post/7c09cefc-fd08-4ee4-b792-48e3a4753e9c',title='AI/ML Engineer, Internal Platforms',company='micro1',
  location_as_stated='Remote; the posting names no countries, and micro1 hires worldwide except a listed set of countries that does not include Kenya',
  posted='2026-12-10',salary_as_shown='$130,000-$160,000 base on the posting (Himalayas lists $220K-$300K)',experience_asked='Mid-level; no years stated',
  found_via='Himalayas (live search)',verified='micro1 posting opened 2026-12-11; posting open',
  fit='Wants strong Python, FastAPI or similar APIs, and experience building with LLMs and AI APIs, with RAG, tool calling and prompt engineering as preferred: matches your Python APIs at Kwara, FastAPI in the Fintech Wallet Prototype, and the LLM integrations in the n8n loan pipeline.',
  gaps='Asks for agent frameworks such as LangChain, LangGraph or LlamaIndex and cloud platforms (AWS, GCP or Azure); no cloud platform is on your CV. Benefits are US-style (401(k), health premium reimbursement).'),
 dict(rank=4,tier='top',local=True,url='https://www.linkedin.com/jobs/view/ai-business-process-automation-specialist-4499613422',title='AI & Business Process Automation Specialist',
  company='Company not named in posting',location_as_stated='Kenya',posted='2026-12-10',salary_as_shown='Not shown ("competitive compensation")',
  experience_asked='Bachelor degree; recent graduates and early-career candidates encouraged',found_via='LinkedIn (Kenya live search)',
  verified='LinkedIn posting opened 2026-12-11; posting open',hand_checked='Posting checked 11 Dec',employer_deadline='Not shown',
  fit='Wants workflow automation in n8n, Make or Zapier, AI agents for repetitive business tasks, app integrations, and basic Python or JavaScript, and encourages recent graduates with demonstrable AI and automation skills: matches the n8n loan pipeline and LLM integrations you built at Kwara and your Strathmore degree.',
  gaps='The posting does not name the employer (a growing real estate and healthcare business group) or say whether the role is remote or onsite, and gives no pay. You apply by messaging the poster on LinkedIn.'),
]

LI='LinkedIn (Kenya live search)'
LIV='LinkedIn posting opened 2026-12-11'
ARC='Arc.dev (live search)'
HIM='Himalayas (live search)'
live_dropped=[
 dr_row('https://weworkremotely.com/remote-jobs/gitlab-associate-backend-engineer','Associate Backend Engineer','GitLab','WWR RSS said Anywhere in the World; posting says GeoLocked, United Kingdom','United Kingdom only: the posting is marked GeoLocked to the UK, despite the feed calling it worldwide.','location','2026-12-09','We Work Remotely (live search)','We Work Remotely posting opened 2026-12-11'),
 dr_row('https://arc.dev/remote-jobs/details/software-engineer-q61ri5k86x','Software Engineer','Softech Associate','Remote anywhere','Titled Software Engineer but the description is a Technical Interview Support Specialist role (scheduling and interview prep for senior developers); lists 3-5 years.','other','2026-12-11',ARC,'Arc posting opened 2026-12-11'),
 dr_row('https://arc.dev/remote-jobs/j/q5lvex2lpm','Senior Full-Stack Developer (Next.js/TypeScript) - Vehicle Logistics SaaS','Arc listing (company not named on the listing)','Remote worldwide; min. 4 hr overlap with US Eastern Time','Senior freelance role; lists NestJS, which you have not used, and needs a 4-hour overlap with US Eastern Time.','experience','2026-12-09',ARC,'Arc listing read 2026-12-11'),
 dr_row('https://arc.dev/remote-jobs/details/full-stack-web-developer-ww-pt-q55pbv54rg','Full-Stack Web Developer WW-PT','Arc listing (company not named on the posting)','Remote anywhere; part-time freelance, 25 hours a week for 12 weeks','Asks 5+ years of production full-stack experience; a 12-week freelance contract.','experience','2026-12-07',ARC,'Arc posting opened 2026-12-11'),
 dr_row('https://himalayas.app/companies/open-cx/jobs/product-engineer-voice-ai','Product Engineer, Voice AI','Open','Remote; Kenya in the country list','Senior role asking 3+ years, with real-time audio and voice pipeline work.','experience','2026-12-10',HIM,'Read through the Himalayas API 2026-12-11'),
 dr_row('https://jobs.micro1.ai/post/fc08b8a4-7728-4ddd-b6ab-c017d63607d0','Software Engineering Specialist','micro1','Remote, based in United States or Canada','United States or Canada only; the work is rebuilding and documenting PowerPoint slides for AI training.','location','2026-12-10','micro1 (live search)','micro1 posting opened 2026-12-11'),
 dr_row('https://himalayas.app/companies/micro1/jobs/media-programmer-audio-video-graphics-3d','Media Programmer (Audio, Video, Graphics & 3D)','micro1','Worldwide; contractor, 15+ hours a week','AI training work on audio, video, graphics and 3D media, not software engineering.','other','2026-12-11','micro1 (live search)','Read from the live search description 2026-12-11'),
 dr_row('https://himalayas.app/companies/crossover/jobs/ai-driven-learning-analyst-ukrainian-speaking','AI-Driven Learning Analyst - Ukrainian Speaking','Crossover','Worldwide; Ukrainian speakers','Requires Ukrainian.','requirement','2026-12-10',HIM,''),
 dr_row('https://himalayas.app/companies/mdoc/jobs/ml-engineer-edge-on-device-slm','ML Engineer (Edge / On-Device SLM)','mDoc','Worldwide','Same role as the mymdoc posting on Wellfound, dropped above: asks 3-5 years of ML engineering plus C++ and on-device model quantisation.','experience','2026-12-10',HIM,''),
 dr_row('https://www.linkedin.com/jobs/view/irs26391-associate-scientist-agricultural-intelligence-and-geospatial-ai-at-cimmyt-4500603559','IRS26391 - Associate Scientist - Agricultural Intelligence and Geospatial AI','CIMMYT','Nairobi, Nairobi County, Kenya','Requires a PhD in Remote Sensing or Geospatial Science; research role in Earth Observation and geospatial AI.','requirement','2026-12-10',LI,LIV),
 dr_row('https://www.linkedin.com/jobs/view/software-engineer-technology-centre-of-excellence-at-marex-4501064043','Software Engineer | Technology Centre of Excellence','Marex','Nzalae/Nzawa, Kitui County, Kenya','Essential skills are C#, .NET Core, Terraform and AWS; you have not used C#/.NET or Terraform and have no cloud platform on your CV.','stack','2026-12-10',LI,LIV),
 dr_row('https://www.linkedin.com/jobs/view/ai-specialist-at-remote-raven-4499785107','AI Specialist','Remote Raven (for a US electrical contractor)','Remote, Kenya; overlap with US Mountain Time','Asks 3+ years building AI systems or automations in a paid role; pays up to $10 an hour.','experience','2026-12-10',LI,LIV),
 dr_row('https://www.linkedin.com/jobs/view/junior-tech-roles-it-software-qa-data-%E2%80%93-tana-talent-pool-at-tana-4500897174','Junior Tech Roles (IT, Software, QA, Data) - Tana Talent Pool','Tana','Kenya; remote fellowship pool','Talent pool, not a specific job; the same Tana Talent Pool was shown in the 27 October briefing.','other','2026-12-10',LI,LIV),
]
TP='https://tensorpass.app/careers'
for slug,t,why,code in [
 ('platform-engineer','Platform Engineer','Asks for TypeScript on Node.js, Stripe billing and metering, and running hosting; no Node.js or payments platform on your CV.','stack'),
 ('security-engineer','Security Engineer','Asks applied cryptography, pen testing and threat modelling as the core of the role.','requirement'),
 ('release-and-quality-engineer','Release and Quality Engineer','Asks for releases to at least two app stores and signed CI pipelines.','experience'),
 ('sdk-engineer','SDK Engineer','Asks for published TypeScript and React libraries that other developers use, and a public API kept stable across releases.','experience'),
 ('partner-engineer-certified-integrators','Partner Engineer, Certified Integrators','Recruits, trains and certifies freelance developers and agencies; partner and developer-relations role.','requirement')]:
    live_dropped.append(dr_row(TP+'/'+slug,t,'TensorPass','Remote (anywhere)','Same TensorPass hiring batch posted 6 December. '+why,code,'2026-12-06',HIM,'TensorPass careers listing read 2026-12-11'))

live_dropped += [
 dr_row('https://www.brightermonday.co.ke/listings/data-science-amp-ai-engineer-job-dtb-9k9k7n','Data Science & AI Engineer Job DTB','Corporate Staffing Services (for Diamond Trust Bank)','Kenya','Same role as Data Science & AI Engineer at Diamond Trust Bank (DTB), shown in the 2 December briefing; the Fuzu copy of this posting closed on 10 December.','stale','2026-12-11','BrighterMonday (render.py collectors)','Posting page opened 2026-12-11'),
 dr_row('https://www.fuzu.com/kenya/jobs/data-science-amp-ai-engineer-job-dtb-corporate-staffing-services','Data Science & AI Engineer Job DTB at Corporate Staffing Services | Fuzu','Corporate Staffing Services (for Diamond Trust Bank)','Nairobi, Kenya','Fuzu copy of the DTB Data Science & AI Engineer role shown in the 2 December briefing; closed on 10 December.','closed','2026-12-10','Fuzu (Kenya live search)','Posting page opened 2026-12-11'),
 dr_row('https://www.myjobmag.co.ke/job/area-trade-developer-across-kenya-greenlight-planet-1','Area Trade Developer, Across Kenya','Sun King (Formerly Greenlight Planet)','Nairobi','Field sales role: recruiting and coaching retail partners and meeting phone sales targets; not a software, AI or data role.','other','2026-12-10','MyJobMag (Kenya live search)','MyJobMag posting opened 2026-12-11'),
 dr_row('https://www.myjobmag.co.ke/job/application-support-analyst-absa-bank-limited-2','Application Support Analyst','Absa Bank Limited','Kenya','Same role as Application Support Analyst at Absa Group on LinkedIn, dropped in the 9 December briefing.','other','','MyJobMag (Kenya live search)','Posting page opened 2026-12-11'),
]
for c in live['coverage']:
  if not c['complete'] and c['source'].startswith('LinkedIn'):
   c['note']='LinkedIn rate limits (HTTP 429) stopped one remote-in-Kenya search before its last page'
run={'schema_version':1,'run_date':D,'checked_at':dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
 'sources':{'jobs':list(live['sources'].keys())+extra_src,'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':len(hand_jobs),'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh,
   'coverage':live['coverage']+extra_cov},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']} senior or excluded titles, {dr['not_target_role']:,} not target roles and {dr['location']} failed Kenya eligibility. The signed-in browser pass read the MyJobMag personalised feed to its last page and the whole Wellfound list."},
  'jobs':hand_jobs,'dropped':hand_dropped+live_dropped,'news':news,'feed_jobs':feed_jobs,'feed_health':feed_health}
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok')

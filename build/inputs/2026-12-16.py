import json, os, datetime as dt
D='2026-12-16'
live=json.load(open('/workspace/job-search-plus/out/remote-live-'+D+'.json'))
dr=live['dropped']
sh=[{'name':n,'ok':s['ok'],'pulled':s['pulled'],'fresh':s['fresh'],'kept':s['kept'],'error':s.get('error')} for n,s in live['sources'].items()]
bp=json.load(open('/workspace/job-search-plus/state/browser-pass-'+D+'.json'))
wf, mj = bp['wellfound'], bp['myjobmag_personalized']
JG=None
if os.path.exists('/workspace/job-search-plus/state/browser-jobgether-'+D+'.json'):
    JG=json.load(open('/workspace/job-search-plus/state/browser-jobgether-'+D+'.json'))
sh.append({'name':'Wellfound (signed-in browser, remote everywhere, 0-5 years)','ok':True,'pulled':wf['results_read'],'fresh':wf['within_last_week'],'kept':0,'error':None})
sh.append({'name':'MyJobMag personalised (signed-in browser)','ok':True,'pulled':mj['total_listings'],'fresh':None,'kept':0,'error':None})
news=json.load(open('/workspace/build/inputs/news-'+D+'.json'))
M='https://www.myjobmag.co.ke/job/'
W='https://wellfound.com/jobs/'
VER='Wellfound posting opened on 2026-12-16'
WV='Wellfound (signed-in browser pass)'
HV='Himalayas (live search)'; HVV='Himalayas posting opened 2026-12-16'
LV='LinkedIn (live search)'; LVV='LinkedIn posting opened 2026-12-16'
MP='MyJobMag personalised (signed-in browser)'; MV='MyJobMag posting opened 2026-12-16'
def dr_row(url,title,company,loc,reason,code,posted='',via=WV,ver=VER):
    return dict(url=url,title=title,company=company,location_as_stated=loc,reason=reason,reason_code=code,posted=posted,salary_as_shown='',experience_asked='',found_via=via,verified=ver,note='')
def card(rank,tier,url,title,company,loc,posted,salary,exp,fit,gaps,via,ver):
    return dict(rank=rank,tier=tier,url=url,title=title,company=company,location_as_stated=loc,posted=posted,salary_as_shown=salary,experience_asked=exp,found_via=via,verified=ver,fit=fit,gaps=gaps)

hand_jobs=[
 card(1,'top','https://jobspresso.co/job/ai-automation-engineer-fitme-gismart/','AI Automation Engineer (FitMe)','Gismart',
  'Remote (Worldwide); "collaborate remotely from anywhere in the world"','2026-12-14','Not shown','1+ years of commercial JavaScript/Node.js development',
  'Wants 1+ years with REST APIs of third-party services, a low-code automation platform such as n8n, Make or Zapier, and integrating LLMs (OpenAI, Claude or others) into workflows: matches the n8n loan pipeline with LLM integrations and the API and webhook work you did at Kwara.',
  'Asks for commercial JavaScript/Node.js experience and Airtable (or a similar low-code database), which are not on your CV; your backend work is Python and Ruby on Rails.','Jobspresso (live search)','Jobspresso posting opened 2026-12-16; posted December 14'),
]

hand_dropped=[
 # ---- remote live search ----
 dr_row('https://himalayas.app/companies/flexq/jobs/contract-full-stack-engineer-electron-typescript','Contract Full-Stack Engineer (Electron, TypeScript)','FlexQ','Open to candidates from all countries; worldwide time zones','Wants someone who has shipped Electron or another desktop shell to real users and can test on a real Windows machine; Electron is not on your CV. 20 hours a week, 1-3 months, and the product is a desktop copilot that shows hints during live interviews.','stack','2026-12-16',HV,HVV),
 dr_row('https://himalayas.app/companies/audimee/jobs/audio-machine-learning-engineer-machine-learning-developer','Audio Machine Learning Engineer (Machine Learning Developer)','Audimee','Kenya in the country list; GMT -3 to GMT +4','Asks a Master\'s degree or higher and strong experience in singing voice synthesis, voice conversion, diffusion models and neural vocoders; Himalayas says open since 4 Feb 2026.','requirement','2026-12-14',HV,HVV),
 dr_row('https://himalayas.app/companies/micro1/jobs/customer-support-email-analyst-4426806341','Customer Support Email Analyst','micro1','Open to candidates from all countries; worldwide','Customer-support quality evaluation role: asks a proven background in customer support or customer experience and experience auditing support content; $10-$20 per hour contract.','other','2026-12-15',HV,HVV),
 dr_row('https://jobs.micro1.ai/post/1bb4feaf-73ac-488a-b0ce-df0886a3eb8a','AFSIM Engineer','micro1','Hybrid from Washington, D.C.; periodic in-person sessions in Washington, D.C.','Hybrid from Washington, D.C., and asks extensive hands-on AFSIM simulation experience plus advanced Python and C#.','location','2026-12-15','micro1 (live search)','micro1 posting opened 2026-12-16'),
 dr_row('https://himalayas.app/companies/mena-alliances/jobs/software-developer','Software Developer','MENA Alliances','Palestinian Territories only','Palestinian Territories only; senior, 4+ years; Himalayas says open since 5 Aug 2024.','location','2026-12-15',HV,HVV),
 dr_row('https://himalayas.app/companies/clearview/jobs/javascript-developer','Javascript Developer','Clearview','Bosnia and Herzegovina','Bosnia and Herzegovina listing; asks several years of professional JavaScript/TypeScript and Node experience.','location','2026-12-15',HV,'Himalayas listing text read 2026-12-16'),
 dr_row('https://himalayas.app/companies/ranunculus-hill-uk-ltd/jobs/software-engineer-mobile-applications','Software Engineer (Mobile Applications)','Ranunculus Hill UK LTD','Fully Remote (Syria)','Syria only.','location','2026-12-14',HV,'Himalayas listing text read 2026-12-16'),
 dr_row('https://jobs.ashbyhq.com/supabase/620bcab3-787c-4ffe-bd37-5d45e209925e','API Engineer','Supabase','Remote, AMER','Americas (AMER) only.','location','2026-12-15','Ashby (live search)','Ashby listing text read 2026-12-16'),
 dr_row('https://jobicy.com/jobs/168883-software-engineer-turso','Software Engineer - Turso','Supabase','Remote from Anywhere; we hire globally','Core database engineering: wants people who have written databases or low-level systems, Rust, deterministic simulation and formal verification.','stack','2026-12-14','Jobicy (live search)','Jobicy posting opened 2026-12-16'),
 dr_row('https://jobicy.com/jobs/168891-software-engineer-ai-tooling-infrastructure','Software Engineer - AI Tooling Infrastructure','Supabase','Remote from Anywhere; we hire globally','Asks 5+ years building and running backend services in production with on-call.','experience','2026-12-14','Jobicy (live search)','Jobicy posting opened 2026-12-16'),
 dr_row('https://remoteOK.com/remote-jobs/remote-platform-engineer-kagi-1138937','Platform Engineer','Kagi','Worldwide','Asks 5+ years of backend or platform engineering in production.','experience','2026-12-14','RemoteOK (live search)','RemoteOK posting opened 2026-12-16'),
 dr_row('https://www.linkedin.com/jobs/view/ai-workflow-analyst-at-remote-raven-4501404398','AI Workflow Analyst','Remote Raven','Kenya; 100% remote','Process-mapping analyst role, not engineering; starts part-time at $6/hr, hoping to go full time in 90 days.','other','2026-12-15',LV,LVV),
 dr_row('https://www.linkedin.com/jobs/view/education-data-analyst-short-term-personnel-at-dt-global-4501839693','Education Data Analyst (Short-Term Personnel)','DT Global','Kenya (LinkedIn listing); Solomon Islands education programme','Short-term 30-workday data-quality analyst assignment for a Solomon Islands education programme, not a software role.','other','2026-12-15',LV,LVV),
 dr_row('https://www.linkedin.com/jobs/view/software-engineer-full-stack-react-typescript-%2B-java-at-jobgether-4501467906','Software Engineer, Full-stack (React / TypeScript + Java)','Jobgether (partner company not named)','Kenya (listed on behalf of a partner company)','Asks at least 3 years building production applications with React and TypeScript, plus Java and Spring services; found on LinkedIn because the Jobgether source returned 403.','experience','2026-12-15',LV,LVV),
 # ---- Wellfound browser pass ----
 dr_row(W+'5317311-jr-ai-ml-engineer','Jr AI/ML Engineer','Cloud Control','Hires remotely in: Everywhere; description says Remote (United States)','Description says Remote (United States) and requires US work authorization; 4-month contract.','location','2026-12-15'),
 dr_row(W+'5314899-product-engineer','Product Engineer','Metamindz','London; onsite or remote; Everywhere','Requires the right to work in the UK (no sponsorship); asks 2-4 years.','location','2026-12-15'),
 dr_row(W+'5314762-backend-devops-engineer-ai-native-care-orchestration-platform','Backend + DevOps Engineer - AI-Native Care Orchestration Platform','Azodha','Pune; onsite or remote; Everywhere','Asks 4+ years of Node.js/TypeScript backend and 2+ years owning cloud infrastructure (AWS, Terraform).','experience','2026-12-15'),
 dr_row(W+'5309287-full-stack-software-engineer','Full-Stack Software Engineer','Njalla','Austin; onsite or remote; Everywhere','Description says open to candidates in India and Pakistan only; asks 2+ years.','location','2026-12-13'),
 dr_row(W+'4446108-ai-engineer','AI Engineer','Fintricity','London, Manchester, Birmingham, Leeds; onsite or remote; Everywhere','UK city locations, onsite or remote; asks 3 years of experience.','location','2026-12-09'),
 dr_row(W+'5158350-cloud-devops-automation-engineer','Cloud & DevOps Automation Engineer','REWORKIO','Remote only; Everywhere; core hours 10:00-16:00 Eastern Time','Asks 4+ years hands-on with GCP or AWS, Docker and CI/CD in production.','experience','2026-12-09'),
 dr_row(W+'3544360-back-end-developer-identity-and-access-management-equity-opportunity-pinion-the-civic-engagement-platform','Back End Developer, Identity and Access Management- Equity Opportunity','PINION','Remote only; Everywhere','Equity-only role (1-10% equity, no salary shown) in identity and access management.','requirement','2026-12-15'),
 dr_row(W+'5299465-ml-engineer-edge-on-device-slm','ML Engineer (Edge / On-Device SLM)','mymdoc','Lagos; onsite or remote; Everywhere','Asks 3-5 years of ML engineering with on-device deployment, quantisation and C++.','experience','2026-12-11'),
 dr_row(W+'4251263-software-engineer','Software Engineer','Brightstar Lottery','Remote only; Everywhere; description: Lakeland, FL, US','Remote in support of the Lakeland, Florida facility; immigration sponsorship not available.','location','2026-12-10'),
 dr_row(W+'5253885-ml-engineer-data-growth-and-experimentation','ML Engineer (Data, Growth and Experimentation)','Viral Patterns','Remote only; Everywhere','Asks 4+ years across analytics and machine learning, bandits in production.','experience','2026-12-10'),
 dr_row(W+'5158486-area-responsibilities-platform-infrastructure-management-deploy-configure-upgrade-and-maintain-the-platform-across-linux-environments-using-docker-docker-compose-nginx-ssl-environment-variables-secrets-and-routine-system-log-management-troubles','Data Platform Engineer (Platform & Infrastructure Management)','Opalina Technologies','Phoenix, Charlotte; onsite or remote; Everywhere','Data platform role built on SAP HANA, Apache Airflow and Linux administration, asking 3 years; none of those are on your CV.','stack','2026-12-09'),
 dr_row(W+'5269068-design-engineer-ui-ux-front-end-gandiva-ai-colosseum','Design Engineer (UI/UX + Front-end) - Gandiva.ai + Colosseum','Gilgamesh','Remote only; Everywhere','Asks 5+ years shipping production front-end; equity-based role.','experience','2026-12-10'),
 dr_row(W+'5314916-mobile-app-development','Mobile App Development','WhatBytes','Remote only; Everywhere','Internship (React Native, iOS and Android) paid INR 1.2-1.8 lakh; internship with no experience required.','other','2026-12-15'),
 dr_row(W+'5314535-full-stack-engineer-intern','Full Stack Engineer Intern','Finarc OS','Remote only; Everywhere','Internship with a stipend of 8,000-12,000 INR, aimed at students and builders.','other','2026-12-14'),
 dr_row(W+'4889246-full-stack-developer-internship-restaurant-os-fully-remote','Full Stack Developer Internship (Restaurant OS) - Fully Remote','ZOVU','Remote only; New York City, New York','Unpaid three-month internship, remote within New York City.','location','2026-12-16'),
 dr_row(W+'4883644-frontend-developer-internship-nyc-restaurant-os-remote','Frontend Developer Internship NYC (Restaurant OS) - Remote','ZOVU','Remote only; Los Angeles, Los Angeles County','Internship (frontend, Restaurant OS) with the listing placed in Los Angeles.','other','2026-12-16'),
 dr_row(W+'3229845-android-developer-full-time-intern-potential-founder-clone','Mobile Developer (Full-time/Intern/Potential Founder) (Clone)','Aeyesafe','Remote only; Everywhere','Mobile developer/intern role offering 0-1% equity; native mobile and React Native are not on your CV.','stack','2026-12-09'),
 dr_row(W+'5319125-senior-ai-engineer-medical-imaging','Senior AI Engineer (Medical Imaging)','GenScan AI','London; onsite or remote; Everywhere','Senior AI engineer role ("Senior" in the title, London-based, GBP 75-100k).','experience','2026-12-15'),
 dr_row(W+'5319122-senior-ai-research-scientist-phd-medical-imaging','Senior AI Research Scientist, PhD (Medical Imaging)','GenScan AI','London; onsite or remote; Everywhere','Senior research scientist role; the title requires a PhD.','experience','2026-12-15'),
 dr_row(W+'3285089-lead-mobile-focused-full-stack-software-engineer-ai-fashion-tech-startup-equity-role','Lead Mobile Focused Full-Stack Software Engineer - AI Fashion Tech Startup','FitMirage','Remote only; Everywhere','Lead-level role ("Lead" in the title); title and listing only, not opened.','experience','2026-12-15'),
 # ---- Kenya / feeds ----
 dr_row(M+'attachee-ict-national-housing-corporation-nhc','Attachee - ICT - 10 Posts','National Housing Corporation (NHC)','Nairobi','Attachment for continuing students with an introduction letter from their institution.','requirement','2026-12-15',MP,MV),
 dr_row(M+'attachment-ict-and-it-eldoret-water-and-sanitation-company-limited-eldowas','Attachment - ICT & IT','Eldoret Water and Sanitation Company Limited (ELDOWAS)','Nairobi (MyJobMag listing)','Student attachment.','requirement','2026-12-04','MyJobMag (Kenya live search)',MV),
 dr_row(M+'bi-analyst-intern-peach-cars-ke','BI Analyst Intern','Peach Cars KE','Nairobi; hybrid','Internship supporting dashboards and reports with SQL and Excel; internship rather than a graduate role.','other','2026-12-15',MP,MV),
 dr_row(M+'abap-developer-devki-group-of-companies','ABAP Developer','Devki Group of Companies','Nairobi','Asks 5 years; SAP ABAP is not on your CV.','experience','2026-12-15','MyJobMag (Kenya live search)',MV),
 dr_row(M+'frappe-erpnext-developer-aqiq-solutions-limited','Frappe ERPNext Developer','AQIQ Solutions Limited','Nairobi; onsite','Asks 3-6 years of Frappe/ERPNext development and implementations.','experience','2026-12-15','MyJobMag (Kenya live search)',MV),
 dr_row(M+'ict-officer-dynamic-talent-recruiters','ICT Officer','Dynamic Talent Recruiters','Nairobi','ICT support and network administration for a catering company; asks 2-4 years of ICT support.','other','2026-12-14','MyJobMag (Kenya live search)',MV),
 dr_row('https://www.linkedin.com/jobs/view/application-support-specialist-digital-workplace-platforms-at-international-rescue-committee-4502788223','Application Support Specialist, Digital Workplace Platforms','International Rescue Committee','Nairobi','Mid-senior L2 support and administration of Microsoft 365, Box, Zoom and ServiceNow; not a development role.','other','2026-12-16',LV,LVV),
 dr_row('https://www.linkedin.com/jobs/view/cyber-security-analyst-at-britam-4502704663','Cyber Security Analyst','Britam','Nairobi','Security operations role: SIEM/EDR alert triage, vulnerability scanning and incident response.','stack','2026-12-15',LV,LVV),
 dr_row(M+'systems-engineer-commercial-kenya-fortinet','Systems Engineer (Commercial) - Kenya','Fortinet','Nairobi','Pre-sales engineer role asking current or previous pre-sales experience and public-sector knowledge.','experience','2026-12-15',MP,MV),
 dr_row(M+'systems-engineer-channel-kenya-fortinet','Systems Engineer (Channel) - Kenya','Fortinet','Nairobi','Pre-sales engineer role asking current or previous pre-sales experience and deep network-security protocol knowledge.','experience','2026-12-14',MP,MV),
]


# ---- Kenya board leads (render.py) checked today: closed or not fitting ----
KB='Kenya jobs (Kenya board leads)'; KV='Posting opened 2026-12-16'
F='https://www.fuzu.com/kenya/jobs/'
hand_dropped += [
 dr_row(F+'backend-developer-intern-britam','Backend Developer Intern at Britam | Fuzu','Britam','Nairobi, Kenya','Closed: Fuzu shows "Closed for applications", apply by 14 Dec 2026 (expired).','closed','2026-12-11',KB,KV),
 dr_row(F+'frontend-developer-intern-britam','Frontend Developer Intern at Britam | Fuzu','Britam','Nairobi, Kenya','Closed: Fuzu shows "Closed for applications", apply by 14 Dec 2026 (expired).','closed','2026-12-11',KB,KV),
 dr_row(F+'data-scientist-intern-britam-ecc54665','Data Scientist Intern at Britam | Fuzu','Britam','Nairobi, Kenya','Closed: Fuzu shows "Closed for applications", apply by 14 Dec 2026 (expired).','closed','2026-12-11',KB,KV),
 dr_row(F+'system-administrator-pwani-university','System Administrator at Pwani University | Fuzu','Pwani University','Kilifi, Kenya','Closed: Fuzu shows "Closed for applications", apply by 15 Dec 2026 (expired). Kilifi, not Nairobi; asks 7 years.','closed','2026-12-14',KB,KV),
 dr_row(M+'test-developer-ii-english-biology-german-french-special-needs-education-mandarin-arabic-computer-studies-arts-and-craft-music-geography-physical-and-health-education-phe-kenya-national-examinations-council-knec','Test Developer II- English, Biology, German, French, Special Needs Education, Mandarin, Arabic, Computer Studies, Arts and Craft, Music, Geography, Physical & Health Education (PHE).','Kenya National Examinations Council (KNEC)','Nairobi','Examination test-item developer: setting and moderating test papers; requires a Bachelors Degree in Education, or a degree plus a Post Graduate Diploma in Education or Diploma in Technical Education. Not a software role.','requirement','2026-12-15',KB,KV),
 dr_row(M+'senor-ict-officers-information-systems-development-1-post-data-base-administrator-1-post-infrastructure-and-shared-services-1-post-kenya-national-examinations-council-knec','Senor ICT Officers-Information Systems Development (1 Post), Data Base Administrator (1 Post), Infrastructure & Shared Services (1 Post)','Kenya National Examinations Council (KNEC)','Nairobi','Senior grade: asks a cumulative 6 years of work experience, 3 of them at ICT Officer I level.','experience','2026-12-15',KB,KV),
 dr_row(F+'data-analyst-grade-11-office-of-the-registrar-academic-kenyatta-university','Data Analyst Grade 11: Office of the Registrar (Academic)','Kenyatta University','Nairobi, Kenya','Asks a minimum of 8 years of data analysis experience and Campus Nexus ERP; reposted listing last shown 7 December.','experience','2026-12-15',KB,KV),
]

feed_jobs=[
 dict(title='Graduate Trainee- Technical Presales Engineer',company='Talent Grid Africa',location='Nairobi',source='MyJobMag personalised',
      url=M+'graduate-trainee-technical-presales-engineer-talent-grid-africa',posted='2026-12-15',deadline='Not shown',employer_deadline='Not shown',
      salary_as_shown='Not shown',fit_note='Graduate trainee role supporting presales, product demos and client engagements.',already_applied=False),
 dict(title='ICT Officer',company='Office of the Registrar of Political Parties',location='Nairobi',source='MyJobMag personalised',
      url=M+'ict-officer-office-of-the-registrar-of-political-parties',posted='2026-12-15',deadline='2027-01-05',employer_deadline='2027-01-05',
      salary_as_shown='Not shown',fit_note='Coding, testing and implementing systems plus user support; Python, React and PostgreSQL an advantage.',already_applied=False),
 dict(title='ICT Officer II-Information Systems Development (3 Posts), Infrastructure & Shared Services (3 Posts) Information System Security (1 Posts)',
      company='Kenya National Examinations Council (KNEC)',location='Nairobi',source='MyJobMag personalised',
      url=M+'ict-officer-ii-information-systems-development-3-posts-infrastructure-and-shared-services-3-posts-information-system-security-1-posts-kenya-national-examinations-council-knec',posted='2026-12-15',deadline='2027-01-04',employer_deadline='2027-01-04',
      salary_as_shown='Not shown',fit_note='Entry-level ICT Officer II posts including software design, development and testing.',already_applied=False),
]
feed_health={'MyJobMag personalised':{'pulled':mj['total_listings'],'pulled_is_approximate':False,'kept':len(feed_jobs),'signed_in':mj['signed_in'],'error':None}}
extra_cov=[
 {'source':'MyJobMag personalised (browser)','read':mj['pages_read'],'total':mj['pages_total'],'unit':'pages','complete':mj['pages_read']==mj['pages_total'],'note':f"Signed in; {mj['total_listings']} listings on {mj['pages_total']} pages"},
 {'source':'Wellfound (browser)','read':wf['results_read'],'total':wf['cards_loaded'],'unit':'results','complete':wf['results_read']==wf['cards_loaded'],'note':f"Sorted by most recent ({wf['total_shown']} results shown); all {wf['cards_loaded']} job cards loaded to the end of the list and read; {wf['within_last_week']} dated within the last week"},
]
if JG is not None:
    for s in JG['searches']:
        extra_cov.append({'source':'Jobgether (browser): '+s.get('label','search'),'read':s['read'],'total':s['total'],'unit':'results','complete':bool(s['complete']),'note':s.get('note','')})
extra_src=['MyJobMag personalised (signed-in browser)','Wellfound (signed-in browser, remote everywhere)']+(['Jobgether (box browser)'] if JG is not None else [])
for c in live['coverage']:
    if not c['complete'] and c['source']=='Jobgether' and JG is not None:
        c['note']='Jobgether API returned 403; read in the box browser instead (see the Jobgether browser rows)'
        c['complete']=all(s['complete'] for s in JG['searches'])
hand_jobs += (JG or {}).get('cards',[])
hand_dropped += (JG or {}).get('dropped',[])
for i,j in enumerate(hand_jobs,1): j['rank']=i
jg_note='' if JG is not None else ' Jobgether returned 0 postings (HTTP 403 on both attempts).'
run={'schema_version':1,'run_date':D,'checked_at':dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
 'sources':{'jobs':list(live['sources'].keys())+extra_src,'news':sorted({s['source'] for g in news['groups'] for s in g['stories']})},
 'search_health':{'window_days':live['window_days'],'pulled':live['pulled'],'kept_after_filters':len(live['kept']),'fresh_shortlisted':len(hand_jobs),'generated_by':'job-search-plus/live/remote_live.py + browser pass','sources':sh,
   'coverage':live['coverage']+extra_cov},
 'counts':{'pulled':live['pulled'],'pulled_is_approximate':False,'filtered_out':{'older_than_30_days':dr['older_than_window']+dr['repost_over_30d'],'senior_title':dr['senior_or_excluded'],'not_target_role':dr['not_target_role'],'location_or_timezone':dr['location']},'filtered_out_is_approximate':False},
 'method':{'filtering_summary':f"The live search pulled {live['pulled']:,} postings; {dr['older_than_window']:,} were older than 7 days, {dr['repost_over_30d']} were reposts over 30 days old, {dr['senior_or_excluded']:,} senior or excluded titles, {dr['not_target_role']:,} not target roles and {dr['location']:,} failed Kenya eligibility. The signed-in browser pass read the MyJobMag personalised feed to its last page ({mj['pages_read']} of {mj['pages_total']}) and all {wf['cards_loaded']} Wellfound job cards, {wf['within_last_week']} of them from the last week."+jg_note},
 'jobs':hand_jobs,'dropped':hand_dropped,'news':news,'feed_health':feed_health}
if feed_jobs: run['feed_jobs']=feed_jobs
json.dump(run,open('/workspace/briefing-site/data/runs/'+D+'.json','w'),indent=2,ensure_ascii=False)
print('ok', len(hand_jobs), len(hand_dropped))

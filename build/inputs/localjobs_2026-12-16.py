# Builds /workspace/shared/local-jobs/latest.json and 2026-12-16.json for the 16 Dec 2026 briefing.
# Sources: today's LinkedIn scanner (kenya-live-2026-12-16.json, LinkedIn rows) and MyJobMag
# (kenya-live public MyJobMag pages + the signed-in personalised browser pass). Nairobi only;
# roles asking 5+ years and anything already applied/reviewed/seen/shown are skipped.
import json, os, datetime as dt, sys, re
sys.path.insert(0, '/workspace/briefing-work-1216')
from excl import seen
D = '2026-12-16'; d = '/workspace/shared/local-jobs/'
M = 'https://www.myjobmag.co.ke/job/'
jobs = [
 dict(title='Graduate Trainee- Technical Presales Engineer', company='Talent Grid Africa', location='Nairobi', source='myjobmag',
      url=M+'graduate-trainee-technical-presales-engineer-talent-grid-africa', posted='2026-12-15',
      fit_note='Graduate trainee role supporting presales, product demos, client requirements, system configuration and RFP/RFQ responses; no years stated; employer deadline not shown.'),
 dict(title='ICT Officer', company='Office of the Registrar of Political Parties', location='Nairobi', source='myjobmag',
      url=M+'ict-officer-office-of-the-registrar-of-political-parties', posted='2026-12-15',
      fit_note='ICT Officer grade: coding, testing and implementing systems, user support and infrastructure; Python, JavaScript, React and PostgreSQL are an added advantage; employer deadline 2027-01-05.'),
 dict(title='ICT Officer II-Information Systems Development (3 Posts), Infrastructure & Shared Services (3 Posts) Information System Security (1 Posts)',
      company='Kenya National Examinations Council (KNEC)', location='Nairobi', source='myjobmag',
      url=M+'ict-officer-ii-information-systems-development-3-posts-infrastructure-and-shared-services-3-posts-information-system-security-1-posts-kenya-national-examinations-council-knec', posted='2026-12-15',
      fit_note='Entry-level ICT Officer II posts; Information Systems Development duties include designing, developing, testing and implementing software; bachelor\'s in CS/ICT; employer deadline 2027-01-04.'),
 dict(title='Data Scientist I', company='Innovations for Poverty Action', location='Nairobi', source='myjobmag',
      url=M+'data-scientist-i-innovations-for-poverty-action-ipa-1', posted='2026-12-15',
      fit_note='Entry-level data science role open to candidates based in Kenya; asks at least 2 years; Stata and SurveyCTO baseline, Python, SQL, NLP and LLMs valued; employer deadline 2027-01-07.'),
 dict(title='Data Analyst', company='Nexus Staffing Solutions', location='Nairobi', source='myjobmag',
      url=M+'data-analyst-nexus-staffing-solutions', posted='2026-12-15',
      fit_note='Data analyst for an unnamed client: reporting, dashboards, Excel, Power BI/Tableau, SQL an advantage; asks at least 2 years; employer deadline 2026-12-31 (MyJobMag).'),
]
errors = []; srcs = ['myjobmag']
kp = '/workspace/job-search-plus/out/kenya-live-' + D + '.json'
if os.path.exists(kp):
    k = json.load(open(kp)); srcs.append('linkedin')
    for c in k.get('coverage', []):
        if c['source'].startswith('LinkedIn') and not c['complete']:
            errors.append({'source': 'linkedin', 'message': f"LinkedIn read partly: {c['read']} of {c['total']} searches"})
        if c['source'].startswith('MyJobMag') and not c['complete']:
            errors.append({'source': 'myjobmag', 'message': f"MyJobMag read partly: {c['read']} of {c['total']}"})
else:
    errors.append({'source': 'linkedin', 'message': 'LinkedIn scan did not finish this morning'})
# sanity: every listed URL must exist in today's sources
kl = json.load(open(kp)) if os.path.exists(kp) else {'jobs': []}
bp = json.load(open('/workspace/job-search-plus/state/browser-pass-' + D + '.json'))
today_urls = {x['url'] for x in kl.get('jobs', [])} | {x['url'] for x in bp['myjobmag_personalized']['listings']}
for x in jobs:
    if x['url'] not in today_urls: print('WARNING not in today\'s sources:', x['url'])
s = json.load(open(d + 'state/seen.json')); have = {(x['url'] if isinstance(x, dict) else x) for x in s['seen']}
kept = []
for x in jobs:
    why = seen(x['url'], x['company'], x['title'])
    if x['url'] in have or why:
        print('skip (already seen/shown):', x['company'], x['title'], why); continue
    kept.append(x)
jobs = kept
out = {'date': D, 'generated_at': dt.datetime.now().astimezone().replace(microsecond=0).isoformat(), 'sources_checked': srcs, 'errors': errors, 'jobs': jobs}
for f in ('latest.json', D + '.json'): json.dump(out, open(d + f, 'w'), indent=1, ensure_ascii=False)
for x in jobs: s['seen'].append({'url': x['url'], 'title': x['title'], 'company': x['company'], 'date': D, 'source': x['source']})
json.dump(s, open(d + 'state/seen.json', 'w'), ensure_ascii=False)
print(len(jobs), errors, [(x['source'], x['company'], x['title'][:50]) for x in jobs])

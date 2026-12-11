import json, os, datetime as dt
D='2026-12-11'; d='/workspace/shared/local-jobs/'
M='https://www.myjobmag.co.ke/job/'
def j(t,c,slug,p,dl,exp): return dict(title=t,company=c,location='Nairobi',source='myjobmag',url=M+slug,posted=p,fit_note=f"Asks {exp}; employer deadline {dl}.")
jobs=[
 j('Associate Specialist, ICT Security Services','Strathmore University','associate-specialist-ict-security-services-strathmore-university','2026-12-10','not shown','at least 1 year in ICT/technical support'),
 j('Specialist, ICT Security Services','Strathmore University','specialist-ict-security-services-strathmore-university','2026-12-10','not shown','at least 2 years hands-on cybersecurity'),
 j('Associate Security Analyst','pycs','associate-security-analyst-pycs','2026-12-10','not shown','1-2 years (internships and labs considered)'),
 j('IT Support Executive','Peoplelink Consultants Ltd','it-support-executive-peoplelink-consultants-ltd','2026-12-10','not shown','1-2 years of IT support'),
 j('Junior IT Systems Administrator (Nairobi)','Airflo Limited','junior-it-systems-administrator-nairobi-airflo-limited','2026-12-09','not shown','2 years'),
 j('Hakikisha Technical Administrator','Constitution & Reform Education Consortium (CRECO)','hakikisha-technical-administrator-constitution-and-reform-education-consortium-creco','2026-12-09','2026-12-19','2-3 years'),
 j('IT Executive','Classic Mouldings Limited','it-executive-classic-mouldings-limited-1','2026-12-10','2026-12-17','2-3 years'),
 j('Cybersecurity Engineer','Peoplelink Consultants Ltd','cybersecurity-engineer-peoplelink-consultants-ltd','2026-12-10','not shown','minimum 3 years'),
 j('Network Engineer','Peoplelink Consultants Ltd','network-engineer-peoplelink-consultants-ltd-1','2026-12-10','not shown','minimum 3 years'),
 j('InfoSec Engineer (4 months Fixed Term Contract)','Tezza Business Solutions Ltd','infosec-engineer-4-months-fixed-term-contract-tezza-business-solutions-ltd','2026-12-09','not shown','3 years'),
 j('Systems Engineer- Cybersecurity (L2)','NTT Ltd','systems-engineer-cybersecurity-l2-ntt-ltd','2026-12-09','not shown','minimum 3 years in network security'),
]
errors=[]; srcs=['myjobmag']
kp='/workspace/job-search-plus/out/kenya-live-'+D+'.json'
if os.path.exists(kp):
    k=json.load(open(kp)); srcs.append('linkedin')
    for x in k.get('jobs',[]):
        if x.get('source')=='LinkedIn': jobs.append(dict(title=x['title'],company=x.get('company'),location=x.get('location') or 'Nairobi, Kenya',source='linkedin',url=x['url'],posted=x.get('posted'),fit_note=''))
    for c in k.get('coverage',[]):
        if c['source'].startswith('LinkedIn') and not c['complete']: errors.append({'source':'linkedin','message':f"LinkedIn read partly: {c['read']} of {c['total']} searches"})
else:
    errors.append({'source':'linkedin','message':'LinkedIn scan did not finish this morning'})
s=json.load(open(d+'state/seen.json')); have={(x['url'] if isinstance(x,dict) else x) for x in s['seen']}
jobs=[x for x in jobs if x['url'] not in have]
out={'date':D,'generated_at':dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),'sources_checked':srcs,'errors':errors,'jobs':jobs}
for f in ('latest.json',D+'.json'): json.dump(out,open(d+f,'w'),indent=1)
for x in jobs: s['seen'].append({'url':x['url'],'title':x['title'],'company':x['company'],'date':D,'source':x['source']})
json.dump(s,open(d+'state/seen.json','w'))
print(len(jobs), errors)

import json, os, datetime as dt
D='2026-12-14'; d='/workspace/shared/local-jobs/'
M='https://www.myjobmag.co.ke/job/'
def j(t,c,slug,p,dl,exp): return dict(title=t,company=c,location='Nairobi',source='myjobmag',url=M+slug,posted=p,fit_note=f"Asks {exp}; employer deadline {dl}.")
jobs=[
 j('Business Intelligence Analyst','Moringa School','business-intelligence-analyst-moringa-school-2','2026-12-11','not shown','2-5 years of data analysis/BI with Python (Plotly/Dash), SQL and Tableau/Power BI'),
 j('IT Lab Technician - Information Technology - 3 Posts','Zetech University','it-lab-technician-information-technology-3-posts-zetech-university','2026-12-11','2026-12-24','a diploma in CS/IT and at least 2 years'),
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
print(len(jobs), errors, [ (x['source'],x['company'],x['title']) for x in jobs])

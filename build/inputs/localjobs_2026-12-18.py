# Builds /workspace/shared/local-jobs/latest.json and 2026-12-18.json
import json, os, datetime as dt, sys
sys.path.insert(0, '/workspace/build')
import briefing_lib as bl

D = '2026-12-18'
BASE = '/workspace/shared/local-jobs'
M = 'https://www.myjobmag.co.ke/job/'
seen_brief = bl.already_surfaced('/workspace/briefing-site', D)
seen_path = os.path.join(BASE, 'state', 'seen.json')
seen_local = json.load(open(seen_path, encoding='utf-8')) if os.path.exists(seen_path) else {'urls': []}
seen_urls = set(seen_local.get('urls', []) if isinstance(seen_local, dict) else seen_local)

candidates = [
    dict(
        title='Software Developer & Integration Specialist',
        company='Palladium International',
        location='Nairobi',
        source='myjobmag',
        url=M + 'software-developer-and-integration-specialist-palladium-international',
        posted='2026-12-16',
        fit_note='Full-stack development, REST APIs, relational databases, and MOH digital surveillance integrations (ADaM/SHIELD); CS degree, no minimum years stated; employer deadline 2027-01-15.',
    ),
    dict(
        title='Software Developer & Interoperability Specialist',
        company='Palladium International',
        location='Nairobi',
        source='myjobmag',
        url=M + 'software-developer-and-interoperability-specialist-palladium-international',
        posted='2026-12-16',
        fit_note='Mobile/PWA and backend services, RESTful APIs, data synchronization and integrations for m-Dharura surveillance platform; CS degree, no minimum years stated; employer deadline 2027-01-15.',
    ),
    dict(
        title='Quality Assurance (QA) & DevOps Engineer',
        company='Palladium International',
        location='Nairobi',
        source='myjobmag',
        url=M + 'quality-assurance-qa-and-devops-engineer-palladium-international',
        posted='2026-12-16',
        fit_note='Software QA, automated API/integration testing, CI/CD pipelines and deployment automation for MOH digital health platforms; CS degree, no minimum years stated; employer deadline 2026-12-25 (Fuzu) / 2027-01-15 (MyJobMag).',
    ),
    dict(
        title='Technical Support Agent (Tier 2)',
        company='Influx',
        location='Nairobi',
        source='myjobmag',
        url=M + 'technical-support-agent-tier-2-influx-2',
        posted='2026-12-17',
        fit_note='Tier 2 technical support analysing system logs, Python scripting for backend diagnostics, GitLab and Kubernetes; asks 3+ years; employer deadline 2027-01-16.',
    ),
    dict(
        title='Internship- Information, Communication & Technology (ICT)',
        company='Office of the Director of Public Prosecutions',
        location='Nairobi',
        source='myjobmag',
        url=M + 'internship-information-communication-and-technology-ict-office-of-the-director-of-public-prosecutions',
        posted='2026-12-16',
        fit_note='Graduate ICT internship (open to graduates who cleared university latest by 2025; Ksh 15,000/mo PSC stipend); employer deadline 2026-12-29.',
    ),
]

# Filter out anything already seen or surfaced
jobs = []
for j in candidates:
    if j['url'] in seen_urls:
        continue
    dummy = {'jobs': [dict(j)], 'dropped': [], 'feed_jobs': []}
    bl.exclude_surfaced(dummy, seen_brief)
    if dummy['jobs']:
        jobs.append(j)

errors = []
kp = f'/workspace/job-search-plus/out/kenya-live-{D}.json'
if os.path.exists(kp):
    k = json.load(open(kp, encoding='utf-8'))
    for c in k.get('coverage', []):
        if c['source'].startswith('LinkedIn') and not c['complete']:
            errors.append({'source': 'linkedin', 'message': f"LinkedIn read partly: {c['read']} of {c['total']} searches"})
        if c['source'].startswith('MyJobMag') and not c['complete']:
            errors.append({'source': 'myjobmag', 'message': f"MyJobMag read partly: {c['read']} of {c['total']}"})

out = {
    'date': D,
    'generated_at': dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
    'sources_checked': ['myjobmag', 'linkedin'],
    'errors': errors,
    'jobs': jobs,
}
for name in (f'{D}.json', 'latest.json'):
    json.dump(out, open(os.path.join(BASE, name), 'w', encoding='utf-8'), indent=2, ensure_ascii=False)

# Update seen.json
for j in jobs:
    seen_urls.add(j['url'])
if isinstance(seen_local, dict):
    seen_local['urls'] = sorted(seen_urls)
    json.dump(seen_local, open(seen_path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
else:
    json.dump(sorted(seen_urls), open(seen_path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)

print(f"local-jobs written: {len(jobs)} jobs, {len(errors)} errors")

# Builds /workspace/shared/local-jobs/latest.json and 2026-12-21.json
import json, os, datetime as dt, sys
sys.path.insert(0, '/workspace/build')
import briefing_lib as bl

D = '2026-12-21'
BASE = '/workspace/shared/local-jobs'
seen_brief = bl.already_surfaced('/workspace/briefing-site', D)
seen_path = os.path.join(BASE, 'state', 'seen.json')
seen_local = json.load(open(seen_path, encoding='utf-8')) if os.path.exists(seen_path) else {'urls': []}
seen_urls = set(bl.normalise_url(u) for u in (seen_local.get('urls', []) if isinstance(seen_local, dict) else seen_local))
applied_urls, applied_pairs = bl.applied_keys()

candidates = [
    dict(
        title='ICT Supervisor Application Support',
        company='MSF - Holland',
        location='Nairobi, Kenya',
        source='LinkedIn (Kenya scan)',
        url='https://www.linkedin.com/jobs/view/ict-supervisor-application-support-at-reliefweb-4501997703',
        posted='2026-12-14',
        fit_note='Asks 2 years ICT/application support and data systems experience (closing 2026-12-29); fits your CS degree and production systems/API support work at Kwara.'
    ),
    dict(
        title='Application Support Specialist, Digital Workplace Platforms',
        company='International Rescue Committee',
        location='Nairobi, Kenya',
        source='LinkedIn (Kenya scan)',
        url='https://www.linkedin.com/jobs/view/application-support-specialist-digital-workplace-platforms-at-reliefweb-4503048213',
        posted='2026-12-16',
        fit_note='Asks 2-3 years hands-on application support and release testing (closing 2027-01-15); fits your software engineering, testing and operations automation background.'
    ),
    dict(
        title='Business Analyst Intern',
        company='Britam',
        location='Nairobi, Kenya',
        source='MyJobMag personalised',
        url='https://www.myjobmag.co.ke/job/business-analyst-intern-britam-1',
        posted='2026-12-10',
        fit_note='Open to recent graduates in Britam Digital team for requirements gathering, solution design and testing (closing 2027-01-09); matches your fintech and full-stack delivery work.'
    ),
    dict(
        title='Snowflake/DBT Engineer',
        company='Plan International',
        location='Nairobi, Kenya',
        source='MyJobMag personalised',
        url='https://www.myjobmag.co.ke/job/snowflake-dbt-engineer-plan-international',
        posted='2026-12-16',
        fit_note='Cloud data pipelines using SQL, dbt, Snowflake and CI/CD (deadline not shown on listing); stretch on Snowflake/SAP S/4HANA but builds on your Python/SQL pipeline work.'
    ),
]

kept = []
for c in candidates:
    nu = bl.normalise_url(c['url'])
    v = bl.seen_verdict(seen_brief, c['url'], c['company'], c['title'])
    if nu in seen_urls or nu in applied_urls or (v and v[0]):
        continue
    kept.append(c)
    seen_urls.add(nu)

payload = {
    'date': D,
    'generated_at': dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
    'sources_checked': [
        'LinkedIn (Nairobi + remote in Kenya, 7 of 7 searches)',
        'MyJobMag personalised (signed-in browser, 6 of 6 pages)',
        'MyJobMag public listings (16 of 16 listings)',
    ],
    'errors': [],
    'jobs': kept,
}

os.makedirs(os.path.join(BASE, 'state'), exist_ok=True)
for fn in ('latest.json', f'{D}.json'):
    json.dump(payload, open(os.path.join(BASE, fn), 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
json.dump({'urls': sorted(seen_urls)}, open(seen_path, 'w', encoding='utf-8'), indent=2)
print('Wrote local-jobs:', len(kept), 'jobs')

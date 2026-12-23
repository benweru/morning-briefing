# Builds /workspace/shared/local-jobs/latest.json and 2026-12-23.json
import json, os, datetime as dt, sys
sys.path.insert(0, '/workspace/build')
import briefing_lib as bl

D = '2026-12-23'
BASE = '/workspace/shared/local-jobs'
seen_brief = bl.already_surfaced('/workspace/briefing-site', D)
seen_path = os.path.join(BASE, 'state', 'seen.json')
seen_local = json.load(open(seen_path, encoding='utf-8')) if os.path.exists(seen_path) else {'urls': []}
seen_urls = set(bl.normalise_url(u) for u in (seen_local.get('urls', []) if isinstance(seen_local, dict) else seen_local))
applied_urls, applied_pairs = bl.applied_keys()

candidates = [
    dict(
        title='Data Science and Business Analysis Intern',
        company='African Rural and Agricultural Credit Association (AFRACA)',
        location='Nairobi, Kenya (Remote or hybrid)',
        source='LinkedIn (Kenya scan)',
        url='https://www.linkedin.com/jobs/view/data-science-and-business-analysis-intern-at-entry-level-jobs-in-kenya-campusbiz-co-ke-4504467551',
        posted='2026-12-22',
        fit_note='Paid 4-month internship starting 2027-02-01 (closing 2027-01-18) using Python, pandas, SQL, Excel automation and Power BI for a network of African financial institutions; fits your CS degree, Python/SQL skills and fintech work at Kwara.'
    ),
    dict(
        title='Cybersecurity Intern',
        company='African Rural and Agricultural Credit Association (AFRACA)',
        location='Nairobi, Kenya (Remote or hybrid)',
        source='LinkedIn (Kenya scan)',
        url='https://www.linkedin.com/jobs/view/cybersecurity-intern-at-entry-level-jobs-in-kenya-campusbiz-co-ke-4504469495',
        posted='2026-12-22',
        fit_note='Paid 4-month internship starting 2027-02-01 (closing 2027-01-18) covering Linux/Windows hardening, Python scripting for log analysis, vulnerability scans and cloud security; stretch on dedicated SIEM/pentesting but builds on your CS and Linux/Python background.'
    ),
    dict(
        title='IT Support Engineer',
        company='Execo',
        location='Nairobi County, Kenya',
        source='LinkedIn (Kenya scan)',
        url='https://www.linkedin.com/jobs/view/it-support-engineer-at-execo-4503627686',
        posted='2026-12-21',
        fit_note='Entry/junior Level 1 desktop, Wi-Fi/LAN troubleshooting, structured cabling and rotating shift support (deadline not shown); stretch away from software/AI engineering but open to CS graduates.'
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

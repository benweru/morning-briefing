# Builds /workspace/shared/local-jobs/latest.json and 2026-12-25.json
import json, os, datetime as dt, sys
sys.path.insert(0, '/workspace/build')
import briefing_lib as bl

D = '2026-12-25'
BASE = '/workspace/shared/local-jobs'
seen_path = os.path.join(BASE, 'state', 'seen.json')
seen_local = json.load(open(seen_path, encoding='utf-8')) if os.path.exists(seen_path) else {'urls': []}
seen_urls = set(bl.normalise_url(u) for u in (seen_local.get('urls', []) if isinstance(seen_local, dict) else seen_local))

# Today's non-senior Nairobi tech roles from LinkedIn (Yellow Pages Kenya / Phoenix Capital Data Analyst,
# and WUSC Operations Assistant) are mirrors of the MyJobMag public listings already included as full
# hand-checked Kenya job cards on today's page, so local-jobs adds 0 duplicate rows.
kept = []

payload = {
    'date': D,
    'generated_at': dt.datetime.now().astimezone().replace(microsecond=0).isoformat(),
    'sources_checked': [
        'LinkedIn (Nairobi + remote in Kenya, 7 of 7 searches)',
        'MyJobMag personalised (signed-in browser, 5 of 5 pages)',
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
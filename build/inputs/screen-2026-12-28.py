import json, sys, re
sys.path.insert(0, '/workspace/build')
import briefing_lib as bl
D='2026-12-28'
seen = bl.already_surfaced('/workspace/briefing-site', D)
try:
    lseen = json.load(open('/workspace/shared/local-jobs/state/seen.json'))
except Exception as e:
    lseen = {}
lseen_s = json.dumps(lseen).lower()
def blocked(url, co, t, posted=None):
    if 'micro1' in (co or '').lower() or 'micro1' in (url or '').lower(): return 'micro1'
    if bl.seen_blocks(seen, [url], co, t, posted)[0]: return 'seen'
    if url and url.lower().rstrip('/') in lseen_s: return 'localseen'
    return None
out = {}
rl = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json'))
kl = json.load(open(f'/workspace/job-search-plus/out/kenya-live-{D}.json'))
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json'))
def ok_title(t):
    return bool(bl.UNCHECKED_TITLE_OK.search(t or '')) and not bl.OFF_TARGET_TITLE.search(t or '')
pools = {
 'remote': [(j['url'], j['company'], j['title'], j.get('posted'), j.get('location'), j.get('fit_score')) for j in rl['kept']],
 'kenya': [(j['url'], j['company'], j['title'], j.get('posted'), str(j.get('deadline'))+' exp:'+str(j.get('experience')), j['source']) for j in kl['jobs']],
 'wellfound': [(j['url'], j['company'], j['title'], j.get('posted'), j.get('location'), '') for j in bp['wellfound']['roles'] if re.search(r'Today|Yesterday|Day|days|hour', j.get('posted',''), re.I)],
 'mjm_pers': [(j['url'], j['company'], j['title'], j.get('posted'), '', '') for j in bp['myjobmag_personalized']['listings']],
}
mode = sys.argv[1] if len(sys.argv)>1 else 'all'
for name, rows in pools.items():
    keep=[]; stats={}
    for r in rows:
        b = blocked(r[0], r[1], r[2])
        if b: stats[b]=stats.get(b,0)+1; continue
        if name in ('kenya','mjm_pers','wellfound') and not ok_title(r[2]):
            stats['title']=stats.get('title',0)+1
            keep.append(('X',)+r) ; continue
        keep.append(('',)+r)
    print('==', name, len(rows), stats)
    for k in keep:
        if mode=='all' or k[0]=='':
            print(' ', k[0], '|', k[3], '|', (k[2] or '')[:75], '|', k[1], '|', str(k[4])[:45], '|', k[5], '|', k[1+0] if False else k[1])

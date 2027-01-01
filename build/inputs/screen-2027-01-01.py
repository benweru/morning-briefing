import json, sys, re
sys.path.insert(0, '/workspace/build')
import briefing_lib as bl
D='2027-01-01'
seen = bl.already_surfaced('/workspace/briefing-site', D)
lseen = json.load(open('/workspace/shared/local-jobs/state/seen.json'))
lseen_s = json.dumps(lseen).lower()
def blocked(url, co, t, posted=None):
    if 'micro1' in (co or '').lower() or 'micro1' in (url or '').lower(): return 'micro1'
    if bl.seen_blocks(seen, [url], co, t, posted)[0]: return 'seen'
    if url and url.lower().rstrip('/') in lseen_s: return 'localseen'
    return None
rl = json.load(open(f'/workspace/job-search-plus/out/remote-live-{D}.json'))
kl = json.load(open(f'/workspace/job-search-plus/out/kenya-live-{D}.json'))
bp = json.load(open(f'/workspace/job-search-plus/state/browser-pass-{D}.json'))
def ok_title(t):
    return bool(bl.UNCHECKED_TITLE_OK.search(t or '')) and not bl.OFF_TARGET_TITLE.search(t or '')
pools = {
 'remote': rl['kept'],
 'kenya': kl['jobs'],
 'wellfound': [j for j in bp['wellfound']['roles'] if re.search(r'Today|Yesterday|\b[0-7] days? ago|hour|minute', j.get('posted',''), re.I)],
 'mjm_pers': bp['myjobmag_personalized']['listings'],
 'fuzu': [j for j in kl['jobs'] if 'fuzu' in str(j.get('source','')).lower()],
}
if __name__ == '__main__':
 mode = sys.argv[1] if len(sys.argv)>1 else 'all'
 for name, rows in pools.items():
  if mode != 'all' and mode != name: continue
  stats={}; lines=[]
  for i,j in enumerate(rows):
    b=blocked(j.get('url'),j.get('company'),j.get('title'))
    if b: stats[b]=stats.get(b,0)+1; continue
    if name!='remote' and not ok_title(j.get('title')):
      stats['title']=stats.get('title',0)+1; continue
    lines.append(' | '.join(str(x) for x in [i,j.get('posted'),(j.get('title') or '')[:80],j.get('company'),str(j.get('location') or '')[:70],j.get('loc_status',j.get('source','')),j.get('fit_score',''),j.get('deadline',''),j.get('experience',''),j.get('url')]))
  print('==',name,len(rows),stats)
  print('\n'.join(lines))

"""Ben's Morning Briefing: run data model, run-to-run diff and HTML rendering.

Design system: v3 (editorial layout, section bands, tier and news-group colours). The CSS
below is the v3 stylesheet copied verbatim, plus a short "Run history" block that only
uses existing tokens, and a "Kenya jobs" block with its own band tokens (--band-local,
--sec-local, --rule-local), which verify_run.py also checks. Do not add colours here without adding them to the token layer
and to the contrast checks in verify_run.py.

Pure functions only: no network, no git. publish_run.py drives this module.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit

e = html.escape
SCHEMA_VERSION = 1

TIERS = [
    ('top', 'Top fit', 'Junior-friendly, open to Kenya, and close to Ben\u2019s current work.'),
    ('evergreen', 'Evergreen listings', 'Always-open listings that get reposted. The date shown is the latest relisting, not when the role was created.'),
    ('stretch', 'Stretch', 'Open to Kenya, but they ask for skills or experience that aren\u2019t on Ben\u2019s CV yet.'),
]
TIER_IDS = tuple(t[0] for t in TIERS)
TIER_NAME = {'top': 'Top fit', 'evergreen': 'Evergreen', 'stretch': 'Stretch'}
# News groups, in display order. Each id has a colour token (--news-<id>) in the CSS.
NEWS_GROUPS = {'ai': 'AI and LLMs', 'startups': 'Startups and funding', 'hiring': 'Hiring market', 'kenya': 'Kenya fintech'}
# Primary reason a closely reviewed role was dropped (the full reason text is kept too).
DROP_REASONS = {
    'location': 'Kenya not eligible, or eligibility not confirmed',
    'experience': 'Too senior, or asks for more years than Ben has',
    'stale': 'Posted more than 30 days ago',
    'closed': 'Posting closed or removed',
    'stack': 'Stack doesn\u2019t match his CV',
    'requirement': 'Other hard requirement (for example a language)',
    'other': 'Other',
}
CV_FOCUS = 'Python APIs, LLM integrations, React/TypeScript, PostgreSQL'
NEWTAB = '<span class="visually-hidden"> (opens in new tab)</span>'
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')

# ---------------------------------------------------------------- ids
HOST_ALIASES = {'boards.greenhouse.io': 'job-boards.greenhouse.io'}
TRACKING_PARAM = re.compile(r'^(utm_.*|gh_src|ref|referrer|source|src|lever-source.*|lever-origin|fbclid|gclid|mc_.*)$')


def normalise_url(url):
    """Canonical form of a posting URL: https, lower-case host without www, host aliases
    applied, no fragment, no trailing slash, tracking parameters removed, remaining query
    parameters sorted. Path case is kept (some ATS ids are case-sensitive)."""
    p = urlsplit(url.strip())
    host = (p.hostname or '').lower()
    if host.startswith('www.'):
        host = host[4:]
    host = HOST_ALIASES.get(host, host)
    path = re.sub(r'/+$', '', p.path) or ''
    query = sorted((k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not TRACKING_PARAM.match(k.lower()))
    return f'https://{host}{path}' + (f'?{urlencode(query)}' if query else '')


def job_id(url):
    """Stable job id: 'j-' + first 12 hex chars of sha1(normalised URL)."""
    return 'j-' + hashlib.sha1(normalise_url(url).encode()).hexdigest()[:12]


def role_job_id(j):
    """Job id for a run entry. Normally job_id(url). An entry may set `role_anchor` (2026-11-30) when one
    careers page lists several openings with no per-role URL (e.g. PentaPay's Wix page): the id then also
    hashes the anchor, so two roles sharing a URL don't collide. Entries without it keep their old ids."""
    if j.get('role_anchor'):
        return 'j-' + hashlib.sha1((normalise_url(j['url']) + '#' + str(j['role_anchor'])).encode()).hexdigest()[:12]
    return job_id(j['url'])


def story_id(url):
    return 's-' + hashlib.sha1(normalise_url(url).encode()).hexdigest()[:12]

# ---------------------------------------------------------------- dates


def to_date(s):
    return dt.date.fromisoformat(s)


def long_date(d):          # Wednesday, 7 October 2026
    return f'{d:%A}, {d.day} {d:%B} {d.year}'


def day_month(d):          # 7 October
    return f'{d.day} {d:%B}'


def full_date(d):          # 7 October 2026
    return f'{d.day} {d:%B} {d.year}'


def short_date(d):         # 7 Oct 2026
    return f'{d.day} {d:%b} {d.year}'


EAT = dt.timezone(dt.timedelta(hours=3))


def checked_label(iso):    # Oct 7, 2026, 9:30 PM EAT
    t = dt.datetime.fromisoformat(iso).astimezone(EAT)
    hour = t.hour % 12 or 12
    return f'{t:%b} {t.day}, {t.year}, {hour}:{t:%M} {"AM" if t.hour < 12 else "PM"} EAT'


def window_label(dates):   # 2–7 October 2026
    a, b = min(dates), max(dates)
    if a == b:
        return full_date(a)
    if (a.year, a.month) == (b.year, b.month):
        return f'{a.day}\u2013{b.day} {b:%B} {b.year}'
    if a.year == b.year:
        return f'{a.day} {a:%B} \u2013 {b.day} {b:%B} {b.year}'
    return f'{full_date(a)} \u2013 {full_date(b)}'


def join_and(items):
    items = list(items)
    if len(items) <= 1:
        return ''.join(items)
    if len(items) == 2:
        return f'{items[0]} and {items[1]}'
    return ', '.join(items[:-1]) + ', and ' + items[-1]


def plural(n, one, many=None):
    return f'{n} {one if n == 1 else (many or one + "s")}'

# ---------------------------------------------------------------- data files


def runs_dir(repo):
    return os.path.join(repo, 'data', 'runs')


def list_run_dates(repo):
    d = runs_dir(repo)
    if not os.path.isdir(d):
        return []
    return sorted(f[:-5] for f in os.listdir(d) if re.match(r'^\d{4}-\d{2}-\d{2}\.json$', f))


def run_path(repo, date):
    return os.path.join(runs_dir(repo), f'{date}.json')


def load_run(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def write_run(run, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(run, f, indent=2, ensure_ascii=False)
        f.write('\n')


def normalise_run(run):
    """Fill derived fields in place: ids from URLs, rank order, counts that can be computed."""
    lj_ = run.get('local_jobs') or {}
    for j in run.get('jobs', []) + run.get('dropped', []) + (lj_.get('jobs') or []) + (run.get('feed_jobs') if isinstance(run.get('feed_jobs'), list) else []):
        if isinstance(j, dict) and j.get('company'):
            j['company'] = _fix_portal_company(j['company'])
        if isinstance(j, dict) and isinstance(j.get('title'), str) and re.search(r'\s*\|\s*Apply on Job\s*$', j['title'], re.I):
            j['title'] = re.sub(r'\s*\|\s*Apply on Job\s*$', '', j['title'], flags=re.I)   # micro1 portal suffix
    for j in run.get('jobs', []) + run.get('dropped', []):
        if isinstance(j.get('url'), str) and j['url']:
            j['id'] = role_job_id(j)
    run['jobs'] = sorted(run.get('jobs', []), key=lambda j: j.get('rank') if isinstance(j.get('rank'), int) else 10**6)
    for g in run.get('news', {}).get('groups', []):
        g['name'] = NEWS_GROUPS.get(g['id'], g.get('name', g['id']))
        for s in g.get('stories', []):
            if isinstance(s.get('url'), str) and s['url']:
                s['id'] = story_id(s['url'])
    c = run.setdefault('counts', {})
    c['shortlisted'] = len(run['jobs'])
    c['dropped'] = len(run.get('dropped', []))
    c['reviewed_closely'] = c['shortlisted'] + c['dropped']
    by = {}
    for j in run.get('dropped', []):
        by[j.get('reason_code', 'other')] = by.get(j.get('reason_code', 'other'), 0) + 1
    c['dropped_by_reason'] = {k: by[k] for k in DROP_REASONS if k in by}
    c['stories'] = sum(len(g.get('stories', [])) for g in run.get('news', {}).get('groups', []))
    return run


DEFERRED_DROP = re.compile(r"re-?check|not (?:yet )?read|cannot be shortlisted until|before shortlist|to be checked|not checked yet", re.I)


JOB_REQUIRED = ['url', 'title', 'company', 'location_as_stated', 'posted', 'salary_as_shown', 'experience_asked', 'found_via', 'verified']


def validate_run(run, filename_date=None):
    """Return (errors, warnings). Errors block publishing; warnings are printed."""
    E, W = [], []
    need = lambda obj, keys, where: [E.append(f'{where}: missing "{k}"') for k in keys if k not in obj or obj[k] in (None, '') and k not in ('salary_as_shown',)]
    need(run, ['schema_version', 'run_date', 'checked_at', 'sources', 'counts', 'method', 'jobs', 'dropped', 'news'], 'run')
    if E:
        return E, W
    if run['schema_version'] != SCHEMA_VERSION:
        E.append(f'schema_version must be {SCHEMA_VERSION}')
    E += validate_fit_reasons(run)   # 2026-12-01: concrete Fit / Gaps on every entry
    if not DATE_RE.match(str(run['run_date'])):
        E.append('run_date must be YYYY-MM-DD')
    elif filename_date and run['run_date'] != filename_date:
        E.append(f'run_date {run["run_date"]} does not match file name {filename_date}.json')
    try:
        t = dt.datetime.fromisoformat(run['checked_at'])
        if t.utcoffset() is None:
            E.append('checked_at needs a UTC offset, e.g. 2026-10-08T07:30:00+03:00')
    except (TypeError, ValueError):
        E.append('checked_at must be an ISO 8601 timestamp with offset')
    for k in ('jobs', 'news'):
        if not run['sources'].get(k):
            E.append(f'sources.{k} must list at least one source')
    if not run['method'].get('filtering_summary'):
        E.append('method.filtering_summary is required')
    ids = set()
    if not run['jobs']:
        W.append('jobs: no shortlisted roles today; the page shows an empty-state line (2026-11-26: no padding with repeats)')
    for i, j in enumerate(run['jobs']):
        w = f'jobs[{i}] {j.get("title", "?")}'
        need(j, JOB_REQUIRED + ['rank', 'tier', 'fit', 'gaps'], w)
        if j.get('tier') not in TIER_IDS:
            E.append(f'{w}: tier must be one of {TIER_IDS}')
        if not str(j.get('url', '')).startswith(('https://', 'http://')):
            E.append(f'{w}: url must be http(s)')
        if j.get('id') in ids:
            E.append(f'{w}: duplicate job (same normalised URL as another entry)')
        ids.add(j.get('id'))
    ranks = [j.get('rank') for j in run['jobs']]
    if sorted(ranks) != list(range(1, len(ranks) + 1)):
        E.append('jobs: rank must run 1..N with no gaps or repeats')
    for i, j in enumerate(run['dropped']):
        w = f'dropped[{i}] {j.get("title", "?")}'
        need(j, ['url', 'title', 'company', 'location_as_stated', 'reason', 'reason_code'], w)
        if j.get('reason_code') not in DROP_REASONS:
            E.append(f'{w}: reason_code must be one of {tuple(DROP_REASONS)}')
        if str(run.get('run_date')) >= '2026-11-27' and DEFERRED_DROP.search(j.get('reason') or ''):
            # 2026-11-26: a role not yet checked is not a drop. Dropped roles count as surfaced and are never
            # shown again, so a "re-check later" drop would hide it for good. List it as an unchecked job.
            E.append(f'{w}: reason says it still needs checking; list it in jobs with unchecked=True instead of dropping it')
        if j.get('id') in ids:
            E.append(f'{w}: also appears in jobs or earlier in dropped')
        ids.add(j.get('id'))
    groups = run['news'].get('groups', [])
    gids = [g.get('id') for g in groups]
    if any(g not in NEWS_GROUPS for g in gids) or len(set(gids)) != len(gids):
        E.append(f'news.groups: ids must be unique and from {tuple(NEWS_GROUPS)}')
    n = 0
    for g in groups:
        if not g.get('stories'):
            E.append(f'news group {g.get("id")}: empty group (leave it out instead)')
        for k, s in enumerate(g.get('stories', [])):
            n += 1
            w = f'news {g.get("id")}[{k}] {s.get("title", "?")}'
            need(s, ['title', 'summary', 'why', 'source', 'date', 'url'], w)
            if not DATE_RE.match(str(s.get('date', ''))):
                E.append(f'{w}: date must be YYYY-MM-DD')
            elif DATE_RE.match(str(run['run_date'])) and to_date(s['date']) > to_date(run['run_date']):
                E.append(f'{w}: dated after the run')
    if n == 0:
        E.append('news: at least one story is required')
    E += validate_feed(run)
    E += validate_listing_rules(run)   # 2026-11-30: no expired / closed roles on the page
    if not 6 <= len(run['jobs']) <= 10:
        W.append(f'{len(run["jobs"])} shortlisted jobs (runbook target is 6-10)')
    if not 8 <= n <= 12:
        W.append(f'{n} stories (runbook target is 8-12)')
    return E, W

# ---------------------------------------------------------------- Kenya jobs (local search)
# Contract: a teammate agent writes LOCAL_JOBS_PATH each weekday at about 6:58 AM EAT:
#   {"date": "YYYY-MM-DD", "generated_at": "ISO+03:00", "sources_checked": ["myjobmag", "linkedin"],
#    "errors": [...], "jobs": [{"title", "company", "location", "source", "url", "posted", "fit_note"}]}
# Any job field may be missing. The file is used only when its "date" is today in EAT; it is
# snapshotted into the run JSON as run["local_jobs"] so archive pages stay permanent.
LOCAL_JOBS_PATH = '/workspace/shared/local-jobs/latest.json'
LOCAL_SOURCES = {'myjobmag': 'MyJobMag', 'linkedin': 'LinkedIn'}
LOCAL_JOB_FIELDS = ('title', 'company', 'location', 'source', 'url', 'posted', 'fit_note')
LOCAL_NOT_RUN = 'The local search didn\u2019t run today, so there are no Kenya jobs in this briefing.'


def today_eat():
    return dt.datetime.now(EAT).date().isoformat()


def source_label(src):
    s = str(src or '').strip()
    return LOCAL_SOURCES.get(re.sub(r'[\s_.-]', '', s.lower()), s)


def _text(v):
    if v is None or isinstance(v, (dict, list, bool)):
        return ''
    return re.sub(r'\s+', ' ', str(v)).strip()


def _local_error(err):
    """Normalise one entry of "errors" to {"source": label or "", "message": text}."""
    if isinstance(err, dict):
        src = _text(err.get('source'))
        msg = _text(err.get('message') or err.get('error') or err.get('detail') or err.get('reason'))
    else:
        msg, src = _text(err), ''
        for key in LOCAL_SOURCES:
            if key in msg.lower().replace(' ', ''):
                src = key
                break
    return {'source': source_label(src) if src else '', 'message': msg[:240]}


def read_local_jobs(path, today, allow_example=False):
    """Snapshot of the local search for `today` (YYYY-MM-DD in EAT), or a not-run record.
    Never returns jobs from a file dated any other day, and never adds anything that isn't in it."""
    def not_run(reason):
        return {'status': 'not_run', 'reason': reason}
    if not os.path.exists(path):
        return not_run('missing: no file at the shared path')
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError) as ex:
        return not_run(f'unreadable: {type(ex).__name__}')
    if not isinstance(data, dict):
        return not_run('unreadable: top level is not an object')
    if data.get('date') != today:
        return not_run(f'stale: file is dated {data.get("date")!r}, today is {today}')
    example = bool(data.get('example'))
    if example and not allow_example:
        return not_run('example data: file is marked "example": true')
    jobs, seen = [], set()
    for j in data.get('jobs') or []:
        if not isinstance(j, dict):
            continue
        c = {k: _text(j.get(k)) for k in LOCAL_JOB_FIELDS}
        c = {k: v for k, v in c.items() if v}
        if 'url' in c and not c['url'].lower().startswith(('https://', 'http://')):
            c.pop('url')
        if 'source' in c:
            c['source'] = source_label(c['source'])
        if not (c.get('title') or c.get('url')):
            continue
        key = normalise_url(c['url']) if 'url' in c else (c.get('title', '') + '|' + c.get('company', '')).lower()
        if key in seen:
            continue
        seen.add(key)
        jobs.append(c)
    errors = [x for x in (_local_error(err) for err in (data.get('errors') or [])) if x['source'] or x['message']]
    snap = {'status': 'ok', 'date': today, 'generated_at': _text(data.get('generated_at')),
            'sources_checked': [source_label(s) for s in (data.get('sources_checked') or []) if _text(s)],
            'errors': errors, 'jobs': jobs}
    if example:
        snap['example'] = True
    return snap


def attach_local_jobs(run, path=LOCAL_JOBS_PATH, today=None, allow_example=False):
    """Put the Kenya jobs snapshot into run["local_jobs"]. Only a run dated today (EAT) reads the
    shared file; an older run keeps whatever snapshot it already has (or none). Returns a note."""
    today = today or today_eat()
    if run.get('run_date') != today:
        return 'kept existing Kenya jobs snapshot' if 'local_jobs' in run else 'no Kenya jobs snapshot (run is not dated today)'
    run['local_jobs'] = read_local_jobs(path, today, allow_example)
    lj = run['local_jobs']
    m = mjm_personalised_check(today)
    if m is not None:
        lj['mjm_personalised'] = m
    if lj['status'] == 'ok':
        return f'Kenya jobs: {len(lj["jobs"])} from {path}' + (f'; errors: {lj["errors"]}' if lj['errors'] else '')
    return f'Kenya jobs: not shown ({lj["reason"]})'


MJM_FETCHER = '/workspace/shared/local-jobs/bin/mjm_personalized.py'
MJM_STATE = '/workspace/shared/local-jobs/state/myjobmag_personalized_{}.json'


def mjm_personalised_check(today):
    """Self-check that Ben's personalised MyJobMag feed was read today. Uses today's state file
    from the fetcher; if missing or failed, re-runs the fetcher (cookie fetch -> browser-tab fallback,
    with one retry). Returns {"ok", "count", "method", "error"}."""
    import subprocess
    def load():
        try:
            with open(MJM_STATE.format(today), encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            return None
    d = load()
    if (not d or d.get('status') != 'ok') and os.environ.get('BRIEFING_SKIP_MJM_FETCH'):
        # Set when re-publishing without re-reading the browser session (e.g. a manual rebuild):
        # no fetch, and no personalised-feed line on the page.
        return None
    if not d or d.get('status') != 'ok':
        try:
            subprocess.run(['python3', MJM_FETCHER], timeout=240, capture_output=True)
        except Exception as ex:
            return {'ok': False, 'count': 0, 'method': None, 'error': f'fetcher did not run: {type(ex).__name__}'}
        d = load() or {}
    ok = d.get('status') == 'ok' and d.get('count', 0) > 0
    return {'ok': ok, 'count': d.get('count', 0), 'method': d.get('method'),
            'error': None if ok else (d.get('error') or 'no result')[:240]}


def _mjm_alert_html(run):
    lj = run.get('local_jobs') or {}
    m = lj.get('mjm_personalised')
    if not m:
        return ''
    if m.get('ok'):
        return (f'\n    <p class="facts">MyJobMag personalised feed: read OK ({m.get("count", 0)} jobs in your feed today, '
                'filtered for fit below).</p>')
    return ('\n    <p class="facts"><strong>\u26a0 Your personalised MyJobMag feed could not be read today '
            '(tried the signed-in browser session, then a browser-tab fallback, then a retry). '
            'Kenya jobs below may be incomplete.</strong> ' + e(m.get('error') or '') + '</p>')


REVIEWED_PATH = '/workspace/job-search-plus/state/reviewed_jobs.txt'
APPLIED_LOG_PATH = '/workspace/job-search-plus/state/applied_log.csv'


def _url_key(u):
    try:
        return normalise_url(u)
    except Exception:
        return (u or '').strip()


_CO_SUFFIX = re.compile(r'\b(ltd|limited|inc|llc|llp|plc|gmbh|co|company|corp|corporation|group|kenya|the)\b')


def _norm_company(c):
    c = re.sub(r'\([^)]*\)', ' ', (c or '').lower())
    c = _CO_SUFFIX.sub(' ', c)
    return re.sub(r'[^a-z0-9]', '', c)


_TITLE_PLACE = re.compile(r'\b(remote|hybrid|onsite|on-site|full[- ]?time|part[- ]?time|contract|kenya|nairobi|'
                          r'mombasa|east africa|africa|emea|worldwide|global|anywhere|international|usa?|uk|europe|'
                          r'ksa|uae|latam|apac|americas|canada|india|nigeria|south africa|ghana|egypt)\b')


def _fold(s):
    """Accents removed ("S\u00eanior" -> "Senior") so filters and keys treat spellings alike (2026-12-03)."""
    return ''.join(c for c in unicodedata.normalize('NFKD', s or '') if not unicodedata.combining(c))


def _norm_title(t):
    """Full normalised title for company+title matching. Accents are folded and brackets and place / work-mode
    words are removed wherever they appear, but every tail is KEPT (2026-12-03). It used to cut the title at the
    first " - ", so "AI Training Specialist - Python Developer" was treated as the "AI Training Specialist - Arabic
    Fluency Required" shown earlier and hidden for three days. Same rules as remote_live.norm_title."""
    t = _fold(t).lower().replace('jr.', 'junior ').replace('sr.', 'senior ')
    t = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', t)
    t = _TITLE_PLACE.sub(' ', t)
    return re.sub(r'[^a-z0-9]', '', t)


def _title_match(t, st):
    """Same core title, or one is the other plus a short tail (e.g. "ii", "intern")."""
    if not t or not st:
        return False
    if t == st:
        return True
    a, b = (t, st) if len(t) >= len(st) else (st, t)
    return a.startswith(b) and len(a) - len(b) <= 6


def _ct_key(company, title):
    c, t = _norm_company(company), _norm_title(title)
    return (c, t) if c and len(t) >= 4 else None


def _ct_match(key, seen_ct):
    """Same normalised company and the same core title (or one core title starting with the other)."""
    if not key:
        return False
    c, t = key
    return any(c == sc and _title_match(t, st) for sc, st in seen_ct)


def already_surfaced(repo, today):
    """Normalised URLs Ben has seen: reviewed_jobs.txt, applied_log.csv, and every job/dropped/
    Kenya job URL in any published run dated before `today`."""
    import csv, glob
    seen = SeenSet()
    if os.path.exists(REVIEWED_PATH):
        skip = False   # lines recorded by today's own publish don't hide today's roles on a rebuild
        rdate = None   # 2026-12-01: lines under "# surfaced in briefing D" were shown on D; older lines are undated
        for raw in open(REVIEWED_PATH, encoding='utf-8'):
            if raw.startswith('# surfaced in briefing '):
                rdate = raw.strip().rsplit(' ', 1)[-1]
                skip = rdate >= today
                continue
            line = raw.split('#', 1)[0].strip()
            if skip or not line:
                continue
            if line.startswith('http'):
                _note_shown(seen, rdate, None, None, line)
            elif '|' in line:   # optional "Company | Title" lines
                c, t = line.split('|', 1)
                _note_shown(seen, rdate, c, t, None)
    if os.path.exists(APPLIED_LOG_PATH):
        for row in csv.reader(open(APPLIED_LOG_PATH, encoding='utf-8')):
            if not row or row[0] == 'date':
                continue
            # 2026-11-30: an application logged on or after the run's own day came from that day's briefing
            # (e.g. Neptune and PentaPay, applied on 30 Nov after the 30 Nov page listed them). Counting it
            # would delete those cards whenever the day's page is rebuilt.
            if re.match(r'\d{4}-\d{2}-\d{2}$', row[0]) and row[0] >= today:
                continue
            for cell in row:
                if cell.startswith('http'):
                    seen.add(_url_key(cell))
                    seen.applied_urls.add(_url_key(cell))
            # two row layouts exist: date,title,company,url,status  and  company,title,status,time,note
            if re.match(r'\d{4}-\d{2}-\d{2}$', row[0]) and len(row) > 2:
                seen.add_ct(_ct_key(row[2], row[1]))
                if _ct_key(row[2], row[1]):
                    seen.applied_ct.add(_ct_key(row[2], row[1]))
                seen.history.append((row[0], 'applied', row[2], row[1], row[3] if len(row) > 3 else ''))
            elif len(row) > 1:
                seen.add_ct(_ct_key(row[0], row[1]))
                if _ct_key(row[0], row[1]):
                    seen.applied_ct.add(_ct_key(row[0], row[1]))
    for f in glob.glob(os.path.join(repo, 'data', 'runs', '*.json')):
        if os.path.basename(f)[:10] >= today:
            continue
        try:
            r = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError):
            continue
        lj = r.get('local_jobs') or {}
        # feed_jobs count too (2026-11-26): Ben's rule is that a role is shown once, whatever section showed it
        for j in (r.get('jobs') or []) + (r.get('dropped') or []) + (lj.get('jobs') or []) + (r.get('feed_jobs') or []):
            if isinstance(j, dict):
                day = os.path.basename(f)[:10]
                for co, title, url in _listed_roles(j):
                    if url:
                        _note_shown(seen, day, None, None, url)
                    if co or title:
                        _note_shown(seen, day, co, title, None)
                    seen.history.append((day, 'surfaced', co, title, url or ''))
    # 2026-12-01: the shown-roles ledger (data/shown_ledger.json) and every archive page, dated before today
    for r in build_ledger(repo, upto=_day_before(today)).values():
        for d in r['dates']:
            _note_shown(seen, d, r.get('company'), r.get('title'), r.get('url'))
    return seen


def _day_before(today):
    try:
        return (to_date(today) - dt.timedelta(days=1)).isoformat()
    except (TypeError, ValueError):
        return today


class SeenSet(set):
    """URL keys (the set itself) plus normalised (company, title) pairs in .ct."""
    def __init__(self, *a):
        super().__init__(*a)
        self.ct = set()
        self.history = []   # (date, 'applied'|'surfaced', company, title, url) for repost and micro1 checks
        # 2026-12-01 ledger: last day each URL / company+title was shown, undated reviewed lines, applied roles
        self.last_url, self.last_ct = {}, {}
        self.undated, self.undated_ct = set(), set()
        self.applied_urls, self.applied_ct = set(), set()
        self.job_ids = {}   # employer / ATS job id -> last date shown

    def add_ct(self, key):
        if key:
            self.ct.add(key)


def exclude_surfaced(run, seen):
    """Drop already-surfaced URLs from today's remote jobs, dropped list and Kenya jobs; renumber
    ranks. Returns {"remote": n, "dropped": n, "kenya": n} removed.

    A run may set `surfaced_exemptions` to a list of posting URLs that should still be shown
    on this run only (for example a new URL whose company and title match an earlier role).
    Days that omit the field are unchanged.
    """
    out = {}
    # surfaced_exemptions are no longer honoured (Ben, 26 Nov 2026: never resurface a role). The field is
    # still accepted by the schema so older runs validate; it is reported and then ignored.
    if run.get('surfaced_exemptions'):
        out['exemptions_ignored'] = len(run['surfaced_exemptions'])
    exempt = set()
    def keep(lst):
        def hit(j):
            if not isinstance(j, dict):
                return False
            if j.get('url') and _url_key(j['url']) in exempt:
                return False
            if micro1_repeat(j, seen, run.get('run_date')):
                return True
            # 2026-12-01: shown before -> left out unless the recruiter reposted it after the last showing
            return seen_blocks(seen, [j.get('url')], j.get('company'), j.get('title'), j.get('posted'))[0]
        return [j for j in lst if not hit(j)]
    for key in ('jobs', 'dropped'):
        before = run.get(key) or []
        run[key] = keep(before)
        out['remote' if key == 'jobs' else key] = len(before) - len(run[key])
    run['jobs'].sort(key=lambda j: j.get('rank') if isinstance(j.get('rank'), int) else 10**6)
    for i, j in enumerate(run['jobs'], 1):
        j['rank'] = i
    lj = run.get('local_jobs')
    if lj and lj.get('status') == 'ok':
        before = lj.get('jobs') or []
        lj['jobs'] = keep(before)
        out['kenya'] = len(before) - len(lj['jobs'])
    return out


REMOTE_LIVE_DIR = '/workspace/job-search-plus/out'


def _worldwide_or_kenya(location):
    """True when the live-search location is a worldwide tag or names Kenya."""
    l = (location or '').lower().strip()
    if 'kenya' in l:
        return True
    return l in (
        'worldwide',
        'anywhere in the world',
        'remote (global)',
        'remote — worldwide',
        'remote - worldwide',
        'remote, worldwide',
    )


def _desc_locks_out_kenya(desc):
    """Conservative: listing text states a US-only location and never names Kenya."""
    t = ' '.join((desc or '').split()).lower()
    if not t or 'kenya' in t:
        return False
    needles = (
        'location: remote – united states',
        'location: remote - united states',
        'location: remote — united states',
        'location: remote, united states',
        'location: united states',
        'location: chicago, illinois, united states',
        'remote – united states',
        'remote - united states',
        'remote — united states',
    )
    return any(n in t for n in needles)


def _previous_live_kept_urls(date):
    """URLs kept in the most recent remote-live run strictly before `date`."""
    folder = os.path.join(REMOTE_LIVE_DIR)
    if not os.path.isdir(folder):
        return None
    earlier = []
    for name in os.listdir(folder):
        if name.startswith('remote-live-') and name.endswith('.json') and len(name) >= 27:
            d = name[12:22]
            if d < date:
                earlier.append((d, os.path.join(folder, name)))
    if not earlier:
        return None
    earlier.sort()
    try:
        data = json.load(open(earlier[-1][1], encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return {_url_key(j['url']) for j in data.get('kept') or [] if isinstance(j, dict) and j.get('url')}


def _job_keys(run):
    """URL keys and company+title keys already in this run's jobs, dropped or Kenya jobs."""
    urls, cts = set(), set()
    lj = run.get('local_jobs') or {}
    rows = list(run.get('jobs') or []) + list(run.get('dropped') or [])
    if lj.get('status') == 'ok':
        rows += list(lj.get('jobs') or [])
    for j in rows:
        if not isinstance(j, dict):
            continue
        for co, title, url in _listed_roles(j):
            if url:
                urls.add(_url_key(url))
            k = _ct_key(co, title)
            if k:
                cts.add(k)
    return urls, cts


def live_drop_row(j, reason, code):
    """Dropped row for a role the live search kept but the page does not list (2026-12-03)."""
    return dict(
        url=j['url'], title=j['title'], company=j.get('company') or 'Company not named in posting',
        location_as_stated=j.get('location') or 'Not stated',
        reason=reason, reason_code=code,
        posted=j.get('posted') or j.get('posted_real'),
        found_via=f"{j.get('source') or 'Live search'} (live search)",
        verified="Listing text in today's live-search result; not opened on the employer page.",
        unchecked=True,
    )


def fit_drop_reason(j):
    """(reason, code) for a kept role with no positive title fit, a non-target title or a banned word."""
    title = j.get('title') or ''
    bad = UNCHECKED_TITLE_BAD.search(title)
    if bad:
        return (f'The title names "{bad.group()}", which is outside Ben\u2019s target roles '
                f'(Python, React/TypeScript, full-stack, AI/LLM, automation).'), 'stack'
    if not UNCHECKED_TITLE_OK.search(title):
        return ('The title is not a software, AI, automation or solutions role, so it is not one of Ben\u2019s '
                'target roles.'), 'stack'
    minus = (j.get('fit_terms') or {}).get('minus') or []
    if minus:
        return (f'The title signals {", ".join(minus)} work, which the fit score counts against Ben\u2019s stack '
                f'(net score {j.get("fit_score")}).'), 'stack'
    return ('The title has no Python, React/TypeScript, full-stack, backend or AI/LLM wording, so it scores no '
            f'fit for Ben\u2019s stack (score {j.get("fit_score") or 0}).'), 'stack'


def apply_eligibility_labels(run, live_path=None):
    """2026-12-09 (Ben: show global roles Kenyans can take, with their eligibility rule). remote_live.py writes
    j['eligibility'] on every kept role (e.g. "Worldwide", "Worldwide contractor", "Worldwide; EOR via Deel").
    For each remote card / dropped row that matches a kept role by URL or company+title, append
    "Eligibility: <label>." to the existing Location text, unless it is already there. No layout change: the
    text goes into the existing Location field. Kenya-section cards and feed rows are left alone."""
    date = run.get('run_date')
    path = live_path or os.path.join(REMOTE_LIVE_DIR, f'remote-live-{date}.json')
    try:
        with open(path, encoding='utf-8') as f:
            live = json.load(f)
    except (OSError, ValueError):
        return f'eligibility labels: no live-search file at {path}'
    by_url, by_ct = {}, {}
    for j in live.get('kept') or []:
        if not isinstance(j, dict) or not j.get('eligibility'):
            continue
        if j.get('url'):
            by_url[_url_key(j['url'])] = j['eligibility']
        ct = _ct_key(j.get('company'), j.get('title'))
        if ct:
            by_ct[ct] = j['eligibility']
    n = 0
    for sec in ('jobs', 'dropped'):
        for j in run.get(sec) or []:
            if not isinstance(j, dict) or j.get('local'):
                continue
            lab = by_url.get(_url_key(j.get('url') or ''))
            if not lab:
                ct = _ct_key(j.get('company'), j.get('title'))
                lab = by_ct.get(ct) if ct else None
            if not lab or lab == 'Location not confirmed':
                continue
            cur = _text(j.get('location_as_stated'))
            if f'Eligibility: {lab}' in cur:
                continue
            j['location_as_stated'] = (cur.rstrip('. ') + '. ' if cur else '') + f'Eligibility: {lab}.'
            j['eligibility'] = lab
            n += 1
    return f'eligibility labels added to the Location text: {n}'


def reconcile_live_kept(run, live_path=None, seen=None):
    """Guarantee (2026-12-03): every role in today's live-search kept list that was not shown before or applied to
    ends up as a card, a Kenya / feed row or a dropped row. Anything a later build step removed without recording a
    reason becomes a dropped row that says so, and the note starts with WARNING so it cannot pass unseen."""
    date = run.get('run_date')
    path = live_path or os.path.join(REMOTE_LIVE_DIR, f'remote-live-{date}.json')
    try:
        with open(path, encoding='utf-8') as f:
            live = json.load(f)
    except (OSError, ValueError):
        return f'live roles accounted for: no live-search file at {path}'
    have_urls, have_cts = _job_keys(run)
    for j in (run.get('feed_jobs') or []) + (run.get('feed_excluded') or []) + (run.get('repeats_removed') or []):
        if isinstance(j, dict):
            if j.get('url'):
                have_urls.add(_url_key(j['url']))
            k = _ct_key(j.get('company'), j.get('title'))
            if k:
                have_cts.add(k)
    placed = shown = 0
    missing = []
    for j in live.get('kept') or []:
        if not isinstance(j, dict) or not j.get('url') or not j.get('title'):
            continue
        key, ct = _url_key(j['url']), _ct_key(j.get('company'), j.get('title'))
        if key in have_urls or _ct_match(ct, have_cts):
            placed += 1
        elif seen_blocks(seen, [j['url']], j.get('company'), j.get('title'), j.get('posted'))[0]:
            shown += 1
        else:
            missing.append(j)
    for j in missing:
        run.setdefault('dropped', []).append(live_drop_row(
            j, 'Passed the live-search filters but was removed by a later build step that recorded no reason; '
               'check the build log.', 'other'))
    total = placed + shown + len(missing)
    msg = f'live roles accounted for: {total} kept, {placed} on the page or in dropped, {shown} already shown or applied to'
    if missing:
        msg = 'WARNING ' + msg + f'; {len(missing)} had no recorded reason and were added to dropped: ' + \
              '; '.join(f'{j.get("company")} {j.get("title")}' for j in missing)
    return msg


def unchecked_job_from_kept(j):
    """Build a shortlist row for a filter-passing role that was not hand-checked."""
    loc = j.get('location') or 'Not stated'
    source = j.get('source') or 'Live search'
    posted = j.get('posted') or j.get('posted_real') or 'Not stated'
    wwr = 'we work remotely' in source.lower() or 'weworkremotely' in (j.get('url') or '')
    gaps = 'Unchecked. The employer page was not opened, so location and seniority are unconfirmed.'
    if wwr:
        gaps += " We Work Remotely's \"Anywhere in the World\" label is often wrong, so open the posting before trusting it."
    else:
        gaps += ' The source location tag has not been confirmed on the employer page.'
    return dict(
        tier='stretch',
        url=j['url'],
        title=j['title'],
        company=j.get('company') or '',          # 2026-12-01: enrich_cards() reads it from the posting
        location_as_stated=loc,
        posted=posted,
        salary_as_shown='Not shown',
        experience_asked='Not read (unchecked)',
        found_via=f'{source} (live search)',
        verified="Not hand-checked; taken from today's live-search filters only.",
        fit=('Passed automated filters (posted in the last 7 days, target-role title, '
             'listed as worldwide or naming Kenya). Not opened on the employer page.'),
        gaps=gaps,
        unchecked=True,
    )


def attach_unchecked_new(run, live_path=None, seen=None):
    """Append filter-passing roles that were not hand-checked, marked unchecked.

    Reads today's remote-live kept list. Since 2026-11-26 a role is added if it has never been
    surfaced or applied to (any earlier briefing section, reviewed_jobs.txt, applied_log.csv,
    micro1 title within 30 days), its loc_status is kenya/worldwide/africa, fit_score > 0, it has a
    core target title (UNCHECKED_TITLE_OK, not UNCHECKED_TITLE_BAD) and no eligibility blocker in the
    listing text. Rows are sorted best fit first. Hand-written unchecked rows are held to the same bar.
    Listing text that clearly locks the role to the United States is left out
    (and, if not already dropped, added to dropped). Returns a short note.
    """
    date = run.get('run_date')
    path = live_path or os.path.join(REMOTE_LIVE_DIR, f'remote-live-{date}.json')
    if not date or not os.path.exists(path):
        return f'unchecked new roles: no live-search file at {path}'
    try:
        with open(path, encoding='utf-8') as f:
            live = json.load(f)
    except (OSError, ValueError) as err:
        return f'unchecked new roles: could not read {path} ({err})'
    fit_of = {_url_key(j['url']): j for j in live.get('kept') or [] if isinstance(j, dict) and j.get('url')}
    # unchecked rows written by hand must meet the same bar as generated ones
    pre = run.get('jobs') or []
    kept_rows, hand_dropped = [], []
    trainer_buckets = {}   # normalised company -> [kept-style dicts] for the AI-trainer family
    for row in pre:
        if row.get('unchecked') and not row.get('local') and is_ai_trainer_or_annotation_title(row.get('title')):
            k = fit_of.get(_url_key(row.get('url'))) or {}
            item = dict(k, url=row['url'], title=row.get('title') or row['url'],
                        company=row.get('company') or k.get('company') or '',
                        location=row.get('location_as_stated') or k.get('location'),
                        posted=row.get('posted') or k.get('posted'),
                        source=k.get('source') or 'Live search')
            trainer_buckets.setdefault(_norm_company(item['company']) or item['company'], []).append(item)
            continue
        if row.get('unchecked') and not row.get('local'):   # local=True rows come from Kenya board leads (2026-11-30)
            k = fit_of.get(_url_key(row.get('url')))
            if (not k or (k.get('fit_score') or 0) <= 0 or not UNCHECKED_TITLE_OK.search(row.get('title') or '')
                    or UNCHECKED_TITLE_BAD.search(row.get('title') or '')
                    or (k.get('loc_status') is not None and k.get('loc_status') not in ('kenya', 'worldwide', 'africa'))):
                # 2026-12-03: removing a hand-written unchecked row is no longer silent; it becomes a dropped row.
                if not k:
                    why, code = ('The row was added without being in today\u2019s live-search kept list, so the live '
                                 'filters (location, seniority, fit) could not be confirmed.'), 'other'
                elif k.get('loc_status') not in (None, 'kenya', 'worldwide', 'africa'):
                    why, code = f'Kenya eligibility not confirmed: the live-search location tag is "{k.get("location") or "not stated"}".', 'location'
                else:
                    why, code = fit_drop_reason(k)
                hand_dropped.append(live_drop_row(dict(k or {}, url=row['url'], title=row.get('title') or row['url'],
                                                       company=row.get('company') or (k or {}).get('company'),
                                                       location=row.get('location_as_stated') or (k or {}).get('location'),
                                                       posted=row.get('posted') or (k or {}).get('posted')), why, code))
                continue
        kept_rows.append(row)
    removed_hand = len(pre) - len(kept_rows)
    if removed_hand:
        run['jobs'] = kept_rows
        for i, row in enumerate(run['jobs'], 1):
            row['rank'] = i
    prev_urls = _previous_live_kept_urls(date)
    have_urls, have_ct = _job_keys(run)
    added, auto_dropped = [], list(hand_dropped)
    for r_ in hand_dropped:
        have_urls.add(_url_key(r_['url']))
        k_ = _ct_key(r_.get('company'), r_.get('title'))
        if k_:
            have_ct.add(k_)
    skipped_fit = 0
    try:
        day_before = (dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat()
    except ValueError:
        day_before = date
    already_shown = 0
    for j in live.get('kept') or []:
        if not isinstance(j, dict) or not j.get('url') or not j.get('title'):
            continue
        key = _url_key(j['url'])
        ct = _ct_key(j.get('company'), j.get('title'))
        if key in have_urls or _ct_match(ct, have_ct):
            continue
        if seen_blocks(seen, [j['url']], j.get('company'), j.get('title'), j.get('posted'))[0]:
            already_shown += 1       # shown in an earlier briefing or applied to: the ledger accounts for it
            continue
        if is_ai_trainer_or_annotation_title(j.get('title')):
            trainer_buckets.setdefault(_norm_company(j.get('company')) or (j.get('company') or ''), []).append(j)
            continue

        def drop(reason, code):
            """2026-12-03: a kept role that is not listed always becomes a dropped row with its reason."""
            auto_dropped.append(live_drop_row(j, reason, code))
            have_urls.add(key)
            if ct:
                have_ct.add(ct)
        # 2026-11-26: any never-surfaced role that passes the filters is listed, not only ones first seen
        # today/yesterday (that rule let filter-passing roles disappear without ever being shown).
        st = j.get('loc_status')
        if (st is not None and st not in ('kenya', 'worldwide', 'africa')) or (st is None and not _worldwide_or_kenya(j.get('location'))):
            drop(f'Kenya eligibility not confirmed: the source tag is "{j.get("location") or "not stated"}" '
                 f'and the listing text names neither Kenya, Africa nor worldwide.', 'location')
            continue
        # 2026-11-26: only roles with a positive title fit and a core target title, never blockchain titles
        if (j.get('fit_score') or 0) <= 0 or not UNCHECKED_TITLE_OK.search(j.get('title') or '') \
                or UNCHECKED_TITLE_BAD.search(j.get('title') or ''):
            skipped_fit += 1
            drop(*fit_drop_reason(j))
            continue
        if seen is not None and micro1_repeat(j, seen, date):
            drop('micro1 re-lists a role with the same core title that was shown or applied to in the last 30 days.', 'other')
            continue
        why = ineligible_reason(j.get('title'), j.get('desc'))
        if why:
            drop(f'Not eligible: {why}.', 'requirement')
            continue
        if _desc_locks_out_kenya(j.get('desc')):
            drop('The source tag is worldwide, but the listing text restricts the role to the United States, so Kenya is not eligible.', 'location')
            continue
        row = unchecked_job_from_kept(j)
        row['_fit'] = j.get('fit_score') or 0
        row['_posted'] = j.get('posted') or ''
        added.append(row)
        have_urls.add(key)
        if ct:
            have_ct.add(ct)
    trainer_groups = 0
    trainer_listings = 0
    for _co, group in trainer_buckets.items():
        # de-dupe by URL in case a hand-written row and the live list both named the same listing
        uniq, seen_u = [], set()
        for item in group:
            k = _url_key(item['url'])
            if k in have_urls or k in seen_u:
                continue
            seen_u.add(k); uniq.append(item)
        if not uniq:
            continue
        row = grouped_ai_trainer_drop(uniq)
        auto_dropped.append(row)
        trainer_groups += 1
        trainer_listings += row['grouped_count']
        for co, title, url in _listed_roles(row):
            if url:
                have_urls.add(_url_key(url))
            k = _ct_key(co, title)
            if k:
                have_ct.add(k)
    if auto_dropped:
        run.setdefault('dropped', []).extend(auto_dropped)
    added.sort(key=lambda r: r['_posted'], reverse=True)
    added.sort(key=lambda r: -r['_fit'])          # stable: best fit first, then newest first within a fit
    for r in added:
        r.pop('_fit', None); r.pop('_posted', None)
    if added:
        start = len(run.get('jobs') or [])
        for i, job in enumerate(added, start + 1):
            job['rank'] = i
        run.setdefault('jobs', []).extend(added)
        health = run.setdefault('search_health', {})
        health['fresh_shortlisted'] = health.get('fresh_shortlisted', 0) + len(added)
    bits = [f'added {len(added)} unchecked new role(s)', f'{skipped_fit} with no title fit moved to dropped with a reason',
            f'{already_shown} already shown or applied to (ledger)']
    if removed_hand:
        bits.append(f'removed {removed_hand} hand-written unchecked row(s) below the bar')
    if trainer_listings:
        bits.append(f'{trainer_listings} AI-training/annotation listing(s) at {trainer_groups} company(ies) grouped into dropped')
    if auto_dropped:
        bits.append(f'{len(auto_dropped)} dropped row(s) in total')
    return 'unchecked new roles: ' + '; '.join(bits)



# ---------------------------------------------------------------- screening helpers (added 2026-11-26)
# Unchecked rows need a core target title (fit_score > 0 is checked separately).
UNCHECKED_TITLE_OK = re.compile(
    r'software|developer|full[\s-]?stack|back[\s-]?end|python|javascript|typescript|react|node|django|fastapi|'
    r'\bai\b|llm|machine learning|\bml engineer|automation|forward[\s-]?deployed|solutions? (engineer|consultant)|'
    r'sales engineer|pre-?sales|integration|data analyst|bi analyst|analytics engineer|programmer|web engineer|'   # widened 2026-12-08
    r'data scien|data engineer|mlops|devops|cloud engineer|\bqa\b|quality assurance|test automation|support engineer|technical support|ict officer', re.I)
UNCHECKED_TITLE_BAD = re.compile(r'validator|smart contract|blockchain|solidity|web3|crypto|defi\b|compensation|payroll', re.I)

# Contract AI-training / data-annotation work (Rise Data Labs "AI Training Specialist - …" and the same
# family at any company). Dropped on 1 Dec 2026 as "not an engineering role"; kept out of the cards from 3 Dec.
AI_TRAINER_TITLE = re.compile(
    r'ai[\s-]?training|'
    r'ai[\s-]?trainer|'
    r'for ai[\s-]?training|'
    r'data[\s-]?annotat|'
    r'\bannotat(?:or|ion)s?\b|'
    r'generative ai content review|'
    r'(?:^|[\s\-/])(?:ai )?content reviewer',
    re.I)
AI_TRAINER_DROP_REASON = (
    'Not an engineering role: contract AI-training / data-annotation work, not software or ML engineering. '
    'The same family was dropped on 1 December for this reason.'
)


def is_ai_trainer_or_annotation_title(title):
    """True for AI-training specialist / trainer / data-annotation / AI content-reviewer titles,
    and the same company's contract 'AI Specialist' / 'AI Evaluation' listings that are not
    software or ML engineering roles."""
    t = title or ''
    if AI_TRAINER_TITLE.search(t):
        return True
    # "AI Sound Engineering Trainer" has "AI" and "trainer" but not the phrase "AI trainer"
    if re.search(r'\bai\b', t, re.I) and re.search(r'\btrainers?\b', t, re.I):
        return True
    if re.search(r'ai evaluation|\bai specialist\b|sound engineering specialist', t, re.I):
        # keep real software/ML engineering titles out of this family
        return not re.search(r'software|developer|full[\s-]?stack|machine learning|\bml\b|python|react', t, re.I)
    return False


def _listed_roles(j):
    """(company, title, url) for a row and any also_on members (grouped dropped rows, 2026-12-03)."""
    co = j.get('company') or ''
    out = [(co, j.get('title') or '', j.get('url') or '')]
    for a in j.get('also_on') or []:
        if isinstance(a, dict):
            out.append((a.get('company') or co, a.get('title') or '', a.get('url') or ''))
    return out


def grouped_ai_trainer_drop(jobs):
    """One dropped appendix row for a company's AI-training / data-annotation listings."""
    jobs = sorted((j for j in jobs if j.get('url') and j.get('title')),
                  key=lambda j: (j.get('posted') or '', j['title'], j['url']))
    first, n = jobs[0], len(jobs)
    examples = [j['title'] for j in jobs[:2]]
    if n == 1:
        title = first['title']
    else:
        extra = ' and others' if n > 2 else ''
        title = f'{n} AI training / data-annotation listings (including {", ".join(examples)}{extra})'
    row = live_drop_row(dict(first, title=title), AI_TRAINER_DROP_REASON, 'stack')
    row['grouped'] = n > 1
    row['grouped_count'] = n
    if n > 1:
        row['also_on'] = [dict(url=j['url'], title=j['title'], company=j.get('company') or first.get('company'),
                               posted=j.get('posted')) for j in jobs[1:]]
    return row


# Kenya eligibility: Ben graduated (BSc, Aug 2026) and has about a year of work experience, so student-only
# programmes and "no work experience since graduating" internships are out.
INELIGIBLE_TITLE = re.compile(r'\battachment\b|industrial attachment|\bstudentship\b|\bstudent (intern|internship|programme|program)\b|'
                              r'\bundergraduate (intern|internship|programme|program)\b', re.I)
INELIGIBLE_TEXT = [
    (re.compile(r'should not have (?:undertaken|done|attended|participated in|benefited from) any (?:other )?internship', re.I),
     'requires no previous internship or work experience since graduating'),
    (re.compile(r'(?:not|never) (?:have )?(?:been )?exposed to work ?place experience', re.I),
     'requires no workplace experience since graduating'),
    (re.compile(r'no (?:prior|previous) (?:work|working|internship) experience (?:since|after) graduat', re.I),
     'requires no work experience since graduating'),
    (re.compile(r'letter from (?:your|the) (?:institution|university|college|school)[^.]{0,80}\b(?:student|enrolled)', re.I),
     'student-only programme (needs a letter confirming current enrolment)'),
    (re.compile(r'(?:must|should) be (?:a )?(?:currently )?(?:enrolled|registered|continuing) (?:student|in)', re.I),
     'student-only programme (must be currently enrolled)'),
    (re.compile(r'\bcurrently (?:enrolled|pursuing) (?:in |a )?(?:an? )?(?:undergraduate|degree|bachelor|diploma)', re.I),
     'student-only programme (must be currently enrolled)'),
    (re.compile(r'\b(?:3rd|third|4th|fourth|final)[- ]year (?:university |undergraduate )?students?\b', re.I),
     'student-only programme (final-year students)'),
    (re.compile(r'\bawaiting graduation\b', re.I), 'open only to students or those awaiting graduation'),
    (re.compile(r'\b(?:continuing|current) (?:university |college )?students? only\b', re.I), 'student-only programme'),
]


# Wording that opens a role to graduates as well as students ("currently pursuing or recently completed",
# "including candidates ... awaiting graduation") is removed before the student-only checks (added 2027-01-01).
INCLUSIVE_STUDENT_TEXT = re.compile(r'(?:currently|presently) (?:enrolled|pursuing|studying)[^.;]{0,80}?\bor (?:have )?(?:recently|already) '
                                    r'(?:completed|graduated|finished)|including (?:candidates|those|applicants|students)[^.;]{0,100}?awaiting graduation',
                                    re.I)


def strip_inclusive_student_text(text):
    return INCLUSIVE_STUDENT_TEXT.sub(' ', text or '')


def ineligible_reason(title, text=None):
    """Why Ben is not eligible, from the title and (if available) the posting text; None if nothing found."""
    if INELIGIBLE_TITLE.search(title or ''):
        return 'attachment or student-only programme (from the title)'
    t = strip_inclusive_student_text(' '.join((text or '').split()))
    for rx, why in INELIGIBLE_TEXT:
        if rx.search(t):
            return why
    return None


# Job boards that post other employers' roles under their own name. For these, the real employer is read
# from the posting text, and the role is matched against earlier roles by real employer + title.
AGGREGATOR = re.compile(r'campusbiz|entry-level jobs in kenya|jobs in kenya|jobgether|myjobmag|brightermonday|fuzu|'
                        r'jobwebkenya|careerpoint|kenyajob|corporate staffing|confidential|\bundisclosed\b', re.I)


def is_aggregator(company, url=''):
    return bool(AGGREGATOR.search(company or '')) or 'campusbiz.co.ke' in (url or '')


POSTING_CACHE = '/workspace/job-search-plus/state/posting_text_cache.json'
_UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'


def _fetch_text(url, timeout=20):
    import urllib.request
    u = url
    m = re.search(r'linkedin\.com/jobs/view/(?:[^/?#]*-)?(\d{6,})', url or '')
    if m:   # LinkedIn's public guest endpoint returns the job description without signing in
        u = f'https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{m.group(1)}'
    last = None
    for attempt in range(2):
        try:
            req = urllib.request.Request(u, headers={'User-Agent': _UA, 'Accept': 'text/html,*/*'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                h = r.read(1_500_000).decode('utf-8', 'replace')
            h = re.sub(r'(?is)<script.*?</script>|<style.*?</style>', ' ', h)
            return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', h)).split())
        except Exception as ex:  # noqa: BLE001
            last = ex
            import time as _t
            _t.sleep(3)
    raise last


def posting_text(url, today=None):
    """Plain text of a public posting page (cached per URL for 14 days in POSTING_CACHE); None if unreachable."""
    if not url or not url.lower().startswith('http'):
        return None
    key = _url_key(url)
    try:
        cache = json.load(open(POSTING_CACHE, encoding='utf-8'))
    except (OSError, ValueError):
        cache = {}
    today = today or today_eat()
    hit = cache.get(key)
    if hit and hit.get('text') and (dt.date.fromisoformat(today) - dt.date.fromisoformat(hit['fetched'])).days <= 14:
        return hit['text']
    try:
        text = _fetch_text(url)
    except Exception:  # noqa: BLE001
        return None
    cache[key] = {'fetched': today, 'text': text[:40000]}
    if len(cache) > 600:   # keep the newest 600
        cache = dict(sorted(cache.items(), key=lambda kv: kv[1].get('fetched', ''))[-600:])
    try:
        tmp = POSTING_CACHE + '.tmp'
        json.dump(cache, open(tmp, 'w', encoding='utf-8'))
        os.replace(tmp, POSTING_CACHE)
    except OSError:
        pass
    return text


def _norm_text(t):
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())


def find_repost(job, text, seen):
    """For an aggregator listing: an earlier applied/surfaced role whose employer is named in the posting text
    and whose core title matches. Returns (date, kind, company, title) or None."""
    if not text or seen is None:
        return None
    t_key = _norm_title(job.get('title'))
    if len(t_key) < 4:
        return None
    body = _norm_text(text)
    best = None
    for date, kind, company, title, _url in getattr(seen, 'history', []):
        if is_aggregator(company):
            continue
        c = _norm_company(company)
        st = _norm_title(title)
        if len(c) < 5 or not st:
            continue
        if not _title_match(t_key, st):
            continue
        if c in body and (best is None or kind == 'applied'):
            best = (date, kind, company, title)
    return best


MICRO1_QUAL = re.compile(r'\([^)]*\)|\[[^\]]*\]|\s[-\u2013\u2014|:]\s.*$|\b(remote|global|worldwide|europe|eu|us|usa|uk|'
                         r'latam|emea|apac|india|contract|part[- ]time|full[- ]time)\b', re.I)


def _micro1_title(t):
    return re.sub(r'[^a-z0-9]', '', MICRO1_QUAL.sub(' ', (t or '').lower()))


def micro1_repeat(job, seen, today, days=30):
    """micro1 relists the same role under new IDs (and region suffixes). Match micro1 roles by core title
    against roles applied to or surfaced in the last `days` days."""
    if seen is None or not today:
        return False
    if 'micro1' not in ((job.get('company') or '') + ' ' + (job.get('url') or '')).lower():
        return False
    t = _micro1_title(job.get('title'))
    if len(t) < 4:
        return False
    try:
        cutoff = (dt.date.fromisoformat(today) - dt.timedelta(days=days)).isoformat()
    except ValueError:
        return False
    for date, _kind, company, title, url in getattr(seen, 'history', []):
        if date < cutoff or date >= today:
            continue
        if 'micro1' not in (company + ' ' + url).lower():
            continue
        st = _micro1_title(title)
        if st and _title_match(t, st):
            return True
    return False


def _screen_one(j, seen, today):
    """(kind, reason) for a Kenya/feed role that should be left out, or None."""
    why = ineligible_reason(j.get('title'))
    if why:
        return 'ineligible', why
    text = posting_text(j.get('url'), today)
    why = ineligible_reason(j.get('title'), text)
    if why:
        return 'ineligible', why
    if is_aggregator(j.get('company'), j.get('url')):
        rp = find_repost(j, text, seen)
        if rp:
            date, kind, company, title = rp
            verb = 'applied to' if kind == 'applied' else 'shown'
            return 'repost', f'repost of {company} "{title}" ({verb} {date}); this listing is the same role posted by a job board'
    return None


def screen_kenya_jobs(run, seen=None, today=None):
    """Kenya eligibility and aggregator-repost screen for today's local_jobs and feed_jobs (2026-11-26).
    Kenya jobs that fail move to `dropped` (reason_code requirement / other) so the page says why;
    feed roles move to feed_excluded ('not eligible' / 'repost of an earlier role'). Returns counts."""
    from concurrent.futures import ThreadPoolExecutor
    today = today or run.get('run_date') or today_eat()
    out = {'kenya_ineligible': 0, 'kenya_repost': 0, 'feed_ineligible': 0, 'feed_repost': 0, 'unreadable': 0}
    lj = run.get('local_jobs') or {}
    l_jobs = (lj.get('jobs') or []) if lj.get('status') == 'ok' else []
    f_jobs = run.get('feed_jobs') if isinstance(run.get('feed_jobs'), list) else []
    todo = [j for j in l_jobs + f_jobs if isinstance(j, dict)]
    with ThreadPoolExecutor(4) as ex:
        verdicts = list(ex.map(lambda j: _screen_one(j, seen, today), todo))
    v = {id(j): r for j, r in zip(todo, verdicts)}
    keep_l = []
    have_drop = {_url_key(d.get('url')) for d in run.get('dropped') or [] if d.get('url')}
    for j in l_jobs:
        r = v.get(id(j))
        if not r or not j.get('url'):
            keep_l.append(j)
            continue
        kind, reason = r
        out['kenya_' + kind] += 1
        if _url_key(j['url']) in have_drop:      # same-day rebuild: already recorded
            continue
        have_drop.add(_url_key(j['url']))
        run.setdefault('dropped', []).append(dict(
            url=j['url'], title=j.get('title') or '', company=j.get('company') or '',
            location_as_stated=j.get('location') or 'Kenya', posted=j.get('posted') or None,
            reason=('Not eligible: ' + reason + '.') if kind == 'ineligible' else (reason[0].upper() + reason[1:] + '.'),
            reason_code='requirement' if kind == 'ineligible' else 'other',
            found_via=f"Kenya jobs ({j.get('source') or 'local search'})",
            verified=f'Posting text read automatically, {today}'))
    if l_jobs:
        lj['jobs'] = keep_l
    if f_jobs:
        keep_f = []
        excluded = run.setdefault('feed_excluded', [])
        for j in f_jobs:
            r = v.get(id(j))
            if not r:
                keep_f.append(j)
                continue
            kind, reason = r
            out['feed_' + kind] += 1
            excluded.append({k: j[k] for k in ('title', 'company', 'source', 'url') if j.get(k)}
                            | {'reason': 'not eligible' if kind == 'ineligible' else 'repost of an earlier role'})
        run['feed_jobs'] = keep_f
        if not excluded:
            run.pop('feed_excluded')
    for d in run.get('dropped') or []:
        if d.get('posted') is None:
            d.pop('posted', None)
    return out


def fix_filtered_out(run, live_path=None):
    """counts.filtered_out from today's remote-live file with honest labels (2026-11-26): older_than_window is
    the 7-day window drop, older_than_30_days only the >30-day reposts. Earlier runs summed the two under
    older_than_30_days. Returns a note."""
    date = run.get('run_date')
    path = live_path or os.path.join(REMOTE_LIVE_DIR, f'remote-live-{date}.json')
    try:
        dr = json.load(open(path, encoding='utf-8'))['dropped']
    except (OSError, ValueError, KeyError):
        return 'filtered_out: no live-search file, left as written'
    c = run.setdefault('counts', {})
    c['filtered_out'] = {'older_than_window': dr.get('older_than_window'), 'older_than_30_days': dr.get('repost_over_30d'),
                         'senior_title': dr.get('senior_or_excluded'), 'not_target_role': dr.get('not_target_role'),
                         'location_or_timezone': dr.get('location')}
    c['filtered_out_is_approximate'] = False
    return f'filtered_out set from {os.path.basename(path)}'


def surfaced_urls(run):
    lj = run.get('local_jobs') or {}
    urls = [j['url'] for j in (run.get('jobs') or []) + (run.get('dropped') or []) + (lj.get('jobs') or [])
            if isinstance(j, dict) and j.get('url')]
    return urls + [u for j in (run.get('feed_jobs') or []) if isinstance(j, dict) for u in _feed_urls(j)]


def record_surfaced(run):
    """Append this run's surfaced URLs to reviewed_jobs.txt (skipping ones already listed)."""
    have = set()
    if os.path.exists(REVIEWED_PATH):
        have = {_url_key(l.split('#', 1)[0].strip()) for l in open(REVIEWED_PATH, encoding='utf-8') if l.strip().startswith('http')}
    new = [u for u in surfaced_urls(run) if _url_key(u) not in have and not have.add(_url_key(u))]
    if new:
        with open(REVIEWED_PATH, 'a', encoding='utf-8') as f:
            f.write(f'# surfaced in briefing {run.get("run_date")}\n' + ''.join(u + '\n' for u in new))
    return len(new)


def local_count(run):
    lj = run.get('local_jobs')
    return len(lj['jobs']) if lj and lj.get('status') == 'ok' else None


# ---------------------------------------------------------------- From your feeds (signed-in browser pass)
# Optional run fields, filled by hand each morning from the computerUse pass of Ben's MyJobMag
# personalised feed (https://www.myjobmag.co.ke/personalized) and Fuzu:
#   feed_jobs:   [{title, company, location, source, url, posted, deadline, salary_as_shown, fit_note,
#                  already_applied, also_on: [{source, url, company, title, posted, deadline}]}]
#   feed_health: {"MyJobMag personalised": {pulled, pulled_is_approximate, kept, signed_in, error}, "Fuzu": {...}}
# filter_feed_jobs() (run only for today's run) moves roles already applied to, or already in that
# day's local_jobs, into feed_excluded. Since 2026-11-26 it also leaves out roles shown in any earlier
# briefing (reason 'shown in an earlier briefing'); seen_before is kept only on older runs. Runs without
# feed_jobs render nothing.
FEED_SOURCES = ('MyJobMag personalised', 'Fuzu')
FEED_REASONS = ('already applied', 'already in Kenya jobs', 'duplicate', 'shown in an earlier briefing', 'not eligible',
                'repost of an earlier role', 'closed', 'older than 30 days')   # last two added 2026-11-30 (drop_expired)


def _feed_urls(j):
    return [u for u in [j.get('url')] + [a.get('url') for a in (j.get('also_on') or []) if isinstance(a, dict)] if u]


def _co_match(a, b):
    """Normalised company names equal, or one a prefix of the other (at least 4 chars)."""
    if not a or not b:
        return False
    return a == b or (min(len(a), len(b)) >= 4 and (a.startswith(b) or b.startswith(a)))


def _ct_loose(key, keys):
    if not key:
        return False
    c, t = key
    return any(_co_match(c, sc) and _title_match(t, st) for sc, st in keys)


def applied_keys(path=None):
    """URL keys and (company, title) keys from applied_log.csv. Both column orders are added for
    dated rows, because a few rows were logged as date,company,title."""
    import csv
    path = path or APPLIED_LOG_PATH
    urls, ct = set(), set()
    if not os.path.exists(path):
        return urls, ct
    for row in csv.reader(open(path, encoding='utf-8')):
        if not row or row[0] == 'date':
            continue
        for cell in row:
            if cell.startswith('http'):
                urls.add(_url_key(cell))
        if re.match(r'\d{4}-\d{2}-\d{2}$', row[0]) and len(row) > 2:
            for k in (_ct_key(row[2], row[1]), _ct_key(row[1], row[2])):
                if k:
                    ct.add(k)
        elif len(row) > 1:
            k = _ct_key(row[0], row[1])
            if k:
                ct.add(k)
    return urls, ct


def _earlier_urls(repo, today):
    """{normalised URL: earliest run date} for every URL shown in runs dated before `today`."""
    import glob
    seen = {}
    for f in sorted(glob.glob(os.path.join(repo, 'data', 'runs', '*.json'))):
        d = os.path.basename(f)[:10]
        if d >= today:
            continue
        try:
            r = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError):
            continue
        lj = r.get('local_jobs') or {}
        for j in (r.get('jobs') or []) + (r.get('dropped') or []) + (lj.get('jobs') or []) + (r.get('feed_jobs') or []):
            if isinstance(j, dict):
                for u in _feed_urls(j):
                    seen.setdefault(_url_key(u), d)
    return seen


def filter_feed_jobs(run, repo=None, applied=None):
    """Clean today's feed_jobs in place. Returns {"applied": n, "kenya": n, "duplicate": n, "seen_before": n}."""
    out = {'applied': 0, 'kenya': 0, 'duplicate': 0, 'seen_before': 0}
    if not isinstance(run.get('feed_jobs'), list):
        return out
    a_urls, a_ct = applied if applied is not None else applied_keys()
    lj = run.get('local_jobs') or {}
    l_jobs = (lj.get('jobs') or []) if lj.get('status') == 'ok' else []
    l_urls = {_url_key(j['url']) for j in l_jobs if j.get('url')}
    l_ct = {k for k in (_ct_key(j.get('company'), j.get('title')) for j in l_jobs) if k}
    excluded = run.setdefault('feed_excluded', [])
    have_ex = {(x.get('company', '').lower(), x.get('title', '').lower()) for x in excluded}

    def exclude(j, reason):
        k = (j.get('company', '').lower(), j.get('title', '').lower())
        if k not in have_ex:
            have_ex.add(k)
            excluded.append({k2: j[k2] for k2 in ('title', 'company', 'source', 'url') if j.get(k2)} | {'reason': reason})

    keep, by_url = [], {}
    for j in run['feed_jobs']:
        if not isinstance(j, dict):
            continue
        keys = {_url_key(u) for u in _feed_urls(j)}
        ct = _ct_key(j.get('company'), j.get('title'))
        if j.get('already_applied') or keys & a_urls or _ct_loose(ct, a_ct):
            exclude(j, 'already applied'); out['applied'] += 1
            continue
        if keys & l_urls or _ct_loose(ct, l_ct):
            exclude(j, 'already in Kenya jobs'); out['kenya'] += 1
            continue
        hit = next((by_url[k] for k in keys if k in by_url), None)
        if hit is not None:            # same posting listed twice: merge as also_on
            for u in _feed_urls(j):
                if _url_key(u) not in {_url_key(x) for x in _feed_urls(hit)}:
                    hit.setdefault('also_on', []).append({'source': j.get('source'), 'url': u})
            out['duplicate'] += 1
            continue
        for k in keys:
            by_url[k] = j
        keep.append(j)
    run['feed_jobs'] = keep
    if not excluded:
        run.pop('feed_excluded')
    if repo:
        # 2026-11-26: a feed role already shown in an earlier briefing (any section) is left out, not re-shown
        seen_all = already_surfaced(repo, run.get('run_date', '9999'))
        still = []
        for j in keep:
            # 2026-12-01: unless the recruiter reposted it after the last briefing that showed it
            if seen_blocks(seen_all, _feed_urls(j), j.get('company'), j.get('title'), j.get('posted'))[0]:
                exclude(j, 'shown in an earlier briefing'); out['seen_before'] += 1
                continue
            j['seen_before'] = None
            still.append(j)
        run['feed_jobs'] = keep = still
        if excluded and 'feed_excluded' not in run:
            run['feed_excluded'] = excluded
    return out


def feed_count(run):
    fj = run.get('feed_jobs')
    return len(fj) if isinstance(fj, list) else None


def validate_feed(run):
    """Errors for the optional feed_jobs / feed_health fields."""
    E = []
    fj = run.get('feed_jobs')
    if fj is None:
        return E
    if not isinstance(fj, list):
        return ['feed_jobs must be a list']
    if not isinstance(run.get('feed_health'), dict) or not run['feed_health']:
        E.append('feed_health is required when feed_jobs is present (one entry per source checked)')
    seen = set()
    for i, j in enumerate(fj):
        w = f'feed_jobs[{i}] {j.get("title", "?") if isinstance(j, dict) else "?"}'
        if not isinstance(j, dict):
            E.append(f'{w}: must be an object'); continue
        for k in ('title', 'company', 'source', 'url'):
            if not _text(j.get(k)):
                E.append(f'{w}: missing "{k}"')
        if j.get('source') not in FEED_SOURCES:
            E.append(f'{w}: source must be one of {FEED_SOURCES}')
        if 'already_applied' in j and not isinstance(j['already_applied'], bool):
            E.append(f'{w}: already_applied must be true or false')
        if j.get('already_applied'):
            E.append(f'{w}: already applied; it should have been moved to feed_excluded')
        for a in j.get('also_on') or []:
            if not isinstance(a, dict) or a.get('source') not in FEED_SOURCES:
                E.append(f'{w}: also_on entries need a source from {FEED_SOURCES}')
        for u in _feed_urls(j):
            if not str(u).startswith(('https://', 'http://')):
                E.append(f'{w}: url must be http(s): {u}')
            k = _url_key(u)
            if k in seen:
                E.append(f'{w}: duplicate feed URL {u}')
            seen.add(k)
    for src, h in (run.get('feed_health') or {}).items():
        if src not in FEED_SOURCES:
            E.append(f'feed_health: unknown source {src!r} (use {FEED_SOURCES})')
        if not isinstance(h, dict) or not isinstance(h.get('signed_in'), bool):
            E.append(f'feed_health {src}: signed_in (true/false) is required')
    lj = run.get('local_jobs') or {}
    l_urls = {_url_key(j['url']) for j in (lj.get('jobs') or []) if j.get('url')} if lj.get('status') == 'ok' else set()
    dup = [u for j in fj if isinstance(j, dict) for u in _feed_urls(j) if _url_key(u) in l_urls]
    if dup:
        E.append(f'feed_jobs repeat roles already in local_jobs: {dup}')
    for x in run.get('feed_excluded') or []:
        if x.get('reason') not in FEED_REASONS:
            E.append(f'feed_excluded {x.get("title")}: reason must be one of {FEED_REASONS}')
    return E

# ---------------------------------------------------------------- closed / expired roles (added 2026-11-30)
# On 30 Nov 2026 Riana Infotech's Junior Software Developer stayed in "From your feeds" although Riana's own
# careers post gave a 12 Nov deadline: Fuzu had relisted it with a 7 Dec closing date and nothing compared
# the dates. drop_expired() now runs on today's run and validate_run() rejects any role left on the page
# whose earliest stated closing date has passed, or (Kenya-based and feed roles) whose earliest stated
# posting date is more than 30 days old, or that the same run also lists in dropped as closed/stale.
CHECKS_FROM = '2026-11-30'          # runs dated before this keep validating exactly as they did
EMPLOYER_DEADLINE_FROM = '2026-12-01'
STALE_DAYS = 30
_MONTHS = {m: i for i, m in enumerate(
    ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}
_MON = r'(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?'
_DATE_RES = [
    (re.compile(r'\b(\d{4})-(\d{2})-(\d{2})\b'), lambda m: (int(m[1]), int(m[2]), int(m[3]))),
    (re.compile(r'\b(\d{1,2})(?:st|nd|rd|th)?\s+' + _MON + r',?\s+(\d{4})\b', re.I),
     lambda m: (int(m[3]), _MONTHS[m[2].lower()[:3]], int(m[1]))),
    (re.compile(r'\b' + _MON + r'\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b', re.I),
     lambda m: (int(m[3]), _MONTHS[m[1].lower()[:3]], int(m[2]))),
]
_CLOSE_WORDS = re.compile(r'(?:\bcloses?\b|\bclosing\b(?: date)?|\bdeadline\b|\bapply by\b|applications? close|'
                          r'valid ?through|\bexpires?\b|\bexpiry\b|\bends?\b on)', re.I)
_CLOSE_TEXT_FIELDS = ('posted', 'verified', 'gaps', 'fit', 'fit_note', 'location_as_stated', 'reason')


def parse_dates(text):
    """Every calendar date written in `text` (2026-11-12, 12 Nov 2026, 12th November, 2026, November 12, 2026)."""
    out = []
    for rx, conv in _DATE_RES:
        for m in rx.finditer(text or ''):
            try:
                out.append(dt.date(*conv(m)))
            except (ValueError, KeyError):
                pass
    return out


def closing_dates(j):
    """Closing dates stated for a role: the deadline / employer_deadline fields, also_on deadlines, and any
    date written within 40 characters after "closes", "deadline", "apply by"... in its text fields."""
    out = []
    for k in ('deadline', 'employer_deadline'):
        out += parse_dates(str(j.get(k) or ''))
    for a in j.get('also_on') or []:
        if isinstance(a, dict):
            out += parse_dates(str(a.get('deadline') or ''))
    for k in _CLOSE_TEXT_FIELDS:
        t = j.get(k)
        if not isinstance(t, str):
            continue
        for m in _CLOSE_WORDS.finditer(t):
            out += parse_dates(t[m.end():m.end() + 40])
    return out


def expiry_reason(j, run_date, check_age=True):
    """('closed'|'stale', why) when a role should not be on the page dated `run_date`, else None.
    closed: its earliest stated closing date is before the run date (the employer's earlier deadline wins
    over a job board's later one). stale (only with check_age): the earliest date written in `posted` is
    more than STALE_DAYS before the run, e.g. "Fuzu 2026-11-30 (Zoho req opened 2026-10-28)"."""
    if not isinstance(j, dict) or not DATE_RE.match(str(run_date or '')):
        return None
    rd = to_date(run_date)
    cl = closing_dates(j)
    if cl and min(cl) < rd:
        return 'closed', f'closing date {min(cl).isoformat()} has passed'
    if check_age:
        od = [d for d in parse_dates(str(j.get('posted') or '')) if d <= rd]
        if od and (rd - min(od)).days > STALE_DAYS:
            return 'stale', f'first posted {min(od).isoformat()}, more than {STALE_DAYS} days before this briefing'
    return None


def _job_age_checked(j):
    """Age is checked for Kenya-based shortlist rows; evergreen remote rows are always-open reqs by design."""
    # 2026-12-01: a role whose own posting page, opened today, shows a future deadline is open, however old
    if j.get('page_open_until'):
        return False
    return bool(j.get('local')) and j.get('tier') != 'evergreen'


def _dropped_closed_keys(run):
    urls, cts = set(), set()
    for d in run.get('dropped') or []:
        if isinstance(d, dict) and d.get('reason_code') in ('closed', 'stale'):
            if d.get('url'):
                urls.add(_url_key(d['url']))
            k = _ct_key(d.get('company'), d.get('title'))
            if k:
                cts.add(k)
    return urls, cts


def _in_closed(j, keys):
    urls, cts = keys
    if any(_url_key(u) in urls for u in _feed_urls(j)):
        return True
    return _ct_loose(_ct_key(j.get('company'), j.get('title')), cts)


def expired_entries(run):
    """[(section, entry, kind, why)] for roles still shown that are expired or that dropped lists as closed."""
    date = run.get('run_date')
    closed = _dropped_closed_keys(run)
    out = []
    lj = run.get('local_jobs') or {}
    rows = [('jobs', j, _job_age_checked(j)) for j in run.get('jobs') or []]
    rows += [('local_jobs', j, True) for j in ((lj.get('jobs') or []) if lj.get('status') == 'ok' else [])]
    rows += [('feed_jobs', j, True) for j in (run.get('feed_jobs') if isinstance(run.get('feed_jobs'), list) else [])]
    for sec, j, age in rows:
        if not isinstance(j, dict):
            continue
        r = expiry_reason(j, date, check_age=age)
        if r:
            out.append((sec, j, r[0], r[1]))
        elif _in_closed(j, closed):
            out.append((sec, j, 'closed', 'the same run lists it in dropped as closed'))
    return out


def drop_expired(run):
    """Move expired roles off the page (today's run): jobs and Kenya jobs to dropped (reason_code closed/stale),
    feed roles to feed_excluded ('closed' / 'older than 30 days'). Returns {"jobs": n, "kenya": n, "feed": n}."""
    out = {'jobs': 0, 'kenya': 0, 'feed': 0}
    hits = expired_entries(run)
    if not hits:
        return out
    gone = {id(j) for _, j, _, _ in hits}
    have_drop = {_url_key(d.get('url')) for d in run.get('dropped') or [] if isinstance(d, dict) and d.get('url')}
    for sec, j, kind, why in hits:
        if sec in ('jobs', 'local_jobs'):
            out['jobs' if sec == 'jobs' else 'kenya'] += 1
            if j.get('url') and _url_key(j['url']) in have_drop:
                continue
            if j.get('url'):
                have_drop.add(_url_key(j['url']))
            d = dict(url=j.get('url') or '', title=j.get('title') or '', company=j.get('company') or '',
                     location_as_stated=j.get('location_as_stated') or j.get('location') or 'Kenya',
                     reason=f'{"Closed" if kind == "closed" else "Stale"}: {why}.', reason_code=kind,
                     found_via=j.get('found_via') or f"Kenya jobs ({j.get('source') or 'local search'})",
                     verified=j.get('verified') or f'Dates as stated on the listing, {run.get("run_date")}')
            if j.get('posted'):
                d['posted'] = j['posted']
            run.setdefault('dropped', []).append(d)
        else:
            out['feed'] += 1
            run.setdefault('feed_excluded', []).append(
                {k: j[k] for k in ('title', 'company', 'source', 'url') if j.get(k)}
                | {'reason': 'closed' if kind == 'closed' else 'older than 30 days'})
    run['jobs'] = [j for j in run.get('jobs') or [] if id(j) not in gone]
    for i, j in enumerate(sorted(run['jobs'], key=lambda j: j.get('rank') if isinstance(j.get('rank'), int) else 10**6), 1):
        j['rank'] = i
    lj = run.get('local_jobs') or {}
    if lj.get('status') == 'ok':
        lj['jobs'] = [j for j in lj.get('jobs') or [] if id(j) not in gone]
    if isinstance(run.get('feed_jobs'), list):
        run['feed_jobs'] = [j for j in run['feed_jobs'] if id(j) not in gone]
    return out


def validate_listing_rules(run):
    """Errors for runs dated CHECKS_FROM or later: expired roles still shown, malformed local/hand_checked
    fields and, from EMPLOYER_DEADLINE_FROM, Kenya-based and feed roles without an employer_deadline."""
    E = []
    date = str(run.get('run_date') or '')
    if date < CHECKS_FROM:
        return E
    for sec, j, kind, why in expired_entries(run):
        E.append(f'{sec} {j.get("company", "?")} "{j.get("title", "?")}": {why}; it must not be shown '
                 f'(publish_run.py moves it to dropped / feed_excluded for today\'s run)')
    for i, j in enumerate(run.get('jobs') or []):
        w = f'jobs[{i}] {j.get("title", "?")}'
        if 'local' in j and not isinstance(j['local'], bool):
            E.append(f'{w}: local must be true or false')
        if 'hand_checked' in j and not _text(j['hand_checked']):
            E.append(f'{w}: hand_checked must be a short label such as "Hand-checked 30 Nov"')
        if j.get('unchecked') and j.get('hand_checked'):
            E.append(f'{w}: cannot be both unchecked and hand_checked')
    if date >= EMPLOYER_DEADLINE_FROM:
        need = [('jobs', j) for j in run.get('jobs') or [] if j.get('local') and not j.get('unchecked')]
        need += [('feed_jobs', j) for j in (run.get('feed_jobs') if isinstance(run.get('feed_jobs'), list) else [])]
        for sec, j in need:
            v = _text(j.get('employer_deadline'))
            if not v or not (DATE_RE.match(v) or v.lower().startswith(('not shown', 'none'))):
                E.append(f'{sec} {j.get("company", "?")} "{j.get("title", "?")}": employer_deadline is required '
                         '(YYYY-MM-DD from the employer\'s own page, or "Not shown"); a job board\'s closing date is not enough')
    return E


# ---------------------------------------------------------------- every named role is a card (added 2026-11-30)
# On 30 Nov 2026 the rerun wrote three hand-checked Nairobi roles (Zeraki, Neptune Software, PentaPay x2) into
# method.filtering_summary as "roles ... that this page has no section for" instead of job cards. These checks
# make that a build failure: a role named in the run's prose (or in the chat message) must be a card, a dropped
# row, a feed row / left-out note, or a role already surfaced or applied to before.
ROLE_NOUN = re.compile(r'(?:engineer|developer|analyst|scientist|officer|specialist|manager|intern|internship|designer|'
                       r'architect|consultant|administrator|associate|representative|evaluator|tester|trainee|'
                       r'programmer|technician|executive|coordinator|lead)s?$', re.I)
_CONNECT = {'and', 'of', '&', 'for', '-', '/', 'in'}
_GENERIC = set('''the a an this that these those our your his her their its senior junior mid level entry graduate grad
principal staff head chief lead associate assistant trainee intern internship software engineer engineers developer developers
full stack fullstack frontend front backend back end web mobile ai ml machine learning data database databases analyst analysts
scientist cloud devops platform systems system it ict qa test tester quality product solutions solution sales support
technical field forward deployed python java javascript typescript react node django fastapi flutter go golang rust
remote nairobi kenya kenyan hybrid onsite on site contract full time part i ii iii iv one two three
and of for in & - / roles role jobs job position positions opening openings vacancy vacancies
product agent agents evaluation evaluator evaluators safety applied independent ui ux etl electron js test
scientists consultant consultants specialist specialists officer officers manager managers tester testers designer
architect administrator representative technician executive coordinator programmer analytics bi automation
integration integrations security network infrastructure research llm nlp computer vision mlops
africa african tagged emea worldwide global international'''.split())


def _tok(s):
    return {re.sub(r"[’']s$", '', w) for w in re.findall(r"[a-z0-9][a-z0-9+#’']*", (s or '').lower())}


def role_mentions(text):
    """Capitalised phrases in `text` that end in a role noun, e.g. 'Zeraki AI Engineer',
    'PentaPay Full Stack Developer and ML Engineer'."""
    toks = re.findall(r"[A-Za-z0-9][\w+#’'.&/-]*|[^\sA-Za-z0-9]", text or '')
    out, cur = [], []

    def flush():
        idx = [i for i, t in enumerate(cur) if ROLE_NOUN.search(t.rstrip('.,;:'))]
        if idx:
            out.append(' '.join(cur[:idx[-1] + 1]).rstrip('.,;:'))
        cur.clear()
    for t in toks:
        word = t.rstrip('.,;:')
        if word and (word[0].isupper() or (word[0].isdigit() and cur)):
            cur.append(t)
            if t != word:          # trailing punctuation ends the phrase
                flush()
        elif cur and t.lower() in _CONNECT:
            cur.append(t)
        else:
            flush()
    flush()
    return out


def _known_roles(run, seen=None):
    """(company, title) pairs a mention may refer to: everything in this run plus earlier history."""
    lj = run.get('local_jobs') or {}
    rows = list(run.get('jobs') or []) + list(run.get('dropped') or []) + list(lj.get('jobs') or [])
    rows += list(run.get('feed_jobs') or []) + list(run.get('feed_excluded') or [])
    pairs = [(j.get('company') or '', j.get('title') or '') for j in rows if isinstance(j, dict)]
    if seen is not None:
        pairs += [(c, t) for (_, _, c, t, *_rest) in getattr(seen, 'history', [])]
        pairs += [k for k in getattr(seen, 'ct', ()) if isinstance(k, tuple) and len(k) == 2]
    return pairs


def _co_tokens(c):
    """(distinctive company words, company joined) e.g. 'Neptune Software Ltd' -> ({'neptune'}, 'neptunesoftware')."""
    c = re.sub(r'\([^)]*\)', ' ', (c or '').lower())
    c = _CO_SUFFIX.sub(' ', c)
    return _tok(c) - _GENERIC - {''}, re.sub(r'[^a-z0-9]', '', c)


def _mention_tokens(m):
    words = re.findall(r"[a-z0-9][a-z0-9+#]*", re.sub(r"[’']s\b", '', m.lower()))
    toks = set(words)
    for n in (2, 3):
        toks |= {''.join(words[i:i + n]) for i in range(len(words) - n + 1)}
    return toks, ''.join(words)


def unlisted_mentions(text, run, seen=None):
    """Role mentions in `text` that name an employer and match no card, dropped row, feed row or earlier role."""
    known = []
    for c, t in _known_roles(run, seen):
        cw, cj = _co_tokens(c)
        tt = _tok(t)
        if (cw or len(cj) >= 3) and tt:
            known.append((cw, cj, tt, re.sub(r'[^a-z0-9]', '', (t or '').lower())))
    bad = []
    for m in role_mentions(text):
        mt, joined = _mention_tokens(m)
        if not (set(re.findall(r"[a-z0-9][a-z0-9+#]*", re.sub(r"[’']s\b", '', m.lower()))) - _GENERIC):
            continue                      # no employer-like word ('Python Engineer', 'Senior Data Analyst')
        # the employer must be named (two of its distinctive words, its only one, or its joined name) and the title must match
        ok = any(((cw and len(cw & mt) >= min(2, len(cw))) or (len(cj) >= 3 and cj in joined))
                 and (tt <= mt or len(tt & mt) >= 2 or (len(tj) >= 6 and tj in joined))
                 for cw, cj, tt, tj in known)
        if not ok:
            bad.append(m)
    return bad


def run_prose(run):
    """(where, text) for every free-text field of a run that could name roles outside the cards."""
    out = []
    for k, v in (run.get('method') or {}).items():
        if isinstance(v, str):
            out.append((f'method.{k}', v))
    for s in (run.get('search_health') or {}).get('sources') or []:
        if isinstance(s, dict) and isinstance(s.get('error'), str):
            out.append((f'search_health {s.get("name")}', s['error']))
    for src, h in (run.get('feed_health') or {}).items():
        if isinstance(h, dict) and isinstance(h.get('error'), str):
            out.append((f'feed_health {src}', h['error']))
    for k in ('note', 'notes'):
        if isinstance(run.get(k), str):
            out.append((k, run[k]))
    return out


def validate_mentions(run, seen=None, extra_texts=()):
    """Errors: a role named in the run's prose or in `extra_texts` (e.g. the chat message) that isn't a card."""
    if str(run.get('run_date') or '') < CHECKS_FROM:
        return []
    E = []
    for where, text in list(run_prose(run)) + [(w, t) for w, t in extra_texts]:
        for m in unlisted_mentions(text, run, seen):
            E.append(f'{where} names "{m}", which is not a job card. Add it to jobs (Kenya-based: local=True, '
                     'hand_checked or unchecked=True) or to dropped with a reason, then remove it from the prose')
    return E


def input_coverage(run, inputs, seen=None):
    """Errors for input roles (e.g. today's local-jobs file) that ended up nowhere: not a card, not dropped,
    not in feed_excluded and not already surfaced/applied. `inputs` is a list of dicts with url/company/title."""
    if str(run.get('run_date') or '') < CHECKS_FROM:
        return []
    lj = run.get('local_jobs') or {}
    rows = list(run.get('jobs') or []) + list(run.get('dropped') or []) + list(lj.get('jobs') or [])
    rows += list(run.get('feed_jobs') or []) + list(run.get('feed_excluded') or [])
    urls = {_url_key(u) for j in rows if isinstance(j, dict) for u in _feed_urls(j)}
    cts = {k for k in (_ct_key(j.get('company'), j.get('title')) for j in rows if isinstance(j, dict)) if k}
    E = []
    for j in inputs:
        if not isinstance(j, dict) or not (j.get('url') or j.get('title')):
            continue
        k = _url_key(j['url']) if j.get('url') else None
        ct = _ct_key(j.get('company'), j.get('title'))
        if (k and k in urls) or _ct_loose(ct, cts):
            continue
        if seen is not None and ((k and k in seen) or _ct_match(ct, getattr(seen, 'ct', ()))):
            continue
        E.append(f'input role {j.get("company", "?")} "{j.get("title", "?")}" ({j.get("url", "no url")}) is not on the page '
                 'and not in dropped / feed_excluded')
    return E


def local_jobs_inputs(path, today):
    """Jobs from the teammate's local-jobs file when it is dated `today`, else []."""
    try:
        data = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError):
        return []
    if not isinstance(data, dict) or data.get('date') != today or data.get('example'):
        return []
    return [j for j in data.get('jobs') or [] if isinstance(j, dict)]


# ---------------------------------------------------------------- Kenya board leads (added 2026-11-30)
# job-search-plus/render.py (BrighterMonday, careers watchlist and other Kenya boards) writes out/latest.json.
# Until 30 Nov 2026 nothing carried its Kenya rows onto the page, so roles it found (Zeraki, Neptune Software,
# PentaPay that day) only reached Ben if the run author copied them in by hand, and on 30 Nov they ended up
# in prose. attach_kenya_board_leads() lists every such role that is new to Ben as a Kenya-based card
# (local=True), marked unchecked unless the run already has a hand-checked card for it.
KENYA_LEADS_PATH = '/workspace/job-search-plus/out/latest.json'


def kenya_board_leads(path, date):
    """Kenya rows from render.py's board_jobs section when the file was generated on `date` (EAT), else None."""
    try:
        data = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError):
        return None
    try:
        gen = dt.datetime.fromisoformat(data.get('generated_at')).astimezone(EAT).date().isoformat()
    except (TypeError, ValueError):
        return None
    if gen != date:
        return None
    items = ((data.get('sections') or {}).get('board_jobs') or {}).get('items') or []
    return [i for i in items if isinstance(i, dict) and i.get('url') and i.get('title')
            and (i.get('region') == 'Kenya' or 'kenya' in str(i.get('location') or '').lower())]


KENYA_LIVE_PATH = '/workspace/job-search-plus/out/kenya-live-{}.json'


def kenya_live_leads(date, path=None):
    """Survivors of job-search-plus/live/kenya_live.py for `date` (LinkedIn Nairobi, MyJobMag, Fuzu; every page read,
    every posting opened), shaped like render.py board rows. None when the file is missing."""
    try:
        data = json.load(open(path or KENYA_LIVE_PATH.format(date), encoding='utf-8'))
    except (OSError, ValueError):
        return None
    if data.get('date') != date:
        return None
    return [dict(title=j.get('title'), company=j.get('company') or '', url=j.get('url'), location=j.get('location') or 'Kenya',
                 source=j.get('source'), published_eat=j.get('posted') or '', region='Kenya')
            for j in data.get('jobs') or [] if j.get('url') and j.get('title')]


def attach_kenya_board_leads(run, path=None, seen=None):
    """Add today's new Kenya board roles as unchecked Kenya-based cards. Returns a short note."""
    date = run.get('run_date')
    leads = kenya_board_leads(path or KENYA_LEADS_PATH, date)
    live = kenya_live_leads(date) if path is None else None     # 2026-12-01: full-coverage Kenya search
    if leads is None and live is None:
        return f'Kenya board leads: no render.py output from {date} at {path or KENYA_LEADS_PATH}'
    leads = (leads or []) + (live or [])
    have_urls, have_ct = _job_keys(run)
    for j in run.get('feed_jobs') or []:
        if isinstance(j, dict):
            have_urls |= {_url_key(u) for u in _feed_urls(j)}
            k = _ct_key(j.get('company'), j.get('title'))
            if k:
                have_ct.add(k)
    added = 0
    for i in leads:
        title, company = i['title'], i.get('company') or ''
        if not company and ' \u2014 ' in title:          # careers watchlist rows are "Title \u2014 Company"
            title, company = title.rsplit(' \u2014 ', 1)
        key, ct = _url_key(i['url']), _ct_key(company, title)
        if key in have_urls or _ct_loose(ct, have_ct):
            continue
        if seen_blocks(seen, [i['url']], company, title, i.get('published_eat'))[0]:
            continue
        if ineligible_reason(title) or UNCHECKED_TITLE_BAD.search(title):
            continue
        run.setdefault('jobs', []).append(dict(
            tier='stretch', local=True, unchecked=True, url=i['url'], title=title,
            company=company or '',                # 2026-12-01: enrich_cards() reads it from the posting
            location_as_stated=i.get('location') or 'Kenya (board listing)',
            posted=i.get('published_eat') or 'Not stated', salary_as_shown='Not shown',
            experience_asked='Not read (unchecked)',
            found_via=f'{i.get("source") or "Kenya board"} ({"Kenya live search" if i in (live or []) else "render.py collectors"})',
            verified="Not hand-checked; taken from today's Kenya board collectors only.",
            fit='Passed the Kenya board filters (target-role title, Kenya location). Not opened on the employer page.',
            gaps='Unchecked. Open the posting to confirm it is still open, the deadline and the experience asked.',
            rank=len(run.get('jobs') or []) + 1))
        have_urls.add(key)
        if ct:
            have_ct.add(ct)
        added += 1
    return f'Kenya board leads: {len(leads)} in render.py output, added {added} as unchecked Kenya-based cards'


# ---------------------------------------------------------------- diff


def previous_date(dates, date):
    earlier = [d for d in dates if d < date]
    return max(earlier) if earlier else None


def diff_runs(run, prev):
    """Compare a run's shortlist with the previous run's shortlist by job id."""
    if prev is None:
        return {'prev_date': None, 'new_ids': set(), 'gone': []}
    prev_ids = {j['id'] for j in prev['jobs']}
    cur_ids = {j['id'] for j in run['jobs']}
    dropped_now = {j['id']: j for j in run['dropped']}
    gone = [{'job': j, 'dropped_now': dropped_now.get(j['id'])} for j in prev['jobs'] if j['id'] not in cur_ids]
    return {'prev_date': prev['run_date'], 'new_ids': cur_ids - prev_ids, 'gone': gone}

# ---------------------------------------------------------------- rendering

CSS = r'''
/* ---------- Tokens ---------- */
:root {
  /* Type: two families, six sizes */
  --font-serif: "Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", "URW Palladio L", Georgia, serif;
  --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --fs-sm: 0.875rem;  /* 14px meta */
  --fs-base: 1rem;    /* 16px body */
  --fs-md: 1.125rem;  /* 18px item titles */
  --fs-lg: 1.375rem;  /* 22px group headings */
  --fs-xl: 1.875rem;  /* 30px section headings */
  --fs-xxl: clamp(2.25rem, 1.6rem + 2.6vw, 2.75rem); /* 36-44px masthead */
  --lh-tight: 1.2;
  --lh-body: 1.55;

  /* Space: 4px base */
  --s-1: 4px; --s-2: 8px; --s-3: 12px; --s-4: 16px;
  --s-5: 24px; --s-6: 32px; --s-7: 48px; --s-8: 64px;

  /* Color: warm neutrals + one accent */
  --paper: #fbfaf7;
  --surface: #ffffff;
  --ink: #1b1a17;
  --ink-muted: #57544d;
  --rule: #e2ded5;          /* decorative hairlines */
  --rule-strong: #85817a;   /* control borders, >= 3:1 on paper */
  --rule-jobs: #e3d9c8;     /* hairlines on the warm jobs band */
  --rule-news: #d3dbe2;     /* hairlines on the cool news band */
  --rule-appendix: #d6d3cb; /* hairlines on the appendix band */
  --accent: #1f4e8c;        /* links + primary actions */
  --accent-strong: #163a69; /* hover / pressed */
  --accent-wash: #eef2f8;   /* hover fill on light controls */

  /* Wayfinding colour. Every hue below has one job; all text uses pass AA (>= 4.5:1)
     on every band they appear on. Values are muted (low chroma, ~L35) so they read as
     ink, not decoration. */
  /* Section bands: full-bleed background tints that tell you which part you're in. */
  --band-jobs: #f7f1e6;      /* Jobs section: light warm tint */
  --band-news: #edf2f6;      /* Today in tech: light cool tint */
  --band-appendix: #ecebe6;  /* Dropped roles appendix: quiet neutral */
  /* Section identity: opening rule, eyebrow label, active nav indicator. */
  --sec-jobs: #7a4520;       /* warm umber, pairs with --band-jobs */
  --sec-news: #1f5470;       /* cool deep blue-teal, pairs with --band-news */
  /* Job tiers: heading rule, row marker, filter swatch. */
  --tier-top: #2e6a3e;       /* muted green = strongest match */
  --tier-evergreen: #4a5870; /* slate = always-open, neutral */
  --tier-stretch: #82560e;   /* ochre = reach, proceed with care */
  /* Fit / gaps lead-ins on each role. */
  --fit: var(--tier-top);    /* green = matches his CV (same meaning as Top fit) */
  --gap: #9a3d22;            /* rust = missing skill or requirement */
  /* News groups: one hue per topic, same lightness and low chroma so they harmonise. */
  --news-ai: #3f4c88;        /* indigo: AI and LLMs */
  --news-startups: #1d6561;  /* teal: startups and funding */
  --news-hiring: #6c4570;    /* plum: hiring market */
  --news-kenya: #8a4a2c;     /* terracotta: Kenya fintech */
  /* Kenya jobs section (local search: MyJobMag + LinkedIn, Nairobi roles). */
  --band-local: #f0f2e8;     /* light olive tint, distinct from the warm jobs and cool news bands */
  --sec-local: #4d5a22;      /* olive: opening rule, eyebrow, active nav indicator */
  --rule-local: #d9ddc8;     /* hairlines on the Kenya band */

  --radius: 2px;
  --measure: 68ch;
  --page: 1120px;
  --nav-h: 48px;
}

/* ---------- Base ---------- */
*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font: 400 var(--fs-base)/var(--lh-body) var(--font-sans);
  font-kerning: normal;
}
h1, h2, h3, h4 { font-family: var(--font-serif); line-height: var(--lh-tight); margin: 0; font-weight: 700; }
p, ol, ul, dl, dd { margin: 0; }
ol[role="list"], ul[role="list"] { list-style: none; padding: 0; }
a { color: var(--accent); text-underline-offset: 0.15em; text-decoration-thickness: 1px; }
a:hover { color: var(--accent-strong); text-decoration-thickness: 2px; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.visually-hidden {
  position: absolute !important; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0;
}
.quiet { color: var(--ink-muted); }
.wrap { max-width: var(--page); margin-inline: auto; padding-inline: var(--s-5); }

.skip-link {
  position: absolute; left: var(--s-4); top: calc(-1 * var(--s-8));
  background: var(--ink); color: var(--paper); padding: var(--s-2) var(--s-4); z-index: 20;
}
.skip-link:focus { top: var(--s-2); color: var(--paper); }

/* ---------- Masthead ---------- */
.masthead { padding-block: var(--s-7) var(--s-5); border-bottom: 2px solid var(--ink); }
.masthead .dateline { font-size: var(--fs-sm); font-weight: 600; color: var(--ink-muted); margin-bottom: var(--s-2); }
.masthead h1 { font-size: var(--fs-xxl); letter-spacing: -0.01em; }
.masthead .dek { font-family: var(--font-serif); font-size: var(--fs-lg); line-height: 1.35; margin-top: var(--s-2); }
.masthead .facts { margin-top: var(--s-4); font-size: var(--fs-sm); color: var(--ink-muted); }

/* ---------- Section nav ---------- */
.section-nav {
  position: sticky; top: 0; z-index: 10;
  background: var(--paper); border-bottom: 1px solid var(--rule);
}
.section-nav[data-current="jobs"] { background: var(--band-jobs); }
.section-nav[data-current="news"] { background: var(--band-news); }
.section-nav[data-current="local"] { background: var(--band-local); }
.section-nav ul { display: flex; gap: var(--s-5); height: var(--nav-h); }
.section-nav a {
  display: flex; align-items: center; height: 100%;
  color: var(--ink-muted); font-weight: 600; text-decoration: none;
  border-bottom: 2px solid transparent; margin-bottom: -1px;
}
.section-nav a:hover { color: var(--ink); }
.section-nav a { --sec: var(--accent); }
.section-nav a[data-section="jobs"] { --sec: var(--sec-jobs); }
.section-nav a[data-section="news"] { --sec: var(--sec-news); }
.section-nav a[data-section="local"] { --sec: var(--sec-local); }
.section-nav a[aria-current="true"] { color: var(--sec); border-bottom: 3px solid var(--sec); margin-bottom: -1px; }
.section-nav .n { font-weight: 400; margin-left: var(--s-2); color: var(--ink-muted); }

/* ---------- Sections ---------- */
.section { padding-block: var(--s-7) var(--s-6); scroll-margin-top: var(--nav-h); border-top: 4px solid var(--sec); }
.section-jobs { --sec: var(--sec-jobs); background: var(--band-jobs); padding-bottom: 0; }
.section-news { --sec: var(--sec-news); background: var(--band-news); }
.section-head .eyebrow { font-size: var(--fs-sm); font-weight: 600; color: var(--sec); margin-bottom: var(--s-2); }
.section-head { max-width: var(--measure); margin-bottom: var(--s-5); }
.section-head h2 { color: var(--ink); }
.section-head h2 { font-size: var(--fs-xl); letter-spacing: -0.005em; }
.section-head p { margin-top: var(--s-2); color: var(--ink-muted); }

/* ---------- Controls ---------- */
.section-jobs .controls { border-color: var(--rule-jobs); }
.controls {
  display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between;
  gap: var(--s-4); padding-block: var(--s-4); border-block: 1px solid var(--rule);
}
.filter-group { border: 0; margin: 0; padding: 0; min-width: 0; }
.filter-group legend, .search label { display: block; font-size: var(--fs-sm); font-weight: 600; color: var(--ink-muted); margin-bottom: var(--s-2); padding: 0; }
.segmented { display: flex; flex-wrap: wrap; }
.segmented button {
  font: 600 var(--fs-sm)/1 var(--font-sans);
  min-height: 40px; padding: 0 var(--s-4);
  color: var(--ink); background: var(--surface);
  border: 1px solid var(--rule-strong); border-radius: 0; margin-left: -1px; cursor: pointer;
}
.segmented button:first-child { margin-left: 0; border-radius: var(--radius) 0 0 var(--radius); }
.segmented button:last-child { border-radius: 0 var(--radius) var(--radius) 0; }
.segmented button:hover { background: var(--accent-wash); }
.segmented button:active { background: var(--rule); }
.segmented button[aria-pressed="true"] { background: var(--ink); color: var(--paper); border-color: var(--ink); position: relative; }
.segmented button:focus-visible { position: relative; z-index: 1; }
.segmented .n { font-weight: 400; margin-left: var(--s-1); }
.swatch { display: inline-block; width: 10px; height: 10px; margin-right: var(--s-2); background: var(--tier); flex: none; }
.segmented button { display: inline-flex; align-items: center; }
.segmented button[aria-pressed="true"] .swatch { box-shadow: 0 0 0 1px var(--paper); }
[data-filter="top"], .tier-top, .job[data-tier="top"] { --tier: var(--tier-top); }
[data-filter="evergreen"], .tier-evergreen, .job[data-tier="evergreen"] { --tier: var(--tier-evergreen); }
[data-filter="stretch"], .tier-stretch, .job[data-tier="stretch"] { --tier: var(--tier-stretch); }
.search { flex: 0 1 320px; }
.search input {
  width: 100%; min-height: 40px; padding: 0 var(--s-3);
  font: 400 var(--fs-base)/1 var(--font-sans); color: var(--ink);
  background: var(--surface); border: 1px solid var(--rule-strong); border-radius: var(--radius);
}
.search input::placeholder { color: var(--ink-muted); opacity: 1; }
.search input:focus-visible { outline-offset: 0; border-color: var(--accent); }
.result-status { font-size: var(--fs-sm); color: var(--ink-muted); padding-top: var(--s-4); }

/* ---------- Job tiers & rows ---------- */
.tier { margin-top: var(--s-6); }
.tier-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: var(--s-1) var(--s-4); padding: var(--s-2) 0 var(--s-3) var(--s-3); border-left: 6px solid var(--tier); border-bottom: 2px solid var(--tier); }
.tier-head h3 { font-size: var(--fs-lg); color: var(--tier); }
.tier-head .count { font-family: var(--font-sans); font-size: var(--fs-base); font-weight: 400; color: var(--ink-muted); margin-left: var(--s-1); }
.tier-head p { font-size: var(--fs-sm); color: var(--ink-muted); }
.section-jobs .job { border-bottom-color: var(--rule-jobs); }
.job {
  display: grid; grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr) 176px;
  gap: var(--s-6); padding-block: var(--s-5); border-bottom: 1px solid var(--rule);
}
.job-title { font-size: var(--fs-md); }
.tier-tag { display: flex; align-items: center; font-size: var(--fs-sm); font-weight: 600; color: var(--tier); margin-bottom: var(--s-2); }
.job-company { font-weight: 600; color: var(--ink-muted); margin-top: var(--s-1); margin-bottom: var(--s-3); }
.job-note + .job-note { margin-top: var(--s-2); }
.job-note strong { font-weight: 700; }
.note-fit strong { color: var(--fit); }
.note-gap strong { color: var(--gap); }
.note-fit, .note-gap { padding-left: var(--s-3); border-left: 2px solid var(--note); }
.note-fit { --note: var(--fit); }
.note-gap { --note: var(--gap); }
.job-facts { display: grid; gap: var(--s-2); font-size: var(--fs-sm); align-content: start; }
.job-facts div { display: grid; grid-template-columns: 88px minmax(0, 1fr); gap: var(--s-3); }
.job-facts dt { font-weight: 600; color: var(--ink-muted); }
.job-action { display: flex; flex-direction: column; gap: var(--s-3); align-items: stretch; }
.button {
  display: inline-flex; align-items: center; justify-content: center;
  min-height: 40px; padding: 0 var(--s-4);
  font-weight: 600; font-size: var(--fs-sm); text-decoration: none;
  color: var(--surface); background: var(--accent); border: 1px solid var(--accent); border-radius: var(--radius);
}
.button:hover { color: var(--surface); background: var(--accent-strong); border-color: var(--accent-strong); text-decoration: none; }
.button:active { background: var(--ink); border-color: var(--ink); }
.job-source { font-size: var(--fs-sm); color: var(--ink-muted); }

.empty { padding-block: var(--s-5) 0; }
.empty p + p { margin-top: var(--s-2); }
.link-button {
  font: inherit; color: var(--accent); background: none; border: 0; padding: 0;
  text-decoration: underline; text-underline-offset: 0.15em; cursor: pointer;
}
.link-button:hover { color: var(--accent-strong); text-decoration-thickness: 2px; }

/* ---------- Dropped roles ---------- */
.appendix { background: var(--band-appendix); border-top: 1px solid var(--rule-strong); margin-top: var(--s-7); padding-block: var(--s-2) var(--s-5); }
.dropped { scroll-margin-top: var(--nav-h); }
.dropped summary {
  display: grid; grid-template-columns: 1ch auto minmax(0, 1fr); align-items: baseline; gap: var(--s-1) var(--s-3); padding-block: var(--s-4);
  cursor: pointer; list-style: none;
}
.dropped summary::-webkit-details-marker { display: none; }
.dropped summary::before { content: "+"; font-family: var(--font-sans); font-weight: 600; width: 1ch; color: var(--ink-muted); }
.dropped[open] summary::before { content: "\2212"; }
.dropped summary h3 { font-size: var(--fs-lg); display: inline; }
.dropped summary span { font-size: var(--fs-sm); color: var(--ink-muted); }
.dropped table { width: 100%; border-collapse: collapse; font-size: var(--fs-sm); }
.dropped th, .dropped td { text-align: left; vertical-align: top; padding: var(--s-3) var(--s-4) var(--s-3) 0; border-top: 1px solid var(--rule-appendix); }
.dropped thead th { font-weight: 600; color: var(--ink-muted); border-top: 0; padding-top: 0; }
.dropped tbody th { font-weight: 600; }
.dropped td:last-child, .dropped th:last-child { padding-right: 0; }

/* ---------- News ---------- */
.news-group { display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: var(--s-6); padding-block: var(--s-5); border-top: 3px solid var(--group); }
.news-group h3 { font-size: var(--fs-lg); color: var(--group); }
.ng-ai { --group: var(--news-ai); }
.ng-startups { --group: var(--news-startups); }
.ng-hiring { --group: var(--news-hiring); }
.ng-kenya { --group: var(--news-kenya); }
.stories { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 var(--s-6); }
.story { padding-bottom: var(--s-5); max-width: var(--measure); }
.story:nth-child(n+3) { padding-top: var(--s-5); border-top: 1px solid var(--rule-news); }
.story-title { font-size: var(--fs-md); margin-bottom: var(--s-2); }
.story-title a { color: var(--ink); text-decoration: none; }
.story-title a:hover { color: var(--accent); text-decoration: underline; }
.story p + p { margin-top: var(--s-2); }
.story-meta { font-size: var(--fs-sm); color: var(--ink-muted); }

/* ---------- Footer ---------- */
.site-footer { border-top: 2px solid var(--ink); background: var(--paper); padding-block: var(--s-6) var(--s-7); font-size: var(--fs-sm); color: var(--ink-muted); }
.site-footer h2 { font-size: var(--fs-lg); color: var(--ink); margin-bottom: var(--s-3); }
.site-footer dl { display: grid; grid-template-columns: 140px minmax(0, 1fr); gap: var(--s-2) var(--s-5); max-width: 880px; }
.site-footer dt { font-weight: 600; color: var(--ink); }

/* ---------- Responsive ---------- */
@media (max-width: 960px) {
  .job { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
  .job-main { grid-column: 1 / -1; }
  .news-group { grid-template-columns: 1fr; gap: var(--s-4); }
}
@media (max-width: 640px) {
  .wrap { padding-inline: var(--s-4); }
  .masthead { padding-block: var(--s-6) var(--s-4); }
  .section { padding-block: var(--s-6) var(--s-5); }
  .controls { flex-direction: column; align-items: stretch; }
  .search { flex-basis: auto; }
  .segmented button { flex: 1 1 auto; padding: 0 var(--s-3); }
  .job { grid-template-columns: 1fr; gap: var(--s-4); }
  .stories { grid-template-columns: 1fr; }
  .story:nth-child(n+2) { padding-top: var(--s-5); border-top: 1px solid var(--rule-news); }
  .dropped thead { display: none; }
  .dropped tr { display: block; padding-block: var(--s-3); border-top: 1px solid var(--rule-appendix); }
  .dropped th, .dropped td { display: block; border: 0; padding: 0; }
  .dropped td { color: var(--ink-muted); }
  .dropped td[data-label="Reason"] { color: var(--ink); margin-top: var(--s-1); }
  .site-footer dl { grid-template-columns: 1fr; gap: var(--s-1); }
  .dropped summary span { grid-column: 2 / -1; }
  .site-footer dd + dt { margin-top: var(--s-3); }
}
@media print {
  .section-nav, .controls, .skip-link { display: none; }
  .job, .story { break-inside: avoid; }
}
/* ---------- Run history (existing tokens only) ---------- */
.section-nav .nav-aside { margin-left: auto; }
.section-nav .nav-aside a { font-size: var(--fs-sm); font-weight: 400; }
.section-nav .nav-aside a:hover { text-decoration: underline; }
.section-nav a[aria-current="page"] { color: var(--ink); border-bottom: 3px solid var(--ink); }
.masthead .facts + .facts { margin-top: var(--s-1); }
.new-tag {
  margin-left: var(--s-2); padding: 0 var(--s-1);
  font-size: var(--fs-sm); font-weight: 600; line-height: var(--lh-body);
  color: var(--accent); border: 1px solid var(--accent); border-radius: var(--radius);
}
.gone { margin-top: var(--s-6); padding-top: var(--s-4); border-top: 1px solid var(--rule-jobs); scroll-margin-top: var(--nav-h); }
.gone h3 { font-size: var(--fs-md); }
.gone > p { margin-top: var(--s-1); font-size: var(--fs-sm); color: var(--ink-muted); }
.gone ul { display: grid; gap: var(--s-2); margin-top: var(--s-3); font-size: var(--fs-sm); }
.gone li .quiet { display: block; }
.section-archive { --sec: var(--ink); background: var(--paper); border-top: 0; }
.runs { width: 100%; border-collapse: collapse; }
.runs th, .runs td { text-align: left; vertical-align: baseline; padding: var(--s-3) var(--s-4) var(--s-3) 0; border-top: 1px solid var(--rule); }
.runs thead th { font-size: var(--fs-sm); font-weight: 600; color: var(--ink-muted); border-top: 0; padding-top: 0; }
.runs .num { text-align: right; font-variant-numeric: tabular-nums; }
.runs td:last-child, .runs th:last-child { padding-right: 0; text-align: right; }
.runs tbody tr:last-child > * { border-bottom: 1px solid var(--rule); }
.runs tbody th { font-family: var(--font-serif); font-size: var(--fs-md); font-weight: 700; }
.runs .latest { margin-left: var(--s-2); font-family: var(--font-sans); font-size: var(--fs-sm); font-weight: 400; color: var(--ink-muted); }
.runs .data-link { font-size: var(--fs-sm); }
@media (max-width: 640px) {
  .runs thead { display: none; }
  .runs tr { display: flex; flex-wrap: wrap; gap: var(--s-1) var(--s-4); padding-block: var(--s-3); border-top: 1px solid var(--rule); }
  .runs tbody tr:last-child { border-bottom: 1px solid var(--rule); }
  .runs th, .runs td, .runs tbody tr:last-child > * { display: block; border: 0; padding: 0; text-align: left; }
  .runs tbody th, .runs td:last-child { flex: 0 0 100%; text-align: left; }
  .runs td.num { font-size: var(--fs-sm); white-space: nowrap; }
  .runs td.num::before { content: attr(data-label) " "; color: var(--ink-muted); }
}
/* ---------- Kenya jobs (local search) ---------- */
.section-local { --sec: var(--sec-local); background: var(--band-local); }
.local-note { max-width: var(--measure); margin-bottom: var(--s-4); padding-left: var(--s-3); font-size: var(--fs-sm); color: var(--ink-muted); border-left: 2px solid var(--note, var(--rule-strong)); }
.local-error { --note: var(--gap); }
.local-example { --note: var(--sec-local); }
.local-empty { max-width: var(--measure); padding-block: var(--s-2) var(--s-1); }
.local-jobs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 var(--s-6); border-top: 1px solid var(--rule-local); }
.local-job { padding-block: var(--s-4); border-bottom: 1px solid var(--rule-local); max-width: var(--measure); }
.local-title { font-size: var(--fs-md); }
.local-title a { color: var(--ink); text-decoration: none; }
.local-title a:hover { color: var(--accent); text-decoration: underline; }
.local-company { font-weight: 600; color: var(--ink-muted); margin-top: var(--s-1); }
.local-meta { font-size: var(--fs-sm); color: var(--ink-muted); margin-top: var(--s-1); }
.local-fit { margin-top: var(--s-2); }
.local-title .quiet { font: 400 var(--fs-sm)/var(--lh-body) var(--font-sans); }
/* ---------- From your feeds (inside the Kenya band; existing tokens only) ---------- */
.feeds { margin-top: var(--s-6); padding-top: var(--s-4); border-top: 2px solid var(--sec-local); scroll-margin-top: var(--nav-h); }
.feeds-head { max-width: var(--measure); margin-bottom: var(--s-4); }
.feeds-head h3 { font-size: var(--fs-lg); color: var(--ink); }
.feeds-head p { margin-top: var(--s-2); color: var(--ink-muted); }
.feed-job { padding-block: var(--s-4); border-bottom: 1px solid var(--rule-local); max-width: var(--measure); }
.section-nav .nav-short { display: none; }
@media (max-width: 640px) {
  .local-jobs { grid-template-columns: 1fr; }
  /* Four nav items: short labels on phones so "Past briefings" stays visible. */
  .section-nav ul { gap: var(--s-4); }
  .section-nav li { flex: none; }
  .section-nav .nav-short { display: inline; }
  .section-nav .nav-full {
    position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
    overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0;
  }
}
'''

JS = r'''
(function () {
  var jobs = [].slice.call(document.querySelectorAll('.job'));
  var groups = [].slice.call(document.querySelectorAll('.tier'));
  var buttons = [].slice.call(document.querySelectorAll('.segmented button'));
  var input = document.getElementById('job-search');
  var status = document.getElementById('result-status');
  var empty = document.getElementById('empty');
  var emptyText = document.getElementById('empty-text');
  var labels = { all: '', top: 'Top fit', evergreen: 'Evergreen', stretch: 'Stretch' };
  var filter = 'all';

  function apply() {
    var term = input.value.trim().toLowerCase();
    var shown = 0;
    jobs.forEach(function (job) {
      var match = (filter === 'all' || job.dataset.tier === filter) &&
                  (!term || job.dataset.search.indexOf(term) !== -1);
      job.hidden = !match;
      if (match) shown++;
    });
    groups.forEach(function (g) {
      g.hidden = !g.querySelector('.job:not([hidden])');
    });
    var scope = filter === 'all' ? '' : ' in ' + labels[filter];
    var query = term ? ' matching \u201c' + input.value.trim() + '\u201d' : '';
    status.textContent = shown === jobs.length ? 'All ' + jobs.length + ' roles'
      : shown + ' of ' + jobs.length + ' roles' + scope + query;
    empty.hidden = shown !== 0;
    if (shown === 0) emptyText.textContent = term
      ? 'Nothing matches that search' + scope + '. Try a broader term, such as a language or company name.'
      : 'No roles in this group.';
  }

  function setFilter(value) {
    filter = value;
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.filter === value)); });
    apply();
  }

  buttons.forEach(function (b) {
    b.addEventListener('click', function () { setFilter(b.dataset.filter); });
  });
  input.addEventListener('input', apply);
  input.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && input.value) { input.value = ''; apply(); }
  });
  document.getElementById('clear-filters').addEventListener('click', function () {
    input.value = '';
    setFilter('all');
    input.focus();
  });

  // Section nav: mark the section currently in view.
  var navLinks = [].slice.call(document.querySelectorAll('.section-nav a'));
  var sections = [].slice.call(document.querySelectorAll('main > .section[data-section]'));
  function markCurrent() {
    var atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4;
    var current = 'jobs';
    sections.forEach(function (s) {
      if (s.getBoundingClientRect().top <= window.innerHeight * 0.4) current = s.dataset.section;
    });
    if (atEnd && sections.length) current = sections[sections.length - 1].dataset.section;
    document.querySelector('.section-nav').setAttribute('data-current', current);
    navLinks.forEach(function (a) {
      if (a.dataset.section === current) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
  }
  window.addEventListener('scroll', markCurrent, { passive: true });
  window.addEventListener('hashchange', markCurrent);
  markCurrent();
  apply();
})();
'''


def _head(title, description):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<link rel="icon" href="data:,">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<style>{CSS}</style>
</head>
<body>'''


def _job_row(j, new_ids, prev_date):
    sal = (j.get('salary_as_shown') or '').strip()
    sal_html = e(sal) if sal and sal.lower() != 'not shown' else '<span class="quiet">Not shown</span>'
    search = ' '.join([j['title'], j['company'], j['location_as_stated'], j['experience_asked'], j['fit'], j['gaps']]).lower()
    new = ''
    if j['id'] in new_ids:
        new = f'<span class="new-tag">New<span class="visually-hidden"> since the {day_month(to_date(prev_date))} briefing</span></span>'
    unchecked = ' <span class="quiet">Unchecked</span>' if j.get('unchecked') else ''
    if j.get('hand_checked'):   # 2026-11-30: e.g. "Hand-checked 30 Nov"
        unchecked += f' <span class="quiet">{e(j["hand_checked"])}</span>'
    if j.get('reposted'):       # 2026-12-01: shown before, reposted by the recruiter since
        unchecked += f' <span class="quiet">{e(j["reposted"])}</span>'
    return f'''
        <li class="job" data-tier="{j['tier']}" data-id="{j['id']}" data-search="{e(search)}">
          <div class="job-main">
            <p class="tier-tag"><span class="swatch" aria-hidden="true"></span>{TIER_NAME[j['tier']]}{new}{unchecked}</p>
            <h4 class="job-title">{e(j['title'])}</h4>
            <p class="job-company">{e(j['company'])}</p>
            <p class="job-note note-fit"><strong>Fit.</strong> {e(j['fit'])}</p>
            <p class="job-note note-gap"><strong>Gaps.</strong> {e(j['gaps'])}</p>
          </div>
          <dl class="job-facts">
            <div><dt>Location</dt><dd>{e(j['location_as_stated'])}</dd></div>
            <div><dt>Posted</dt><dd>{e(j['posted'])}</dd></div>
            <div><dt>Salary</dt><dd>{sal_html}</dd></div>
            <div><dt>Experience</dt><dd>{e(j['experience_asked'])}</dd></div>
          </dl>
          <div class="job-action">
            <a class="button" href="{e(j['url'])}" target="_blank" rel="noopener noreferrer">View posting{NEWTAB}</a>
            <p class="job-source">Found via {e(j['found_via'])}. Verified: {e(j['verified'])}.</p>
          </div>
        </li>'''


def _gone_html(d):
    if not d['prev_date'] or not d['gone']:
        return ''
    pd = day_month(to_date(d['prev_date']))
    lis = []
    for g in d['gone']:
        j, now = g['job'], g['dropped_now']
        status = f'Dropped this run: {e(now["reason"])}.' if now else 'Not found in this run\u2019s search.'
        lis.append(f'''
          <li><a href="{e(j['url'])}" target="_blank" rel="noopener noreferrer">{e(j['title'])}{NEWTAB}</a>, {e(j['company'])}.
            <span class="quiet">Was {TIER_NAME[j['tier']]} on {pd}. {status}</span></li>''')
    return f'''
      <section class="gone" id="gone" aria-labelledby="gone-heading">
        <h3 id="gone-heading">No longer listed since {pd}</h3>
        <p>On the {pd} shortlist, but not on this one.</p>
        <ul role="list">{''.join(lis)}
        </ul>
      </section>'''


def _local_time(iso):
    try:
        t = dt.datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return ''
    if t.utcoffset() is not None:
        t = t.astimezone(EAT)
    return t.strftime('%I:%M %p').lstrip('0') + ' EAT'


def _local_item(j):
    title = e(j.get('title') or 'Untitled posting')
    if j.get('url'):
        link = f'<a href="{e(j["url"])}" target="_blank" rel="noopener noreferrer">{title}{NEWTAB}</a>'
    else:
        link = f'{title} <span class="quiet">(no link given)</span>'
    meta = [e(x) for x in (j.get('location'), j.get('source')) if x]
    if j.get('posted'):
        meta.append(f'Posted {e(j["posted"])}')
    out = [f'\n          <li class="local-job">', f'\n            <h3 class="local-title">{link}</h3>']
    if j.get('company'):
        out.append(f'\n            <p class="local-company">{e(j["company"])}</p>')
    if meta:
        out.append(f'\n            <p class="local-meta">{" · ".join(meta)}</p>')
    if j.get('reposted'):
        out.append(f'\n            <p class="local-meta">{e(j["reposted"])}.</p>')
    if j.get('fit_note'):
        out.append(f'\n            <p class="local-fit"><strong>Fit:</strong> {e(j["fit_note"])}</p>')
    if _text(j.get('gap_note')):
        out.append(f'\n            <p class="local-fit local-gap"><strong>Gaps:</strong> {e(j["gap_note"])}</p>')
    out.append('\n          </li>')
    return ''.join(out)


def kenya_entries(cards, local_rows):
    """The "Roles in Nairobi" list order: Kenya-based job cards and the local search's rows, Strong fit first
    (fit_group, 2026-12-01), keeping the existing order inside each group. Rows are not modified."""
    tagged = [('card', j) for j in cards] + [('local', j) for j in local_rows or []]
    strong = lambda kj: (kj[1].get('fit_group') or fit_group(kj[1])) == 'strong'   # noqa: E731
    return [kj for kj in tagged if strong(kj)] + [kj for kj in tagged if not strong(kj)]


def _local_html(lj, part, feeds='', cards=()):
    """The Kenya jobs section, rendered only from the run's local_jobs snapshot, followed by the
    optional 'From your feeds' block (feeds). lj is None when only feeds exist. cards are the run's Kenya-based
    job cards (local=True, from 1 Dec 2026); they head the same "Roles in Nairobi" list."""
    card_items = ''.join(_kenya_card_item(j) for _, j in kenya_entries(cards, []))
    n_cards = len(cards)
    cards_from = f'{plural(n_cards, "role")} from the Kenya job boards and careers pages (each posting opened today unless marked Unchecked)'

    head = f'''
      <header class="section-head">
        <p class="eyebrow">Part {part}: Kenya jobs</p>
        <h2 id="kenya-heading">Roles in Nairobi</h2>'''
    cards_list = f'''
      <ol class="local-jobs" role="list">{card_items}
      </ol>''' if card_items else ''
    if lj is None:
        body = (f'\n        <p>{cards_from}. Each links to its own posting.</p>' if n_cards else '') + '\n      </header>' + cards_list
    elif lj.get('status') != 'ok':
        body = (f'\n        <p>{cards_from}. Each links to its own posting.</p>' if n_cards else '') + f'''
      </header>
      <p class="local-empty">{LOCAL_NOT_RUN}</p>{cards_list}'''
    else:
        jobs = lj['jobs']
        srcs = e(join_and(lj['sources_checked']))
        at = _local_time(lj.get('generated_at'))
        when = f' at {at}' if at else ''
        if jobs:
            frm = f' from {srcs}' if srcs else ''
            intro = f'{plural(len(jobs), "role")}{frm}, found by the local search{when}. Each links to its own posting.'
            if n_cards:
                intro = (f'{plural(len(jobs) + n_cards, "role")}: {cards_from}, and {len(jobs)}{frm} found by the local '
                         f'search{when}. Each links to its own posting.')
        else:
            intro = f'The local search ran{when}' + (f' on {srcs}' if srcs else '') + ' and found no Nairobi roles today.'
            if n_cards:
                intro = f'{cards_from}. ' + intro
        notes = ''
        if lj.get('example'):
            notes += '\n      <p class="local-note local-example">Example data for a local test, not a real search.</p>'
        for err in lj.get('errors', []):
            if err['source']:
                msg = f' ({e(err["message"])})' if err['message'] else ''
                notes += f'\n      <p class="local-note local-error">{e(err["source"])} reported a problem this morning{msg}, so some of its roles may be missing.</p>'
            else:
                notes += f'\n      <p class="local-note local-error">A source reported a problem this morning: {e(err["message"])}</p>'
        lst = ''
        if jobs or card_items:
            items = ''.join(_kenya_card_item(j) if kind == 'card' else _local_item(j) for kind, j in kenya_entries(cards, jobs))
            lst = f'''
      <ol class="local-jobs" role="list">{items}
      </ol>'''
        body = f'''
        <p>{intro}</p>
      </header>{notes}{lst}'''
    return f'''
  <section id="kenya" class="section section-local" data-section="local" aria-labelledby="kenya-heading" tabindex="-1">
    <div class="wrap">{head}{body}{feeds}
    </div>
  </section>
'''


def _feed_date(s):
    s = _text(s)
    if DATE_RE.match(s):
        try:
            return short_date(to_date(s))
        except ValueError:
            return s
    return s


def _feed_item(j):
    title = e(j['title'])
    link = f'<a href="{e(j["url"])}" target="_blank" rel="noopener noreferrer">{title}{NEWTAB}</a>'
    meta = [e(x) for x in (_text(j.get('location')), _text(j.get('source'))) if x]
    if _text(j.get('posted')):
        meta.append(f'Posted {e(_feed_date(j["posted"]))}')
    if _text(j.get('deadline')):
        meta.append(f'Closes {e(_feed_date(j["deadline"]))}')
    out = [f'\n          <li class="feed-job" data-source="{e(j["source"])}">',
           f'\n            <h4 class="local-title">{link}</h4>',
           f'\n            <p class="local-company">{e(j["company"])}</p>']
    if meta:
        out.append(f'\n            <p class="local-meta">{" · ".join(meta)}</p>')
    sal = _text(j.get('salary_as_shown'))
    if sal and sal.lower() != 'not shown':
        out.append(f'\n            <p class="local-meta">Salary: {e(sal)}</p>')
    for a in j.get('also_on') or []:
        bits = [e(_text(a.get('company')))] if _text(a.get('company')) else []
        if _text(a.get('posted')):
            bits.append(f'posted {e(_feed_date(a["posted"]))}')
        if _text(a.get('deadline')):
            bits.append(f'closes {e(_feed_date(a["deadline"]))}')
        extra = f' ({", ".join(bits)})' if bits else ''
        out.append(f'\n            <p class="local-meta">Also on {e(a["source"])}: '
                   f'<a href="{e(a["url"])}" target="_blank" rel="noopener noreferrer">same role on {e(a["source"])}{NEWTAB}</a>{extra}.</p>')
    if j.get('seen_before'):
        try:
            sb = day_month(to_date(j['seen_before']))
        except ValueError:
            sb = j['seen_before']
        out.append(f'\n            <p class="local-meta">Also listed in the {e(sb)} briefing.</p>')
    if j.get('reposted'):
        out.append(f'\n            <p class="local-meta">{e(j["reposted"])}.</p>')
    if _text(j.get('fit_note')):
        out.append(f'\n            <p class="local-fit"><strong>Fit:</strong> {e(j["fit_note"])}</p>')
    if _text(j.get('gap_note')):
        out.append(f'\n            <p class="local-fit local-gap"><strong>Gaps:</strong> {e(j["gap_note"])}</p>')
    out.append('\n          </li>')
    return ''.join(out)


def _feed_html(run):
    """'From your feeds': roles from the signed-in browser pass of MyJobMag personalised and Fuzu."""
    fj = run.get('feed_jobs')
    if not isinstance(fj, list):
        return ''
    health = run.get('feed_health') or {}
    srcs = [s for s in FEED_SOURCES if s in health] + [s for s in health if s not in FEED_SOURCES]

    def pulled(h):
        n = h.get('pulled')
        return '' if not isinstance(n, int) else (f'about {n:,}' if h.get('pulled_is_approximate') else f'{n:,}')
    parts = []
    for s in srcs:
        h = health[s]
        bits = [f'{pulled(h)} pulled' if pulled(h) else '', f'{h["kept"]} kept' if isinstance(h.get('kept'), int) else '']
        bits = [b for b in bits if b]
        parts.append(e(s) + (f' ({", ".join(bits)})' if bits else ''))
    checked = f' Checked in the signed-in browser: {join_and(parts)}.' if parts else ''
    if fj:
        intro = (f'{plural(len(fj), "role")} from Ben\u2019s own job feeds that aren\u2019t in the Kenya jobs above '
                 f'and that he hasn\u2019t applied to.{checked}')
    else:
        intro = ('No new roles from Ben\u2019s own job feeds today after removing ones already applied to '
                 f'or already listed above.{checked}')
    notes = ''
    for s in srcs:
        h = health[s]
        if h.get('signed_in') is False or _text(h.get('error')):
            why = 'wasn\u2019t signed in' if h.get('signed_in') is False else 'reported a problem'
            msg = f' ({e(_text(h.get("error")))})' if _text(h.get('error')) else ''
            notes += (f'\n      <p class="local-note local-error feed-error">{e(s)} {why} this morning{msg}, '
                      'so some of its roles may be missing.</p>')
    ex = run.get('feed_excluded') or []
    if ex:
        groups = []
        for reason, label in (('already applied', 'already applied'), ('already in Kenya jobs', 'already in the Kenya jobs above'), ('duplicate', 'duplicates'),
                              ('shown in an earlier briefing', 'shown in an earlier briefing'), ('not eligible', 'not eligible'),
                              ('repost of an earlier role', 'reposts of earlier roles'),
                              ('closed', 'closed or past the employer\u2019s deadline'), ('older than 30 days', 'first posted over 30 days ago')):
            names = [e(f'{x.get("company", "")} {x.get("title", "")}'.strip()) for x in ex if x.get('reason') == reason]
            if names:
                groups.append(f'{join_and(names)} ({label})')
        notes += f'\n      <p class="local-note feed-excluded">Left out: {"; ".join(groups)}.</p>'
    lst = ''
    if fj:
        items = ''.join(_feed_item(j) for j in fj)
        lst = f'\n      <ol class="local-jobs feed-jobs" role="list">{items}\n      </ol>'
    return (f'\n      <section class="feeds" id="feeds" aria-labelledby="feeds-heading">'
            f'\n        <header class="feeds-head">'
            f'\n          <h3 id="feeds-heading">From your feeds</h3>'
            f'\n          <p>{intro}</p>'
            f'\n        </header>{notes}{lst}'
            f'\n      </section>')


def _diff_line(d):
    if not d['prev_date']:
        return 'First briefing, no earlier run to compare.'
    pd = day_month(to_date(d['prev_date']))
    n_new, n_gone = len(d['new_ids']), len(d['gone'])
    gone = f'<a href="#gone">{n_gone} no longer listed</a>' if n_gone else '0 no longer listed'
    return f'Compared with the {pd} briefing: {n_new} new, {gone}.'


def _health_html(h):
    """Live-search health line shown at the top: fresh count, failed sources, zero-result warning."""
    if not h:
        return ''
    srcs = h.get('sources', [])
    ok = [x for x in srcs if x.get('ok')]
    failed = [x for x in srcs if not x.get('ok')]
    fresh = h.get('fresh_shortlisted', 0)
    parts = [f"Live remote search: {len(ok)} of {len(srcs)} sources answered, {h.get('pulled', 0)} postings pulled, "
             f"{h.get('kept_after_filters', 0)} fit after filters (posted in the last {h.get('window_days', 7)} days)."]
    if failed:
        parts.append('<strong>Failed sources:</strong> ' + e(join_and([f"{x['name']} ({x.get('error') or 'error'})" for x in failed])) + '.')
    cov = coverage_problems({'search_health': h})
    if cov:                            # 2026-12-01: partial coverage is a source problem (short line, no layout change)
        parts.append('<strong>Source problems (partial coverage):</strong> ' + e('; '.join(cov)) + '.')
    if not fresh:
        parts.append('<strong>No fresh remote roles today</strong>; nothing old was carried over to fill the list.')
    return '\n    <p class="facts">' + ' '.join(parts) + '</p>'


KENYA_CARDS_IN_SECTION_FROM = '2026-12-01'


def _kenya_card_item(j):
    """A Kenya-based job card (local=True) as one entry in the 17 Nov "Roles in Nairobi" list (same markup as the
    local search's rows), so the Kenya section keeps its 17 Nov structure (restored 2026-12-01)."""
    title = e(j.get('title') or 'Untitled posting')
    link = (f'<a href="{e(j["url"])}" target="_blank" rel="noopener noreferrer">{title}{NEWTAB}</a>' if j.get('url')
            else f'{title} <span class="quiet">(no link given)</span>')
    src = re.sub(r'\s*\((render\.py collectors|live search|Kenya live search)\)', '', _text(j.get('found_via')))
    meta = [e(x) for x in (_text(j.get('location_as_stated')), src) if x]
    if _text(j.get('posted')) and DATE_RE.match(_text(j.get('posted'))):
        meta.append(f'Posted {e(j["posted"])}')
    dl = _text(j.get('employer_deadline'))
    if dl and DATE_RE.match(dl):
        meta.append(f'Closes {e(dl)}')
    elif _text(j.get('page_open_until')):
        meta.append(f'Board closing date {e(j["page_open_until"])}')
    if j.get('unchecked'):
        why = re.sub(r'^Unchecked:\s*', '', _text(j.get('gaps')).split('. ')[0]).rstrip('.')
        status = 'Unchecked: ' + (why or 'the posting page could not be opened')
    else:
        status = _text(j.get('hand_checked'))
    out = [f'\n          <li class="local-job kenya-card" data-id="{e(j.get("id") or "")}">',
           f'\n            <h3 class="local-title">{link}</h3>',
           f'\n            <p class="local-company">{e(j.get("company") or NOT_NAMED)}</p>']
    if meta:
        out.append(f'\n            <p class="local-meta">{" · ".join(meta)}</p>')
    if status:
        out.append(f'\n            <p class="local-meta">{e(status)}.</p>')
    if j.get('reposted'):
        out.append(f'\n            <p class="local-meta">{e(j["reposted"])}.</p>')
    if _text(j.get('fit')):
        out.append(f'\n            <p class="local-fit"><strong>Fit:</strong> {e(j["fit"])}</p>')
    if _text(j.get('gaps')):
        out.append(f'\n            <p class="local-fit local-gap"><strong>Gaps:</strong> {e(j["gaps"])}</p>')
    out.append('\n          </li>')
    return ''.join(out)


def render_run_page(run, prev, root, archived):
    """One briefing page. root is the relative path to the site root ('' for index.html,
    '../../' for archive/YYYY-MM-DD/index.html)."""
    d = diff_runs(run, prev)
    date = to_date(run['run_date'])
    checked = checked_label(run['checked_at'])
    jobs, dropped = run['jobs'], run['dropped']
    groups = run['news']['groups']
    n_news = sum(len(g['stories']) for g in groups)
    story_dates = [to_date(s['date']) for g in groups for s in g['stories']]
    archive_href = f'{root}archive/'
    latest_href = root or './'
    data_href = f'{root}data/runs/{run["run_date"]}.json'
    # 2026-12-01: Kenya-based cards (local=True: Kenyan location or Kenyan employer) render in the Kenya jobs
    # section, not among the remote roles (Ben: "PesaPal is a Kenyan company, why doesn't it appear under Kenyan jobs?").
    kenya_cards = [j for j in jobs if j.get('local')] if str(run.get('run_date')) >= KENYA_CARDS_IN_SECTION_FROM else []
    jobs = [j for j in jobs if j not in kenya_cards]
    if kenya_cards:        # New labels and the "N new" count describe the cards shown under Part one
        d = dict(d, new_ids={i for i in d['new_ids'] if i in {j['id'] for j in jobs}})
    counts = {t: sum(1 for j in jobs if j['tier'] == t) for t in TIER_IDS}
    lj = run.get('local_jobs')            # Kenya jobs snapshot; None on runs from before the section existed
    n_local = local_count(run)
    feeds = _feed_html(run)              # '' unless the run has feed_jobs (older runs unchanged)
    n_feed = feed_count(run)
    has_local = bool(lj) or bool(feeds) or bool(kenya_cards)
    news_part = 'three' if has_local else 'two'
    # Kenya-based cards head the "Roles in Nairobi" list (17 Nov structure, restored 2026-12-01)
    local_section = _local_html(lj, 'two', feeds, kenya_cards) if has_local else ''
    local_nav = ''
    if has_local:
        n_total = (n_local or 0) + (n_feed or 0) + len(kenya_cards) \
            if (n_local is not None or n_feed is not None or kenya_cards) else None
        n_html = f'<span class="n">{n_total}</span>' if n_total is not None else ''
        local_nav = f'''
      <li><a href="#kenya" data-section="local"><span class="nav-full">Kenya jobs</span><span class="nav-short" aria-hidden="true">Kenya</span>{n_html}</a></li>'''
    n_kenya = (n_local or 0) + len(kenya_cards) if (n_local is not None or kenya_cards) else None
    local_fact = f' {plural(n_kenya, "Kenya role")},' if n_kenya is not None else ''
    if n_feed is not None:
        local_fact += f' {n_feed} from your feeds,'
    dek = 'Remote roles open to Kenya, Nairobi roles, and today in tech.' if has_local else 'Remote roles open to Kenya, and today in tech.'
    # 2026-11-30: jobs may include hand-checked Kenya-based roles (local=True); then the heading can't say "Remote".
    has_local_jobs = any(j.get('local') for j in jobs)   # after 2026-12-01 these live in the Kenya section
    jobs_heading = 'Roles open to Kenya: remote and Nairobi' if has_local_jobs else 'Remote roles open to Kenya'

    tiers_html = []
    for tid, tname, tdesc in TIERS:
        items = [j for j in jobs if j['tier'] == tid]
        if not items:
            continue
        tiers_html.append(f'''
      <section class="tier tier-{tid}" data-group="{tid}" aria-labelledby="tier-{tid}">
        <header class="tier-head">
          <h3 id="tier-{tid}">{tname} <span class="count">{len(items)}</span></h3>
          <p>{tdesc}</p>
        </header>
        <ol class="jobs" role="list">{''.join(_job_row(j, d['new_ids'], d['prev_date']) for j in items)}
        </ol>
      </section>''')

    if not tiers_html:
        tiers_html.append('''
      <p class="facts jobs-empty">No new remote roles passed the checks today. Roles already shown in an earlier briefing are never repeated.</p>''')

    drop_rows = ''.join(f'''
            <tr>
              <th scope="row"><a href="{e(j['url'])}" target="_blank" rel="noopener noreferrer">{e(j['title'])}{NEWTAB}</a></th>
              <td data-label="Company">{e(j['company'])}</td>
              <td data-label="Location as stated">{e(j['location_as_stated'])}</td>
              <td data-label="Reason">{e(j['reason'])}</td>
            </tr>''' for j in dropped)

    order = list(NEWS_GROUPS)
    news_html = []
    for g in sorted(groups, key=lambda g: order.index(g['id'])):
        lis = ''.join(f'''
            <li class="story">
              <h4 class="story-title"><a href="{e(s['url'])}" target="_blank" rel="noopener noreferrer">{e(s['title'])}{NEWTAB}</a></h4>
              <p>{e(s['summary'])}</p>
              <p><strong>Why it matters:</strong> {e(s['why'])}</p>
              <p class="story-meta">{e(s['source'])}, {short_date(to_date(s['date']))}</p>
            </li>''' for s in g['stories'])
        news_html.append(f'''
      <section class="news-group ng-{g['id']}" aria-labelledby="news-{g['id']}">
        <h3 id="news-{g['id']}">{e(NEWS_GROUPS[g['id']])}</h3>
        <ol class="stories" role="list">{lis}
        </ol>
      </section>''')

    filter_buttons = ''.join(
        f'''
            <button type="button" data-filter="{tid}" aria-pressed="false"><span class="swatch" aria-hidden="true"></span>{TIER_NAME[tid]}<span class="n">{counts[tid]}</span></button>'''
        for tid in TIER_IDS)
    archived_note = ''
    if archived:
        archived_note = f'''
    <p class="facts">Permanent copy of the {full_date(date)} briefing. <a href="{latest_href}">Latest briefing</a> \u00b7 <a href="{archive_href}">Past briefings</a></p>'''

    health_note = _mjm_alert_html(run) + _health_html(run.get('search_health'))
    return _head(f'Ben\u2019s Morning Briefing \u2014 {full_date(date)}',
                 'Remote roles open to Kenya, matched to Ben Maina\u2019s CV, and the day\u2019s tech news.') + f'''
<a class="skip-link" href="#jobs">Skip to jobs</a>

<header class="masthead">
  <div class="wrap">
    <p class="dateline">{long_date(date)}</p>
    <h1>Ben\u2019s Morning Briefing</h1>
    <p class="dek">{dek}</p>
    <p class="facts">{len(jobs)} shortlisted roles, {len(dropped)} reviewed and dropped,{local_fact} {n_news} stories. Jobs checked {checked}.</p>{health_note}{archived_note}
  </div>
</header>

<nav class="section-nav" aria-label="Sections" data-current="jobs">
  <div class="wrap">
    <ul role="list">
      <li><a href="#jobs" data-section="jobs" aria-current="true">Jobs<span class="n">{len(jobs)}</span></a></li>{local_nav}
      <li><a href="#news" data-section="news"><span class="nav-full">Today in tech</span><span class="nav-short" aria-hidden="true">Tech</span><span class="n">{n_news}</span></a></li>
      <li class="nav-aside"><a href="{archive_href}" class="archive-link">Past briefings</a></li>
    </ul>
  </div>
</nav>

<main>
  <section id="jobs" class="section section-jobs" data-section="jobs" aria-labelledby="jobs-heading" tabindex="-1">
    <div class="wrap">
      <header class="section-head">
        <p class="eyebrow">Part one: Jobs</p>
        <h2 id="jobs-heading">{jobs_heading}</h2>
        <p>Matched to Ben Maina\u2019s CV: {CV_FOCUS}. Each posting was checked on the employer\u2019s careers page or the board that hosts it on {checked}. Location rules and salaries are quoted as the source showed them.</p>
        <p class="run-diff">{_diff_line(d)}</p>
      </header>

      <div class="controls">
        <fieldset class="filter-group">
          <legend>Show</legend>
          <div class="segmented">
            <button type="button" data-filter="all" aria-pressed="true">All<span class="n">{len(jobs)}</span></button>{filter_buttons}
          </div>
        </fieldset>
        <div class="search">
          <label for="job-search">Search roles</label>
          <input id="job-search" type="search" placeholder="Title, company or skill" autocomplete="off" aria-describedby="result-status">
        </div>
      </div>
      <p class="result-status" id="result-status" role="status" aria-live="polite">All {len(jobs)} roles</p>

      {''.join(tiers_html)}

      <div class="empty" id="empty" hidden>
        <p id="empty-text">No roles match.</p>
        <p><button type="button" class="link-button" id="clear-filters">Clear search and filters</button></p>
      </div>
{_gone_html(d)}
    </div>
    <div class="appendix">
      <div class="wrap">
      <details class="dropped">
        <summary><h3>Appendix: dropped roles</h3> <span>{len(dropped)} reviewed closely, with the reason each was rejected</span></summary>
        <table>
          <thead>
            <tr><th scope="col">Role</th><th scope="col">Company</th><th scope="col">Location as stated</th><th scope="col">Reason</th></tr>
          </thead>
          <tbody>{drop_rows}
          </tbody>
        </table>
      </details>
      </div>
    </div>
  </section>
{local_section}
  <section id="news" class="section section-news" data-section="news" aria-labelledby="news-heading" tabindex="-1">
    <div class="wrap">
      <header class="section-head">
        <p class="eyebrow">Part {news_part}: News</p>
        <h2 id="news-heading">Today in tech</h2>
        <p>{n_news} stories from {window_label(story_dates)}, each with a note on why it matters for Ben.</p>
      </header>
      {''.join(news_html)}
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap">
    <h2>Sources and method</h2>
    <dl>
      <dt>Job sources</dt>
      <dd>{e(join_and(run['sources']['jobs']))}.</dd>
      <dt>Filtering</dt>
      <dd>{e(run['method']['filtering_summary'])}</dd>
      <dt>News sources</dt>
      <dd>{e(join_and(run['sources']['news']))}.</dd>
      <dt>Past briefings</dt>
      <dd><a href="{archive_href}" class="archive-link">Every run, newest first</a>. This run\u2019s data: <a href="{data_href}">{run['run_date']}.json</a>.</dd>
    </dl>
  </div>
</footer>

<script>{JS}</script>
</body>
</html>
'''


def chat_summary(run, prev, live_url):
    """Plain-text morning message for chat, in the 17 Nov format (restored 2026-12-01): the remote shortlist,
    the Kenya jobs count, From your feeds, the link. Failed or partly read sources go first."""
    date = to_date(run['run_date'])
    kenya_cards = [j for j in run['jobs'] if j.get('local')] if str(run.get('run_date')) >= KENYA_CARDS_IN_SECTION_FROM else []
    remote = [j for j in run['jobs'] if j not in kenya_cards]
    d = diff_runs(run, prev)
    n_new = len([j for j in remote if j['id'] in d['new_ids']]) if kenya_cards else len(d['new_ids'])
    diff = f'{n_new} new, {len(d["gone"])} no longer listed' if d['prev_date'] else 'first briefing'
    lines = []
    # 2026-11-30 / 2026-12-01: scan failures and partial coverage go first (Ben's rule: flagged at the top, never buried)
    probs = [f'{x.get("name")} ({_text(x.get("error")) or "failed"})' for x in (run.get('search_health') or {}).get('sources') or []
             if isinstance(x, dict) and x.get('ok') is False]
    probs += [f'{src} ({"not signed in" if h.get("signed_in") is False else _text(h.get("error"))})'
              for src, h in (run.get('feed_health') or {}).items()
              if isinstance(h, dict) and (h.get('signed_in') is False)]
    probs += coverage_problems(run)
    if probs:
        lines.append('Source problems: ' + '; '.join(probs) + '.')
    kind = 'role' if any(j.get('local') for j in remote) else 'remote role'
    lines.append(f'Morning briefing, {long_date(date)}: {plural(len(remote), kind)} open to Kenya '
                 f'({diff}) and {plural(run["counts"]["stories"], "tech story", "tech stories")}.')
    in_list = [j for j in remote if j.get('local')]      # runs before 1 Dec 2026 kept Kenya cards in the jobs list
    if in_list:
        lines.append(f'Kenya-based in the list: {join_and([j["company"] + " " + j["title"] for j in in_list])}.')
    lj = run.get('local_jobs')
    cards_part = f'{plural(len(kenya_cards), "role")} from the Kenya job boards and careers pages' if kenya_cards else ''
    if lj and lj.get('status') == 'ok':
        srcs = join_and(lj['sources_checked']) or 'the local search'
        local_part = f'{plural(len(lj["jobs"]), "Nairobi role")} from {srcs}'
        line = f'Kenya jobs: {cards_part} and {local_part}.' if cards_part else f'Kenya jobs: {local_part}.'
        failed = [x['source'] or 'one source' for x in lj.get('errors', [])]
        if failed:
            line += f' {join_and(failed)} reported a problem, so some roles may be missing.'
        if lj.get('example'):
            line += ' (Example data, local test only.)'
        lines.append(line)
    elif lj:
        lines.append(f'Kenya jobs: {cards_part}; the local search didn\u2019t run today.' if cards_part
                     else 'Kenya jobs: the local search didn\u2019t run today.')
    elif cards_part:
        lines.append(f'Kenya jobs: {cards_part}.')
    fj = run.get('feed_jobs')
    if isinstance(fj, list):
        srcs = join_and(list((run.get('feed_health') or {}).keys())) or 'your feeds'
        lines.append(f'From your feeds: {plural(len(fj), "role")} from {srcs}, not already listed or applied to.')
    lines.append(live_url)
    return '\n'.join(lines)


def archive_rows(repo):
    """Summary of every run, newest first: date, counts and diff against the run before."""
    dates = list_run_dates(repo)
    runs = {d: normalise_run(load_run(run_path(repo, d))) for d in dates}
    rows = []
    for d in dates:
        prev = runs.get(previous_date(dates, d))
        df = diff_runs(runs[d], prev)
        rows.append({'date': d, 'shortlisted': len(runs[d]['jobs']), 'stories': runs[d]['counts']['stories'],
                     'new': len(df['new_ids']) if prev else None, 'gone': len(df['gone']) if prev else None})
    return list(reversed(rows))


def render_archive(rows):
    """archive/index.html. All links are relative to /archive/."""
    latest = rows[0]['date']
    first = rows[-1]['date']
    trs = []
    for i, r in enumerate(rows):
        d = to_date(r['date'])
        tag = '<span class="latest">Latest</span>' if i == 0 else ''
        no_prev = '\u2013<span class="visually-hidden"> (first run, nothing to compare)</span>'
        new = no_prev if r['new'] is None else str(r['new'])
        gone = no_prev if r['gone'] is None else str(r['gone'])
        trs.append(f'''
            <tr>
              <th scope="row"><a class="run-link" href="{r['date']}/">{long_date(d)}</a>{tag}</th>
              <td class="num" data-label="Shortlisted">{r['shortlisted']}</td>
              <td class="num" data-label="New">{new}</td>
              <td class="num" data-label="No longer listed">{gone}</td>
              <td class="num" data-label="Stories">{r['stories']}</td>
              <td><a class="data-link" href="../data/runs/{r['date']}.json">Data<span class="visually-hidden"> for {full_date(d)} (JSON)</span></a></td>
            </tr>''')
    return _head('Past briefings \u2014 Ben\u2019s Morning Briefing',
                 'Every run of Ben\u2019s Morning Briefing, newest first.') + f'''
<a class="skip-link" href="#runs">Skip to the list of runs</a>

<header class="masthead">
  <div class="wrap">
    <p class="dateline">Ben\u2019s Morning Briefing</p>
    <h1>Past briefings</h1>
    <p class="dek">Every run, newest first. Each one keeps its own permanent page.</p>
    <p class="facts">{plural(len(rows), 'briefing')} since {full_date(to_date(first))}. Latest: {long_date(to_date(latest))}.</p>
  </div>
</header>

<nav class="section-nav" aria-label="Sections">
  <div class="wrap">
    <ul role="list">
      <li><a href="../">Latest briefing</a></li>
      <li><a href="./" aria-current="page">Past briefings<span class="n">{len(rows)}</span></a></li>
    </ul>
  </div>
</nav>

<main>
  <section id="runs" class="section section-archive" aria-labelledby="runs-heading" tabindex="-1">
    <div class="wrap">
      <header class="section-head">
        <p class="eyebrow">Archive</p>
        <h2 id="runs-heading">All runs</h2>
        <p>New and No longer listed compare each run\u2019s shortlist with the run before it. The first run has nothing to compare with.</p>
      </header>
      <table class="runs">
        <thead>
          <tr><th scope="col">Date</th><th scope="col" class="num">Shortlisted</th><th scope="col" class="num">New</th><th scope="col" class="num">No longer listed</th><th scope="col" class="num">Stories</th><th scope="col"><span class="visually-hidden">Data file</span></th></tr>
        </thead>
        <tbody>{''.join(trs)}
        </tbody>
      </table>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap">
    <h2>About the archive</h2>
    <dl>
      <dt>Data</dt>
      <dd>Each run is stored as one JSON file in <a href="https://github.com/benweru/morning-briefing/tree/main/data/runs" target="_blank" rel="noopener noreferrer">data/runs/ on GitHub{NEWTAB}</a>, named by date; the Data link on each row opens that run\u2019s file. Pages are generated from those files.</dd>
      <dt>Comparing runs</dt>
      <dd>Every job has a stable id taken from its normalised posting URL, so a role counts as new only if its posting wasn\u2019t on the previous shortlist.</dd>
    </dl>
  </div>
</footer>
</body>
</html>
'''


# ---------------------------------------------------------------- posting enrichment + Kenya classification (2026-12-01)
# Ben, 1 Dec 2026: "jobs without explicitly mentioning the company ... 'Unchecked' everywhere" and "PesaPal is a
# Kenyan company, why doesn't it appear under Kenyan jobs?". Root causes: render.py's BrighterMonday collector never
# reads the company, so attach_kenya_board_leads() fell back to 'Not shown on the listing'; generated cards were never
# opened, so they all stayed 'Unchecked'; and local=True cards were drawn in the remote Jobs section, not Kenya jobs.
# enrich_cards() opens every generated card's own posting (job-search-plus/live/enrich.py: JSON-LD JobPosting, then
# page markup), takes the company, title, location and deadline from it, marks the card checked only when that page
# confirmed the company and the role is open, drops expired roles, and keeps 'unchecked' only for real fetch failures
# (with the reason). classify_kenya() sends Kenya-located roles and Kenyan employers to the Kenya section.
JSP_LIVE = '/workspace/job-search-plus/live'
KENYA_EMPLOYERS_PATH = '/workspace/job-search-plus/config/kenya_employers.txt'
NOT_NAMED = 'Company not named in posting'
LEGACY_NO_COMPANY = re.compile(r'^\s*not shown( on the listing)?\s*$', re.I)
KENYA_PLACE = re.compile(r'\bkenya\b|\bnairobi\b|\bmombasa\b|\bkisumu\b|\bnakuru\b|\beldoret\b|\bthika\b|\bnyeri\b|'
                         r'\bmachakos\b|\bkiambu\b|\bkilifi\b|\bmalindi\b|\bnanyuki\b|\bnaivasha\b|\bkitale\b|\bkakamega\b|'
                         r'\bkericho\b|\bembu\b|\bmeru\b|\bgarissa\b|\blamu\b|\bathi river\b|\bruiru\b|\bwestlands\b|'
                         r'\bupper ?hill\b|\bkilimani\b|\bkaren\b|\bnairobi county\b|^\s*ke\s*$|,\s*ke\s*$', re.I)


def kenya_employers(path=None):
    """Lower-cased employer names and aliases from config/kenya_employers.txt."""
    names = set()
    try:
        for line in open(path or KENYA_EMPLOYERS_PATH, encoding='utf-8'):
            line = line.split('#', 1)[0].strip()
            names |= {re.sub(r'\s+', ' ', a.strip().lower()) for a in line.split('|') if a.strip()}
    except OSError:
        pass
    return names


def _norm_co(s):
    s = re.sub(r'[^a-z0-9& ]', ' ', (s or '').lower())
    s = re.sub(r'\b(ltd|limited|plc|inc|llc|group|kenya|co|company)\b', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def is_kenyan_employer(company, employers=None):
    if not company:
        return False
    employers = employers if employers is not None else kenya_employers()
    c, cn = re.sub(r'\s+', ' ', company.lower()).strip(), _norm_co(company)
    return c in employers or (cn and cn in {_norm_co(x) for x in employers})


def kenya_reason(job, employers=None):
    """Why a role belongs in the Kenya section, or None. Kenya when the posting's location names Kenya or a Kenyan
    town, the posting is on a .ke domain employer site, or the employer is on the Kenyan-employers list."""
    loc = ' '.join(str(job.get(k) or '') for k in ('location_as_stated', 'location'))
    # 2026-12-01: a long country list that happens to include Kenya (Manara on Himalayas lists ~200 countries) is a
    # worldwide remote role, not a Kenya-located one
    many_places = len(re.split(r'[,;]', loc)) >= 6
    if KENYA_PLACE.search(loc) and not re.search(r'\bremote\b', loc, re.I) and not many_places:
        return 'posting location is in Kenya'
    host = urlsplit(job.get('url') or '').netloc.lower()
    if host.endswith('.ke') and not re.search(r'brightermonday|myjobmag|fuzu|campusbiz|opportunitiesforyoungkenyans', host):
        return 'employer site is a .ke domain'
    if is_kenyan_employer(job.get('company'), employers):
        return 'Kenyan employer'
    return None


REMOTE_FIRST_PATH = '/workspace/job-search-plus/config/remote_first_employers.txt'
KENYA_TOWN = re.compile(KENYA_PLACE.pattern.replace(r'\bkenya\b|', '').replace(r'|^\s*ke\s*$|,\s*ke\s*$', ''), re.I)


def remote_first_employers(path=None):
    return kenya_employers(path or REMOTE_FIRST_PATH)


def is_remote_first(job, remote_first=None):
    """A remote-first employer outside Kenya whose posting names no Kenyan town or office (e.g. Canonical on
    BrighterMonday, location 'Kenya'). Such roles belong in Remote jobs open to Kenya."""
    remote_first = remote_first if remote_first is not None else remote_first_employers()
    if not is_kenyan_employer(job.get('company'), remote_first) or is_kenyan_employer(job.get('company')):
        return False
    loc = ' '.join(str(job.get(k) or '') for k in ('location_as_stated', 'location'))
    return not KENYA_TOWN.search(loc) or bool(re.search(r'\bremote\b|home[- ]based|anywhere', loc, re.I))


def classify_kenya(run, employers=None):
    """Mark Kenya-located roles and Kenyan employers local=True so they render in the Kenya section. Remote roles
    that are merely open to Kenya stay where they are. Returns a short note."""
    employers = employers if employers is not None else kenya_employers()
    moved = []
    rf = remote_first_employers()
    for j in run.get('jobs') or []:
        if j.get('local') and j.get('kenya_reason') and kenya_reason(j, employers) is None:
            # moved here by an earlier pass whose rule no longer applies (e.g. a worldwide country list)
            j['local'] = False
            j['kenya_reason'] = None
            moved.append(f'{j.get("company")} {j.get("title")} (back to remote: location is a multi-country list)')
            continue
        if j.get('local') and is_remote_first(j, rf):
            j['local'] = False
            j['kenya_reason'] = None
            if 'remote' not in (j.get('location_as_stated') or '').lower():
                j['location_as_stated'] = f'{j.get("location_as_stated") or "Kenya"} (remote-first employer, no Kenyan office named)'
            moved.append(f'{j.get("company")} {j.get("title")} (remote-first employer, to remote)')
            continue
        if j.get('local'):
            continue
        why = kenya_reason(j, employers)
        if why:
            j['local'] = True
            j['kenya_reason'] = why
            moved.append(f'{j.get("company")} {j.get("title")} ({why})')
    return f'Kenya classification: moved {len(moved)} role(s)' + (': ' + '; '.join(moved) if moved else '')


def _enricher():
    import sys
    if JSP_LIVE not in sys.path:
        sys.path.insert(0, JSP_LIVE)
    import enrich  # noqa: E402  (job-search-plus/live/enrich.py)
    return enrich


PORTAL_COMPANY = re.compile(r'^\s*(apply on job\s*\|\s*)?micro1(\s+job portal)?\s*$', re.I)


def _fix_portal_company(c):
    """micro1's job portal names itself "Apply on Job | micro1 Job Portal"; the employer is micro1 (2026-12-08)."""
    return 'micro1' if PORTAL_COMPANY.match(_text(c) or '') else c


def _clean_company(c):
    c = _fix_portal_company(_text(c))
    return '' if not c or LEGACY_NO_COMPANY.match(c) else c


def enrich_cards(run, fetch=None, today=None):
    """Open the posting page of every generated (unchecked) card. fetch(url, run_date, hint_company) returns the
    dict described in job-search-plus/live/enrich.py; tests pass a fake. Set BRIEFING_SKIP_ENRICH=1 to skip
    network access (cards then stay unchecked with that reason). Returns a short note."""
    today = today or run.get('run_date') or today_eat()
    jobs = run.get('jobs') or []
    todo = [j for j in jobs if j.get('unchecked') or LEGACY_NO_COMPANY.match(j.get('company') or '')]
    if not todo:
        return 'posting checks: no generated cards to open'
    if fetch is None:
        if os.environ.get('BRIEFING_SKIP_ENRICH') == '1':
            for j in todo:
                if not _clean_company(j.get('company')):
                    j['company'] = 'Company not read (posting not opened: BRIEFING_SKIP_ENRICH=1)'
            return 'posting checks: skipped (BRIEFING_SKIP_ENRICH=1)'
        en = _enricher()
        cache = en._load_cache()
        fetch = lambda u, d, h: en.enrich(u, d, hint_company=h, cache=cache)   # noqa: E731
    else:
        en = cache = None
    label = f'Posting checked {to_date(today).day} {to_date(today).strftime("%b")}'
    out = dict(verified=0, no_company=0, expired=0, failed=0)
    keep, have_drop = [], {_url_key(d.get('url')) for d in run.get('dropped') or [] if d.get('url')}
    for j in jobs:
        if j not in todo:
            keep.append(j)
            continue
        hint = _clean_company(j.get('company'))
        r = fetch(j['url'], today, hint or None)
        st = r.get('status')
        out[st if st in out else 'failed'] += 1
        page_co = _fix_portal_company(_text(r.get('company')))
        if st == 'expired':
            if _url_key(j['url']) not in have_drop:
                run.setdefault('dropped', []).append(dict(
                    url=j['url'], title=r.get('title') or j.get('title') or '', company=page_co or hint or NOT_NAMED,
                    location_as_stated=r.get('location') or j.get('location_as_stated') or 'Not stated',
                    posted=r.get('posted') or j.get('posted'), reason=f'Closed: {r.get("reason")}.', reason_code='other',
                    found_via=j.get('found_via') or 'live search', verified=f'Posting page opened {today}.'))
                have_drop.add(_url_key(j['url']))
            continue
        if st in ('verified', 'no_company'):
            j['company'] = page_co if st == 'verified' else NOT_NAMED
            if r.get('title') and len(_text(r['title'])) >= 3:
                j['title'] = _text(r['title'])
            if r.get('location'):
                j['location_as_stated'] = r['location']
            if r.get('posted'):
                j['posted'] = r['posted']
            if r.get('experience'):
                j['experience_asked'] = r['experience']
            req = requirement_facts(j.get('title'), r.get('text'), r.get('experience_months'))
            j.update({k: v for k, v in req.items() if v is not None})
            if not r.get('experience') and str(j.get('experience_asked') or '').startswith('Not read'):
                m = req.get('experience_months')
                j['experience_asked'] = (f'{m / 12:g} years (from the posting text)' if m is not None
                                         else 'Not stated on the posting')
            own_site = 'careers page' in (r.get('company_source') or '') or not re.search(
                r'brightermonday|myjobmag|fuzu|linkedin|himalayas|remotive|weworkremotely|remoteok|jobicy|jobgether|'
                r'workingnomads|campusbiz', urlsplit(j['url']).netloc, re.I)
            dl = r.get('deadline')
            j['employer_deadline'] = (dl if own_site else f'Not shown (board closing date {dl})') if dl else 'Not shown'
            extra = []
            if dl and dl >= str(today):
                j['page_open_until'] = dl
                if r.get('posted') and (to_date(today) - to_date(r['posted'])).days > STALE_DAYS:
                    extra.append(f'First posted {r["posted"]}; the posting still accepts applications until {dl}.')
            loc = r.get('location') or ''
            if loc and not KENYA_PLACE.search(loc) and not re.search(r'remote', loc, re.I):
                extra.append(f'The posting places this role in {loc}, not Kenya; check before applying.')
            j.pop('unchecked', None)
            j['hand_checked'] = label
            src = r.get('company_source') or 'page'
            j['verified'] = (f'Posting page opened {today} over plain HTTP; company, location and deadline read from it '
                             f'({src}).' if st == 'verified' else
                             f'Posting page opened {today}; it does not name the hiring company.')
            rest = re.sub(r'^Unchecked\.[^.]*\.\s*', '', j.get('gaps') or '').strip()
            if not rest:
                rest = ('Seniority and duties not summarised automatically; read the posting before applying.'
                        if r.get('experience') else 'Experience asked not read automatically; read the posting before applying.')
            j['gaps'] = ' '.join(extra + [rest])
        else:
            reason = r.get('reason') or 'posting page could not be opened'
            j['unchecked'] = True
            if not hint:
                j['company'] = f'Company not read ({reason})'
            j['gaps'] = f'Unchecked: {reason}. ' + re.sub(r'^Unchecked[.:][^.]*\.\s*', '', j.get('gaps') or '')
        keep.append(j)
    run['jobs'] = keep
    for i, j in enumerate(run['jobs'], 1):
        j['rank'] = i
    if en is not None:
        en.save_cache(cache)
    return ('posting checks: ' + ', '.join(f'{v} {k.replace("_", " ")}' for k, v in out.items())
            + f' (of {len(todo)} generated cards)')


# ---------------------------------------------------------------- coverage (2026-12-01)
# Every mandatory source records what it read against the total the site showed. Any shortfall is a source problem
# at the top of the page and of the chat message. search_health.coverage: [{source, read, total, unit, complete, note}]
def coverage_problems(run):
    probs = []
    for c in (run.get('search_health') or {}).get('coverage') or []:
        if not isinstance(c, dict) or c.get('complete') is True:
            continue
        rd, tot, unit = c.get('read'), c.get('total'), c.get('unit') or 'results'
        frac = f'{rd} of {tot} {unit}' if tot is not None else f'{rd} {unit}, total unknown'
        probs.append(f'{c.get("source")} partial ({frac}' + (f'; {c["note"]}' if c.get('note') else '') + ')')
    return probs


def attach_coverage(run, live_path=None):
    """Copy the coverage block from today's remote-live file into search_health.coverage (keeps any hand entries,
    such as the browser pass of MyJobMag personalised / Wellfound, already in the run)."""
    date = run.get('run_date')
    path = live_path or os.path.join(REMOTE_LIVE_DIR, f'remote-live-{date}.json')
    try:
        live = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError):
        return f'coverage: no live-search file at {path}'
    rows = live.get('coverage') or []
    h = run.setdefault('search_health', {})
    have = {c.get('source') for c in h.get('coverage') or [] if isinstance(c, dict)}
    h.setdefault('coverage', []).extend(c for c in rows if c.get('source') not in have)
    probs = coverage_problems(run)
    return f'coverage: {len(h["coverage"])} source rows, {len(probs)} partial' + (': ' + '; '.join(probs) if probs else '')



# ---------------------------------------------------------------- Strong fit / Maybe split (2026-12-01)
# Strong fit: a junior or mid full-stack, AI/LLM, Python or React role whose stated requirements Ben meets (about one
# year of professional experience, recent CS graduate). Everything else that survives is Maybe (shown collapsed).
# Internships and attachments open only to current students go to dropped (reason_code 'requirement').
FIT_GROUP_FROM = '2026-12-01'
STRONG_TITLE = re.compile(r'laravel|\bphp\b|full[\s-]?stack|\bai\b|\bllm|machine learning|\bml\b|automation (engineer|developer)|python|django|fastapi|'
                          r'react|next\.?js|node|typescript|javascript|software (engineer|developer)|web developer|backend|back-end|'
                          r'front[\s-]?end|forward[\s-]?deployed|solutions? engineer|application developer|developer\b', re.I)
NOT_STRONG_TITLE = re.compile(r'\b(devops|cloud|sre|infrastructure|network|security|cyber|qa|test|support|technician|officer|'
                              r'teacher|trainer|lecturer|analyst|administrator|mlops|intern|internship)\b', re.I)
SENIOR_TITLE = re.compile(r'senior|\bsr\.?\b|\bsnr\.?\b|staff\b|principal|prinicipal|\blead\b|manager|head of|director|architect|\biii\b', re.I)


def is_senior_title(title):
    """True for Senior, S\u00eanior, S\u00e9nior, Sr, Sr. and Snr (accent-folded), plus staff / principal / lead / manager wording."""
    return bool(SENIOR_TITLE.search(_fold(title)))

STUDENT_TITLE = re.compile(r'\battachment\b|industrial attachment|student (intern|placement)|for (current|continuing) students', re.I)
STUDENT_TEXT = re.compile(r'(currently|presently) (enrolled|pursuing|a student)|continuing students?|must be (a )?(current |registered )?'
                          r'students?|students? (currently )?(in|on|undertaking|seeking) (their |an? )?(industrial )?attachment|'
                          r'(introduction|recommendation) letter from (your|the) (university|college|institution)|'
                          r'(in|on) (their|your) (second|third|fourth|final|2nd|3rd|4th) year|graduating in 20\d\d|'
                          r'expected to graduate|undergraduate students? (only|currently)|insurance cover from (the|your) (institution|university)', re.I)
YEARS_TEXT = re.compile(r'(?:at least|minimum(?: of)?|over|\b)\s*(\d{1,2})\s*(?:\+|plus)?\s*(?:-|to|\u2013)?\s*(?:\d{1,2}\s*)?years?', re.I)


def requirement_facts(title, text, months=None):
    """{experience_months, student_only} from the posting's title and text (None when not stated)."""
    text = text or ''
    if months is None:
        yrs = []
        for m in YEARS_TEXT.finditer(text):
            ctx = text[m.end():m.end() + 60].lower()
            if 'experience' in ctx or 'relevant' in ctx or 'working' in ctx or 'professional' in ctx:
                yrs.append(int(m.group(1)))
        months = min(yrs) * 12 if yrs and min(yrs) <= 15 else None
    student = bool(STUDENT_TITLE.search(title or '') or (re.search(r'intern', title or '', re.I) and STUDENT_TEXT.search(strip_inclusive_student_text(text))))
    return {'experience_months': months, 'student_only': student or None}


def _months_from_text(s):
    m = re.search(r'(\d+(?:\.\d+)?)\s*(years?|months?)', s or '', re.I)
    if not m:
        return None
    v = float(m.group(1))
    return v if m.group(2).lower().startswith('month') else v * 12


PHP_BACKEND = re.compile(r'laravel|\bphp\b', re.I)
STRONG_MAX_MONTHS = 24        # Ben: about 1.5 years (Kwara + Chumz); applies to roles asking up to 2 years


def fit_group(j):
    """'strong' or 'maybe' for one card. Strong: a dev / full-stack / AI-LLM / Python / React / backend / software
    title with no senior, lead, principal or manager wording, and the posting asks for 2 years or less. A Laravel or
    PHP backend developer role with no experience stated (and no senior wording) is also strong. 3+ years: maybe."""
    title = j.get('title') or ''
    if is_senior_title(title) or not STRONG_TITLE.search(title) or NOT_STRONG_TITLE.search(title):
        return 'maybe'
    months = j.get('experience_months')
    if months is None:
        months = _months_from_text(j.get('experience_asked'))
    if months is not None:
        return 'strong' if months <= STRONG_MAX_MONTHS else 'maybe'
    return 'strong' if PHP_BACKEND.search(title) else 'maybe'


def split_fit(run):
    """Drop student-only internships/attachments; tag the rest fit_group strong/maybe. Returns a note with counts."""
    if str(run.get('run_date') or '') < FIT_GROUP_FROM:
        return 'fit split: not used before ' + FIT_GROUP_FROM
    keep, dropped = [], 0
    have_drop = {_url_key(d.get('url')) for d in run.get('dropped') or [] if d.get('url')}
    for j in run.get('jobs') or []:
        if j.get('student_only') or STUDENT_TITLE.search(j.get('title') or ''):
            dropped += 1
            if _url_key(j.get('url')) not in have_drop:
                run.setdefault('dropped', []).append(dict(
                    url=j['url'], title=j.get('title') or '', company=j.get('company') or NOT_NAMED,
                    location_as_stated=j.get('location_as_stated') or 'Kenya', posted=j.get('posted'),
                    reason='Not eligible: open only to current students (internship or attachment); Ben has graduated.',
                    reason_code='requirement', found_via=j.get('found_via') or 'live search',
                    verified=j.get('verified') or 'Posting page opened today.'))
            continue
        j['fit_group'] = fit_group(j)
        if j['fit_group'] == 'strong' and j.get('tier') == 'stretch' and not j.get('hand_checked', '').startswith('Hand-checked'):
            j['tier'] = 'top'
        keep.append(j)
    # strong first, keeping the existing order inside each group
    keep.sort(key=lambda j: 0 if j['fit_group'] == 'strong' else 1)
    for i, j in enumerate(keep, 1):
        j['rank'] = i
    run['jobs'] = keep
    n_s = sum(1 for j in keep if j['fit_group'] == 'strong')
    return f'fit split: {n_s} strong fit, {len(keep) - n_s} maybe, {dropped} student-only moved to dropped'



def coverage_line(run):
    """One line naming each source with a known total: 'LinkedIn 7 of 7 searches, ... all read to the end' (or partial)."""
    rows = [c for c in (run.get('search_health') or {}).get('coverage') or [] if isinstance(c, dict) and c.get('total') is not None]
    if not rows:
        return ''
    bits = [f"{c['source'].split(' (')[0]} {c['read']} of {c['total']} {c.get('unit', '').split(' read')[0]}" for c in rows]
    others = len([c for c in (run.get('search_health') or {}).get('coverage') or [] if isinstance(c, dict)]) - len(rows)
    tail = ' all read to the end' if all(c.get('complete') for c in rows) else ' (see source problems)'
    extra = f'; {others} more API sources answered in full' if others and all(
        c.get('complete') for c in run['search_health']['coverage'] if isinstance(c, dict) and c.get('total') is None) else ''
    return 'Coverage: ' + ', '.join(bits) + (',' if tail.startswith(' all') else '') + tail + extra + '.'


def enrich_local_items(run, fetch=None):
    """Open the posting of each local-search and feed row (Kenya jobs) for experience asked, deadline and company,
    so they can be Strong fit too. Rows open only to current students move to dropped. Returns a note."""
    lj = run.get('local_jobs') or {}
    rows = [('local', j) for j in ((lj.get('jobs') or []) if lj.get('status') == 'ok' else [])]
    rows += [('feed', j) for j in (run.get('feed_jobs') if isinstance(run.get('feed_jobs'), list) else [])]
    rows = [(k, j) for k, j in rows if isinstance(j, dict) and j.get('url')]
    if not rows or os.environ.get('BRIEFING_SKIP_ENRICH') == '1':
        return 'local rows: not opened'
    if fetch is None:
        en = _enricher(); cache = en._load_cache()
        fetch = lambda u, d, h: en.enrich(u, d, hint_company=h, cache=cache)   # noqa: E731
    else:
        en = cache = None
    today = run.get('run_date')
    n_ok = n_student = 0
    drop_ids = set()
    for kind, j in rows:
        r = fetch(j['url'], today, _clean_company(j.get('company')) or None)
        if r.get('status') not in ('verified', 'no_company'):
            continue
        n_ok += 1
        j['verified'] = f'posting page opened {today} over plain HTTP'
        req = requirement_facts(j.get('title'), r.get('text'), r.get('experience_months'))
        if req.get('experience_months') is not None:
            j['experience_months'] = req['experience_months']
            j['experience_asked'] = r.get('experience') or f'{req["experience_months"] / 12:g} years (from the posting text)'
        if r.get('deadline') and not j.get('deadline'):
            j['deadline'] = r['deadline']
        if not _clean_company(j.get('company')) and r.get('company'):
            j['company'] = r['company']
        if req.get('student_only'):
            n_student += 1
            drop_ids.add(id(j))
            run.setdefault('dropped', []).append(dict(
                url=j['url'], title=j.get('title') or '', company=j.get('company') or NOT_NAMED,
                location_as_stated=j.get('location') or 'Kenya', posted=j.get('posted'),
                reason='Not eligible: open only to current students (internship or attachment); Ben has graduated.',
                reason_code='requirement', found_via='Kenya local search', verified='Posting page opened today.'))
    if drop_ids:
        if lj.get('status') == 'ok':
            lj['jobs'] = [j for j in lj['jobs'] if id(j) not in drop_ids]
        if isinstance(run.get('feed_jobs'), list):
            run['feed_jobs'] = [j for j in run['feed_jobs'] if id(j) not in drop_ids]
    if en is not None:
        en.save_cache(cache)
    return f'local rows: {n_ok} of {len(rows)} postings opened, {n_student} student-only moved to dropped'


# ---------------------------------------------------------------- Fit / Gaps from the posting (2026-12-01)
# Ben, 1 Dec 10:47 EAT: "it should tell me WHY it's a good fit for me and why a gap exists." explain_fit() opens every
# entry's posting (remote cards, Roles in Nairobi rows, From your feeds rows; enrich.py, cached per day), reads the
# description and writes Fit / Gaps from fit_reasons.reasons(): the posting's stated skills, years, degree and
# student-only wording against config/ben_profile.json. Hand-written card reasons that are not filter boilerplate stay.
# A posting that could not be read says exactly that, with the reason. Lines generated here carry
# fit_source='posting' so a rebuild regenerates them.
FIT_REASONS_FROM = '2026-12-01'


def _fr():
    import fit_reasons
    return fit_reasons


def _posting_reasons(j, fetch, today):
    """(fit, gaps) for one entry from its posting, or not_assessed with the fetch failure."""
    fr = _fr()
    if not j.get('url'):
        return fr.not_assessed('the entry has no posting link')
    r = fetch(j['url'], today, _clean_company(j.get('company')) or None)
    if r.get('status') == 'failed':
        return fr.not_assessed(r.get('reason') or 'the posting page could not be opened')
    jd = r.get('jd') or r.get('text') or ''
    return fr.reasons(j.get('title') or '', jd, r.get('experience_months'))


def explain_fit(run, fetch=None, today=None):
    """Write Fit / Gaps for every entry on today's page. Returns a short note with counts."""
    fr = _fr()
    today = today or run.get('run_date') or today_eat()
    en = cache = None
    if fetch is None:
        if os.environ.get('BRIEFING_SKIP_ENRICH') == '1':
            fetch = lambda u, d, h: {'status': 'failed', 'reason': 'posting not opened in this build (BRIEFING_SKIP_ENRICH=1)'}  # noqa: E731
        else:
            en = _enricher()
            cache = en._load_cache()
            fetch = lambda u, d, h: en.enrich(u, d, hint_company=h, cache=cache)   # noqa: E731
    n = dict(generated=0, kept=0, not_assessed=0)
    for j in run.get('jobs') or []:
        regen_fit = j.get('fit_source') == 'posting' or fr.is_generic(j.get('fit'))
        regen_gap = regen_fit or j.get('gap_source') == 'posting' or fr.is_generic(j.get('gaps'))
        if not (regen_fit or regen_gap):
            n['kept'] += 1
            continue
        if 'posting_notes' not in j:      # keep the posting-check notes (other country, first posted ...) once
            j['posting_notes'] = ' '.join(x for x in re.split(r'(?<=\.)\s+', _text(j.get('gaps')))
                                          if x and not fr.is_generic(x) and not x.startswith('Unchecked'))
        fit, gaps = _posting_reasons(j, fetch, today)
        n['not_assessed' if fit.startswith('Not assessed') else 'generated'] += 1
        if regen_fit:
            j['fit'], j['fit_source'] = fit, 'posting'
        if regen_gap:
            j['gaps'], j['gap_source'] = ' '.join(x for x in (gaps, j['posting_notes']) if x), 'posting'
    lj = run.get('local_jobs') or {}
    rows = ((lj.get('jobs') or []) if lj.get('status') == 'ok' else []) + \
        (run['feed_jobs'] if isinstance(run.get('feed_jobs'), list) else [])
    for j in rows:
        if not isinstance(j, dict):
            continue
        # local-jobs and feed notes come from upstream title screens ("matches his n8n pipelines"), not from Ben's
        # CV, so both lines are always rebuilt from the posting; the upstream note is kept as source_fit_note
        if j.get('fit_source') != 'posting' and 'source_fit_note' not in j:
            j['source_fit_note'] = j.get('fit_note')
        regen_fit = regen_gap = True
        fit, gaps = _posting_reasons(j, fetch, today)
        n['not_assessed' if fit.startswith('Not assessed') else 'generated'] += 1
        if regen_fit:
            j['fit_note'], j['fit_source'] = fit, 'posting'
        if regen_gap:
            j['gap_note'], j['gap_source'] = gaps, 'posting'
    if en is not None:
        en.save_cache(cache)
    return (f'fit/gaps from postings: {n["generated"]} generated, {n["not_assessed"]} not assessed (posting unreadable), '
            f'{n["kept"]} hand-written kept')


NEEDS_BROWSER_FROM = '2026-12-08'   # Ben, 8 Dec 2026: "Make sure any jobs listed are assessed. I don't want to see 'not assessed' here."


def _unassessed(j, keys):
    return any(_text(j.get(k)).strip().lower().startswith('not assessed') for k in keys if k in j)


OFF_TARGET_TITLE = re.compile(
    r'biometric|enrol+ment officer|market (developer|development)|business development|sales (executive|representative|officer)|'
    r'\bcanvasser|brand ambassador|field officer|data entry|telemarket|customer (care|support) (agent|representative)', re.I)


def _picked(j, picked):
    keys = {_url_key(j.get('url'))} if j.get('url') else set()
    ct = _ct_key(j.get('company'), j.get('title'))
    return bool(keys & picked[0]) or _ct_loose(ct, picked[1])


def load_picked(path=None):
    """Roles Ben explicitly picked (config/ben_picked.txt: one posting URL or 'Company | Title' per line)."""
    urls, cts = set(), set()
    try:
        for line in open(path or '/workspace/job-search-plus/config/ben_picked.txt', encoding='utf-8'):
            line = line.split('#', 1)[0].strip()
            if not line:
                continue
            if line.startswith('http'):
                urls.add(_url_key(line))
            elif '|' in line:
                c, t = line.split('|', 1)
                k = _ct_key(c.strip(), t.strip())
                if k:
                    cts.add(k)
    except OSError:
        pass
    return urls, cts


def drop_off_target_titles(run, picked=None):
    """Move clearly off-target Kenya / local / feed cards (biometric enrolment, market developer ...) to the dropped
    appendix with a reason, unless Ben picked them (config/ben_picked.txt). Runs from NEEDS_BROWSER_FROM."""
    if str(run.get('run_date') or '') < NEEDS_BROWSER_FROM:
        return 'off-target titles: rule not used before ' + NEEDS_BROWSER_FROM
    picked = picked or load_picked()
    moved = []
    keep = []
    have_drop = {_url_key(d.get('url')) for d in run.get('dropped') or [] if d.get('url')}
    for j in run.get('jobs') or []:
        if OFF_TARGET_TITLE.search(j.get('title') or '') and not _picked(j, picked):
            moved.append(f"{j.get('company')} {j.get('title')}")
            if _url_key(j.get('url')) not in have_drop:
                run.setdefault('dropped', []).append(dict(
                    url=j.get('url') or '', title=j.get('title') or '', company=j.get('company') or NOT_NAMED,
                    location_as_stated=j.get('location_as_stated') or 'Kenya', posted=j.get('posted') or '',
                    reason='Off-target title (not a software, AI, data, support or ICT engineering role).',
                    reason_code='other', found_via=j.get('found_via') or '', verified=j.get('verified') or ''))
            continue
        keep.append(j)
    run['jobs'] = keep
    lj = run.get('local_jobs') or {}
    if lj.get('status') == 'ok':
        rows = []
        for j in lj.get('jobs') or []:
            if OFF_TARGET_TITLE.search(j.get('title') or '') and not _picked(j, picked):
                moved.append(f"{j.get('company')} {j.get('title')}")
                continue
            rows.append(j)
        lj['jobs'] = rows
    if isinstance(run.get('feed_jobs'), list):
        rows = []
        for j in run['feed_jobs']:
            if isinstance(j, dict) and OFF_TARGET_TITLE.search(j.get('title') or '') and not _picked(j, picked):
                moved.append(f"{j.get('company')} {j.get('title')}")
                continue
            rows.append(j)
        run['feed_jobs'] = rows
    _renumber(run)
    return f'off-target titles moved off the page: {len(moved)}' + (': ' + '; '.join(moved) if moved else '')


def _renumber(run):
    for i, j in enumerate(run.get('jobs') or [], 1):
        if isinstance(j, dict):
            j['rank'] = i


def _strip_company_tail(title, company):
    """Careers-watch titles are "Title \u2014 Company"; drop that tail so it matches applied_log titles."""
    t, c = _text(title), _text(company)
    for sep in (' \u2014 ', ' \u2013 ', ' - ', ' | '):
        if sep in t and c:
            head, tail = t.rsplit(sep, 1)
            if _norm_company(tail) and _co_match(_norm_company(tail), _norm_company(c)):
                return head
    return t


def drop_applied_cards(run, applied=None):
    """Remove every shown card / Kenya row / feed row that matches a role in applied_log.csv by company plus a
    normalised title (case, REF numbers and a trailing "\u2014 Company" ignored). Runs from NEEDS_BROWSER_FROM."""
    if str(run.get('run_date') or '') < NEEDS_BROWSER_FROM:
        return 'applied dedupe: rule not used before ' + NEEDS_BROWSER_FROM
    a_urls, a_ct = applied if applied is not None else applied_keys()
    removed = []
    def keep_rows(rows):
        out = []
        for j in rows or []:
            if not isinstance(j, dict):
                out.append(j); continue
            title = _strip_company_tail(j.get('title'), j.get('company'))
            urls = {_url_key(u) for u in [j.get('url')] + [x.get('url') for x in (j.get('also_on') or []) if isinstance(x, dict)] if u}
            if urls & a_urls or _ct_loose(_ct_key(j.get('company'), title), a_ct):
                removed.append(f"{j.get('company')} {j.get('title')}")
                continue
            out.append(j)
        return out
    run['jobs'] = keep_rows(run.get('jobs'))
    lj = run.get('local_jobs') or {}
    if lj.get('status') == 'ok':
        lj['jobs'] = keep_rows(lj.get('jobs'))
    if isinstance(run.get('feed_jobs'), list):
        run['feed_jobs'] = keep_rows(run['feed_jobs'])
    _renumber(run)
    return f'applied roles removed from the page: {len(removed)}' + (': ' + '; '.join(removed) if removed else '')


def hold_unassessed(run):
    """Take every shown card whose Fit or Gaps is "Not assessed" off the page (runs from NEEDS_BROWSER_FROM) and list it
    in run['needs_browser_read'] (url, title, company, section, reason) for the routine's browser read. The card is not
    put in `dropped`, so it can come back once a browser read gives it a real assessment. Page layout is unchanged."""
    if str(run.get('run_date') or '') < NEEDS_BROWSER_FROM:
        return 'unassessed cards: rule not used before ' + NEEDS_BROWSER_FROM
    held = list(run.get('needs_browser_read') or [])
    have = {_url_key(x.get('url')) for x in held if x.get('url')}
    n = 0
    def take(rows, keys, section):
        nonlocal n
        keep = []
        for j in rows:
            if isinstance(j, dict) and _unassessed(j, keys):
                n += 1
                if _url_key(j.get('url')) not in have:
                    have.add(_url_key(j.get('url')))
                    reason = next((_text(j.get(k)) for k in keys if _text(j.get(k)).lower().startswith('not assessed')), '')
                    held.append(dict(title=j.get('title') or '', company=j.get('company') or '', url=j.get('url') or '',
                                     section=section, reason=reason[:300]))
                continue
            keep.append(j)
        return keep
    run['jobs'] = take(run.get('jobs') or [], ('fit', 'gaps'), 'jobs')
    lj = run.get('local_jobs') or {}
    if lj.get('status') == 'ok':
        lj['jobs'] = take(lj.get('jobs') or [], ('fit_note', 'gap_note', 'fit', 'gaps'), 'local_jobs')
    if isinstance(run.get('feed_jobs'), list):
        run['feed_jobs'] = take(run['feed_jobs'], ('fit_note', 'gap_note', 'fit', 'gaps'), 'feed_jobs')
    if held:
        run['needs_browser_read'] = held
    _renumber(run)
    return (f'unassessed cards held for a browser read: {n} removed from the page; needs_browser_read has {len(held)}'
            + (': ' + '; '.join(f"{x['company']} {x['title']}" for x in held) if held else ''))


def validate_fit_reasons(run):
    """Errors for entries whose Fit or Gaps is empty or filter boilerplate (runs from FIT_REASONS_FROM).
    From NEEDS_BROWSER_FROM a shown card whose Fit or Gaps starts with "Not assessed" is also an error."""
    if str(run.get('run_date') or '') < FIT_REASONS_FROM:
        return []
    fr, E = _fr(), []
    strict = str(run.get('run_date') or '') >= NEEDS_BROWSER_FROM
    for i, j in enumerate(run.get('jobs') or []):
        for k in ('fit', 'gaps'):
            if fr.is_generic(j.get(k)):
                E.append(f'jobs[{i}] {j.get("company")} {j.get("title")}: {k} is empty or generic ("{_text(j.get(k))[:60]}")')
            elif strict and _text(j.get(k)).strip().lower().startswith('not assessed'):
                E.append(f'jobs[{i}] {j.get("company")} {j.get("title")}: {k} is "Not assessed"; assess it or hold it for a browser read')
    lj = run.get('local_jobs') or {}
    for sec, rows in (('local_jobs', (lj.get('jobs') or []) if lj.get('status') == 'ok' else []),
                      ('feed_jobs', run['feed_jobs'] if isinstance(run.get('feed_jobs'), list) else [])):
        for i, j in enumerate(rows):
            for k in ('fit_note', 'gap_note'):
                if fr.is_generic(j.get(k)):
                    E.append(f'{sec}[{i}] {j.get("company")} {j.get("title")}: {k} is empty or generic')
                elif strict and _text(j.get(k)).strip().lower().startswith('not assessed'):
                    E.append(f'{sec}[{i}] {j.get("company")} {j.get("title")}: {k} is "Not assessed"; assess it or hold it for a browser read')
    return E


# ---------------------------------------------------------------- shown-roles ledger (2026-12-01)
# Ben, 1 Dec 10:47 EAT: "make sure no jobs are listed again once listed in a briefing, unless reposted by the
# recruiter." data/shown_ledger.json keeps every role any published briefing showed (cards, Roles in Nairobi rows,
# feed rows, dropped rows), backfilled from every run JSON and every archive page since 7 Oct 2026, with the dates
# it was shown. already_surfaced() merges it with applied_log.csv and reviewed_jobs.txt. A role matching an earlier
# one (same normalised posting URL, or same normalised company + title) is left out of every section unless the
# recruiter reposted it: a new listing (URL / job id never shown) whose own date (JSON-LD datePosted / the source's
# posted date) is at least REPOST_MIN_DAYS after the last day it was shown. Then it stays, labelled
# "Reposted D Month (last shown D Month)". Roles Ben applied to never come back.
LEDGER_REL = os.path.join('data', 'shown_ledger.json')


def _iso_dates(s):
    return re.findall(r'\d{4}-\d{2}-\d{2}', str(s or ''))


def _posted_iso(s):
    """The posting's own date: the earliest ISO date in the posted field (None when it has none)."""
    ds = _iso_dates(s)
    return min(ds) if ds else None


def _page_roles(page):
    """(section, title, company, url) for every role a published page showed."""
    import html as _h
    clean = lambda x: _text(_h.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="visually-hidden">.*?</span>', '', x or '', flags=re.S))))  # noqa: E731
    out = []
    for m in re.finditer(r'<li class="job"[^>]*>(.*?)</li>', page, re.S):
        b = m.group(1)
        t, c, u = (re.search(rx, b, re.S) for rx in (r'class="job-title">(.*?)</h4>', r'class="job-company">(.*?)</p>',
                                                      r'class="button" href="([^"]+)"'))
        if t and u:
            out.append(('card', clean(t.group(1)), clean(c.group(1)) if c else '', _h.unescape(u.group(1))))
    for m in re.finditer(r'<li class="(local-job[^"]*|feed-job)"[^>]*>(.*?)</li>', page, re.S):
        b = m.group(2)
        a = re.search(r'class="local-title"><a href="([^"]+)"[^>]*>(.*?)</a>', b, re.S)
        c = re.search(r'class="local-company">(.*?)</p>', b, re.S)
        if a:
            out.append(('feed' if m.group(1) == 'feed-job' else 'kenya', clean(a.group(2)), clean(c.group(1)) if c else '',
                        _h.unescape(a.group(1))))
    for m in re.finditer(r'<th scope="row"><a href="([^"]+)"[^>]*>(.*?)</a></th>\s*<td data-label="Company">(.*?)</td>', page, re.S):
        out.append(('dropped', clean(m.group(2)), clean(m.group(3)), _h.unescape(m.group(1))))
    return out


def build_ledger(repo, upto=None):
    """{url_key: {url, company, title, dates, sections}} from the ledger file, every run JSON and every archive page
    dated on or before `upto` (default: all)."""
    import glob
    roles = {}

    def add(date, sec, company, title, url):
        if upto and date > upto:
            return
        k = _url_key(url) if url else f'ct:{_norm_company(company)}|{_norm_title(title)}'
        if not k:
            return
        r = roles.setdefault(k, dict(url=url or '', company=company or '', title=title or '', dates=[], sections=[]))
        if date not in r['dates']:
            r['dates'].append(date)
        if sec not in r['sections']:
            r['sections'].append(sec)
        if not r['company'] and company:
            r['company'] = company
    path = os.path.join(repo, LEDGER_REL)
    if os.path.exists(path):
        try:
            with open(path, encoding='utf-8') as f:
                for r in json.load(f).get('roles') or []:
                    for d in r.get('dates') or []:
                        for sec in r.get('sections') or ['card']:
                            add(d, sec, r.get('company'), r.get('title'), r.get('url'))
        except (OSError, ValueError):
            pass
    for f in sorted(glob.glob(os.path.join(repo, 'data', 'runs', '*.json'))):
        d = os.path.basename(f)[:10]
        try:
            with open(f, encoding='utf-8') as fh:
                r = json.load(fh)
        except (OSError, ValueError):
            continue
        lj = r.get('local_jobs') or {}
        for sec, lst in (('card', r.get('jobs')), ('dropped', r.get('dropped')), ('kenya', lj.get('jobs')), ('feed', r.get('feed_jobs'))):
            for j in lst or []:
                if isinstance(j, dict):
                    for co, title, url in _listed_roles(j):
                        add(d, sec, co, title, url)
                    # feed rows also record also_on board URLs (already in _listed_roles when also_on is set)
    for f in sorted(glob.glob(os.path.join(repo, 'archive', '????-??-??', 'index.html'))):
        d = os.path.basename(os.path.dirname(f))
        with open(f, encoding='utf-8') as fh:
            for sec, t, c, u in _page_roles(fh.read()):
                add(d, sec, c, t, u)
    for r in roles.values():
        r['dates'].sort()
    return roles


def write_ledger(repo, today):
    """Rebuild data/shown_ledger.json through `today` (merging the existing file). Returns the role count."""
    roles = build_ledger(repo, upto=today)
    out = {'about': 'Every role shown in a published briefing (cards, Roles in Nairobi, From your feeds, dropped rows), '
                    'with the dates it was shown. Read by briefing_lib.already_surfaced(); see RUNBOOK "No repeats".',
           'updated': today, 'roles': sorted(roles.values(), key=lambda r: (r['dates'][0], r['company'], r['title']))}
    with open(os.path.join(repo, LEDGER_REL), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    return len(roles)


JOB_ID_RX = ((re.compile(r'greenhouse\.io/(?:embed/job_app\?for=)?[\w.-]+/jobs/(\d+)|gh_jid=(\d+)|canonical\.com/careers/(?:[\w-]+/)?(\d{6,})'), 'gh'),
             (re.compile(r'lever\.co/[\w.-]+/([0-9a-f-]{36})'), 'lever'),
             (re.compile(r'ashbyhq\.com/[\w.%-]+/([0-9a-f-]{36})'), 'ashby'),
             (re.compile(r'workable\.com/[\w-]+/j/([0-9A-F]{6,})'), 'workable'),
             (re.compile(r'smartrecruiters\.com/[\w-]+/(\d{6,})'), 'sr'),
             (re.compile(r'linkedin\.com/jobs/view/(?:[\w%-]*?-)?(\d{8,})'), 'li'))


def job_ids(*texts):
    """Employer / ATS job ids in URLs or page links ('gh:5143074', 'lever:<uuid>', 'li:4495527473' ...)."""
    out = set()
    for t in texts:
        for rx, tag in JOB_ID_RX:
            for m in rx.finditer(str(t or '')):
                out.add(f'{tag}:{next(g for g in m.groups() if g)}')
    return out


def _note_shown(seen, date, company, title, url):
    if url:
        for jid in job_ids(url):
            seen.job_ids[jid] = max(seen.job_ids.get(jid, date or ''), date or '')
        k = _url_key(url)
        seen.add(k)
        if date:
            seen.last_url[k] = max(seen.last_url.get(k, date), date)
        else:
            seen.undated.add(k)
    ct = _ct_key(company, title)
    if ct:
        seen.add_ct(ct)
        if date:
            seen.last_ct[ct] = max(seen.last_ct.get(ct, date), date)
        else:
            seen.undated_ct.add(ct)


def seen_verdict(seen, urls, company, title):
    """('applied', None) | ('shown', last date or None) | (None, None) for one role."""
    keys = [_url_key(u) for u in urls if u]
    ct = _ct_key(company, title)
    applied_ct = getattr(seen, 'applied_ct', set())
    if any(k in getattr(seen, 'applied_urls', ()) for k in keys) or _ct_match(ct, applied_ct):
        return 'applied', None
    hit = [k for k in keys if k in seen]
    ct_hit = _ct_match(ct, getattr(seen, 'ct', ()))
    if not hit and not ct_hit:
        return None, None
    lu, lc = getattr(seen, 'last_url', {}), getattr(seen, 'last_ct', {})
    if any(k in getattr(seen, 'undated', ()) or k not in lu for k in hit) or \
            (ct_hit and ct and any(c == ct[0] and _title_match(ct[1], t) for c, t in getattr(seen, 'undated_ct', ()))):
        return 'shown', None
    dates = [lu[k] for k in hit] + [d for (c, t), d in lc.items() if ct and c == ct[0] and _title_match(ct[1], t)]
    return 'shown', (max(dates) if dates else None)


def seen_blocks(seen, urls, company, title, posted, ids=()):
    """(blocked, repost_label). Blocked when Ben applied, or the role was shown before and the posting's own date
    is not after the last day it was shown."""
    if seen is None:
        return False, None
    if not hasattr(seen, 'last_url'):            # a plain URL set (older callers / tests)
        keys = [_url_key(u) for u in urls if u]
        return (any(k in seen for k in keys) or _ct_match(_ct_key(company, title), getattr(seen, 'ct', ()))), None
    kind, last = seen_verdict(seen, urls, company, title)
    if kind is None:
        return False, None
    if kind == 'applied':
        return True, None
    # a repost is a new listing (a URL / job id never shown before) for the same company + title, dated at least
    # REPOST_MIN_DAYS after the last showing. The same listing with a refreshed date (aggregators bump dates) and a
    # cross-post of the same role a few days later on another board stay out.
    if any(_url_key(u) in seen for u in urls if u):
        return True, None
    if set(ids) & set(getattr(seen, 'job_ids', {})) or job_ids(*urls) & set(getattr(seen, 'job_ids', {})):
        return True, None      # the same employer job id, re-listed by an aggregator
    p = _posted_iso(posted)
    if last and p and (to_date(p) - to_date(last)).days >= REPOST_MIN_DAYS:
        return False, f'Reposted {day_month(to_date(p))} (last shown {day_month(to_date(last))})'
    return True, None


REPOST_MIN_DAYS = 7


def apply_ledger(run, seen, fetch=None):
    """Final no-repeat pass over every section of today's page. Removes roles shown before (unless reposted),
    labels reposts, records the removed ones in run['repeats_removed']. A repost candidate's posting is opened
    (enrich.py, cached) and its employer / ATS job links compared with every job id shown before, so an aggregator
    re-listing of the same job id is not mistaken for a repost. Returns a note."""
    removed = []
    today = run.get('run_date') or today_eat()
    if fetch is None and os.environ.get('BRIEFING_SKIP_ENRICH') != '1':
        en = _enricher()
        cache = en._load_cache()
        fetch = lambda u, d, h: en.enrich(u, d, hint_company=h, cache=cache)   # noqa: E731
    else:
        en = None

    def page(j):
        """(ids, posted, readable) from the candidate's posting page; readable None when not opened (no fetcher)."""
        if not fetch or not j.get('url'):
            return (), j.get('posted'), None
        try:
            r = fetch(j['url'], today, _clean_company(j.get('company')) or None)
        except Exception:   # noqa: BLE001
            return (), j.get('posted'), False
        if r.get('status') == 'failed':
            return (), j.get('posted'), False
        return job_ids(*(r.get('ats_links') or []), r.get('apply_url') or ''), r.get('posted') or j.get('posted'), True

    def keep(lst, sec):
        out = []
        for j in lst or []:
            if not isinstance(j, dict):
                out.append(j)
                continue
            urls = _feed_urls(j) if sec == 'feed' else [j.get('url')]
            blocked, label = seen_blocks(seen, urls, j.get('company'), j.get('title'), j.get('posted'))
            if label:          # repost candidate: confirm on the posting page (its own date, same employer job id?)
                ids, posted, readable = page(j)
                if readable is False:
                    blocked, label = True, None     # repost not confirmed: the posting page could not be opened
                else:
                    blocked, label = seen_blocks(seen, urls, j.get('company'), j.get('title'), posted, ids=ids)
            if blocked:
                kind, last = seen_verdict(seen, urls, j.get('company'), j.get('title'))
                removed.append(dict(section=sec, company=j.get('company') or '', title=j.get('title') or '',
                                    url=j.get('url') or '', last_shown=last or ('applied' if kind == 'applied' else 'earlier')))
                continue
            if label:
                j['reposted'] = label
            else:
                j.pop('reposted', None)
            out.append(j)
        return out
    run['jobs'] = keep(run.get('jobs'), 'card')
    for i, j in enumerate(run['jobs'], 1):
        j['rank'] = i
    lj = run.get('local_jobs')
    if lj and lj.get('status') == 'ok':
        lj['jobs'] = keep(lj.get('jobs'), 'kenya')
    if isinstance(run.get('feed_jobs'), list):
        run['feed_jobs'] = keep(run['feed_jobs'], 'feed')
    n_drop = len(run.get('dropped') or [])
    run['dropped'] = [j for j in run.get('dropped') or []
                      if not seen_blocks(seen, [j.get('url')], j.get('company'), j.get('title'), j.get('posted'))[0]]
    run['repeats_removed'] = removed
    if en is not None:
        en.save_cache(cache)
    reposts = [j for j in (run.get('jobs') or []) + ((lj or {}).get('jobs') or []) + (run.get('feed_jobs') or [])
               if isinstance(j, dict) and j.get('reposted')]
    return (f'no repeats: removed {len(removed)} role(s) shown in an earlier briefing or applied to'
            + (': ' + '; '.join(f'{x["company"]} {x["title"]} ({x["section"]}, last shown {x["last_shown"]})' for x in removed) if removed else '')
            + f'; {n_drop - len(run["dropped"])} repeat dropped row(s) removed; {len(reposts)} repost(s) kept')

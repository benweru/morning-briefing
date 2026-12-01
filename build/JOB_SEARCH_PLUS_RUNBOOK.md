# Job Search Plus: runbook

Recreated 2026-11-13 after the box restore of 2026-11-12 (~14:04 EAT) lost the original. Updated 2026-11-26.

Profile: Ben Maina, Full Stack & AI Engineer at Kwara (fintech), March–September 2026 (never an
internship). Targets software/backend/full-stack/AI/automation, forward-deployed, and sales/solution
consulting roles.

## Setup (after any box reset)

```bash
cd /workspace/job-search-plus
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
```

`.venv/`, `out/` and `state/seen.json` are not tracked anywhere, so they must be recreated.

## Daily remote search (morning briefing)

```bash
./.venv/bin/python live/remote_live.py YYYY-MM-DD
```

Writes `out/remote-live-YYYY-MM-DD.json` (per-source ok/pulled/fresh/kept counts, `kept` roles,
filter counts, `loc_status` per role: kenya/worldwide/africa/unconfirmed). Wellfound is never fetched
automatically; it needs the signed-in browser pass. ReliefWeb is retired (bot check; API needs an
approved appname). Requests retry with backoff; failed sources are re-run once.
Test without touching state: `REMOTE_LIVE_DRY=1 REMOTE_LIVE_OUT=/tmp/x.json ./.venv/bin/python live/remote_live.py YYYY-MM-DD`.
The briefing itself is built and published from `/workspace/build/` (see `/workspace/build/RUNBOOK.md`,
also in github.com/benweru/morning-briefing under `build/`).

## On-demand report

```bash
./.venv/bin/python render.py            # all collectors -> out/latest.{json,md}, dashboard.html
./.venv/bin/python report.py --out sample-report.md
```

`render.py` updates `state/seen.json`, `state/last_report.json` and `state/careers_watch.json`.
Back up `state/` first if you are only testing.

## State

- `state/applied_log.csv`: every application, one layout only: `date,title,company,url,status`
  (normalised 2026-11-26; write rows with a CSV writer so commas are quoted; `url` may be a
  `mailto:` or empty, never guessed). Check by company and URL/job id before applying or shortlisting.
- `state/reviewed_jobs.txt`: URLs already shown in a briefing; `publish_run.py` appends to it after each push.

## Full coverage (added 2026-12-01)

Ben, 1 Dec 2026: no rate-limit gaps, every page of every mandatory source, and a loud failure when coverage is partial.

| File | What it does |
|---|---|
| `live/polite_http.py` | One request at a time per host, jittered delay, 429/999/5xx backoff 30-60-120-240-480 s (Retry-After wins), no cookies, per-host request/429 counters |
| `live/linkedin_guest.py` | The only LinkedIn scanner. Public guest search, 7 OR-merged keyword groups (was 27 single keywords + 7 more in a second scanner), every page until an empty page, ~9 s apart, checkpoint per page in `state/linkedin_progress/<date>.json` (a re-run resumes), seen ids in `state/linkedin_seen.json`, Nairobi window = time since the last complete pass + 6 h (1-7 days, so Mondays cover the weekend) |
| `live/kenya_boards.py` | MyJobMag public field + search pages (all pages; signed out) and Fuzu public IT category, last week (all pages) |
| `live/enrich.py` | Opens each surviving posting: JSON-LD JobPosting, then page markup; company, title, location, deadline, open/closed. Cache `state/enrich_cache.json` |
| `live/kenya_live.py` | Runs the three Kenya sources, filters, opens survivors, writes `out/kenya-live-<date>.json` and `state/coverage/<date>.json` |
| `config/sources.yaml` → `coverage:` | Keyword groups, fields, categories, pacing |
| `config/kenya_employers.txt` | Kenyan employers; their roles go to the Kenya section |

`remote_live.py` now runs `kenya_live.py` at the end (skip with `--skip-kenya`), puts a `coverage` list in
`out/remote-live-<date>.json`, prints a COVERAGE block with real HTTP 429 counts, and **exits 3 when any source is
partial**. The briefing copies `coverage` into `search_health.coverage`; every partial row becomes a "Source problems"
line at the top of the page and of the chat message.

Spreading LinkedIn over a longer window: start the pass early so the 07:00 run only resumes it, e.g.
`./.venv/bin/python live/linkedin_guest.py YYYY-MM-DD` at 05:30 EAT (same date). A re-run fetches only missing pages.

Box resets: all code and state above live in `/workspace/job-search-plus` (live/, config/, state/), which survives;
`out/` is rebuilt each run. Copies of the briefing-side code are in the briefing repo (`build/`), restored by git.

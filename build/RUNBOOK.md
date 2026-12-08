# Ben's Morning Briefing: daily runbook

Follow this every morning. A run is one dated JSON file (`data/runs/YYYY-MM-DD.json`) in the repo
`benweru/morning-briefing`. `publish_run.py` turns it into the live site:

- Latest briefing: https://benweru.github.io/morning-briefing/
- Archive: https://benweru.github.io/morning-briefing/archive/
- One run: https://benweru.github.io/morning-briefing/archive/YYYY-MM-DD/

All times are EAT (Africa/Nairobi, UTC+3). The box clock is already on EAT.

**The one rule: never invent anything.** Every posting, salary, location rule, date and story must
come from a page you opened today. If a detail isn't shown, write `Not shown` (salary) or leave the
field empty (dropped roles only). If you can't confirm a posting is live, it doesn't go on the shortlist.

---

## 0. Where things are

| What | Path |
|---|---|
| Local clone (remote `origin` = github.com/benweru/morning-briefing, branch `main`) | `/workspace/briefing-site` |
| Run data (one file per day) | `/workspace/briefing-site/data/runs/YYYY-MM-DD.json` |
| JSON Schema | `/workspace/briefing-site/data/run.schema.json` |
| Build scripts (working copy) | `/workspace/build/` (`briefing_lib.py`, `verify_run.py`, `publish_run.py`, this file) |
| Build scripts (versioned copy, synced on every publish) | `/workspace/briefing-site/build/` |
| Python with Playwright + jsonschema | `/workspace/.pwvenv/bin/python` (uses system Chrome `/usr/bin/google-chrome`) |
| Kenya jobs from the local search (written by Local Search Bot, read-only for this run) | `/workspace/shared/local-jobs/latest.json` (see section 3a) |

If the box was reset:

```bash
git clone https://github.com/benweru/morning-briefing.git /workspace/briefing-site
mkdir -p /workspace/build && cp /workspace/briefing-site/build/* /workspace/build/
python3 -m venv /workspace/.pwvenv && /workspace/.pwvenv/bin/pip install playwright jsonschema
```

Also recreate the live-search venv (it is not in git):

```bash
cd /workspace/job-search-plus && python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/python render.py --quiet   # smoke test; back up state/ first if you don't want seen.json touched
```

Then use system Chrome as is, or run `/workspace/.pwvenv/bin/playwright install chromium` and change
`CHROME` in `verify_run.py`.

Before starting, run `git -C /workspace/briefing-site pull --ff-only` so the clone is current.

---

## 1. Who the search is for

**Ben Maina**, Nairobi, Kenya (UTC+3).

- **Education and role:** CS graduate (Strathmore). **Full Stack & AI Engineer at Kwara** (fintech,
  SACCO software), **March–September 2026**. That was a full role: never describe it as an internship,
  in `fit`/`gaps` or anywhere else. Earlier data-ops work at Chumz. About 1 year of professional
  experience in total (updated 2026-11-26).
- **CV focus:**
  - Python APIs and backend
  - LLM integrations, AI agents and automation (MCP, agent frameworks, n8n-style workflows, webhooks)
  - React/TypeScript
  - PostgreSQL
  - fintech integrations
- **Targets:** junior to mid-level software, backend, full-stack, AI or automation engineering,
  forward-deployed or solutions engineering, and **sales / solution consulting** roles for technical
  products (solutions consultant, sales engineer, pre-sales). Plain sales, account-executive and
  customer-service roles stay out.
- **Kenya eligibility:** Ben has graduated and has worked since. Roles limited to students,
  attachment/industrial-attachment, current enrolment, final-year students, or "no internship since
  graduating" are not open to him; `publish_run.py` drops them (section 3c).

Use the same tone as the existing pages in the `fit` and `gaps` notes: plain, specific, one or two
sentences each.
- **`fit`** says what matches his CV.
- **`gaps`** says what's missing or risky, such as a stack he doesn't have, more years than he has,
  a time-zone overlap, a contract instead of salary, or an always-open listing.

## 2. Job search (about 60–90 min)

### 2.0 Start with the live search (mandatory, added 2026-10-13)

Run `/workspace/job-search-plus/.venv/bin/python /workspace/job-search-plus/live/remote_live.py YYYY-MM-DD`.
It fetches every source live (no cache), keeps postings from the last 7 days, drops expired, senior,
off-target and non-Kenya roles and anything in `state/applied_log.csv`, and writes
`job-search-plus/out/remote-live-YYYY-MM-DD.json` with per-source ok/pulled/fresh/kept counts.
Copy those counts into the run as `search_health` (shown at the top of the page; failed sources and
"no fresh remote roles" are printed there). **Shortlist only from today's results.** Do not carry
yesterday's roles forward just because they are still live; anything older than 7 days or already
applied goes to `dropped`.

Source handling (2026-11-26): every request retries up to 4 times with backoff (honours Retry-After on
429/503); bodies are read in chunks, so a cut-off Himalayas response is retried instead of failing the
source; a source that fails or returns nothing is re-run once (`retried: true` in its stats); a page
that fails inside an otherwise working source is reported as `partial_error`. Retired:
**ReliefWeb** (RSS answers with an empty bot-check page; the v2 API needs an approved appname, which
would mean Ben contacting ReliefWeb) and **Wellfound** (browser pass only). See `retired_sources` in
the output. Employer boards now include Africa-hiring companies: Greenhouse (One Acre Fund,
Moniepoint, SportyGroup, Turing, Canonical, GitLab…), Ashby (Andela, LemFi, n8n, Zapier, ElevenLabs,
Supabase, Cohere…), Lever (Tala, Apollo Agriculture, Copia) and Workable (Cellulant, Kopo Kopo,
Credrails, Pavago, Moringa School). For a test run that must not touch state, set
`REMOTE_LIVE_DRY=1` (doesn't update `state/first_seen.json`) and `REMOTE_LIVE_OUT=/path/to/scratch.json`.

### 2.1 Sources (check all; record each one you used in `sources.jobs`)

| Source | How |
|---|---|
| Remotive | `https://remotive.com/api/remote-jobs?category=software-dev` (and `?search=python`, `?search=ai`) |
| RemoteOK | `https://remoteok.com/api` (first element is a legal notice; send a User-Agent) |
| Himalayas | `https://himalayas.app/jobs/api?limit=100&offset=N` and `https://himalayas.app/jobs/api/search?country=KE&q=python` (also `q=ai`, `q=react`, `q=automation`). himalayas.app *pages* return 403 to curl/WebFetch (Cloudflare), so confirm every Himalayas lead on the employer's own page or ATS. |
| Jobicy | `https://jobicy.com/api/v2/remote-jobs?count=50&tag=python` (also `tag=react`, `industry=dev`) |
| We Work Remotely | RSS: `https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss`, `.../remote-full-stack-programming-jobs.rss`, `.../remote-programming-jobs.rss` |
| Working Nomads | `https://www.workingnomads.com/api/exposed_jobs/` |
| Employer ATS boards (automatic in remote_live.py) | Greenhouse `https://boards-api.greenhouse.io/v1/boards/<company>/jobs?content=true` (EU boards: `job-boards.eu.greenhouse.io`), Lever `https://api.lever.co/v0/postings/<company>?mode=json`, Recruitee `https://<company>.recruitee.com/api/offers/`, Ashby `https://api.ashbyhq.com/posting-api/job-board/<company>`. Recheck employers that hire remotely worldwide (e.g. Canonical) and anything carried over from yesterday. |
| Web search | Junior/graduate remote roles that are worldwide, EMEA or Africa-friendly, for example "junior AI automation engineer remote worldwide", "graduate software engineer remote EMEA", and roles on DOU.ua, OpenTrain or Jobgether. Use the current year in queries. |

**Count** roughly how many postings you pulled in total (`counts.pulled`) and how many each bulk
filter removed (`counts.filtered_out`). Mark the counts approximate if they are.

### 2.2 Bulk filters (apply in this order)

1. **Posted in the last 7 days** (was 30; long windows caused the same roles to repeat daily). Use the source's date, or the ATS `updated_at`/`first_published`.
   An always-open listing that keeps being reposted can stay only in the **evergreen** tier, and its
   `posted` field must say what the date really is, e.g.
   `Himalayas listed 2026-09-19 (Greenhouse req first published 2023-10-11, updated 2026-08-05)`.
2. **Junior to mid-level only.**
   - Drop titles with Senior, Staff, Principal, Lead, Manager, Head or Director.
   - Drop roles that ask for 5+ years.
   - Roles asking for 3–4 years go to **stretch** at most, with the gap stated.
3. **Target role:** software, backend, full-stack, AI or LLM, automation, integrations, or
   forward-deployed engineering, solutions consulting / sales engineering / pre-sales. Drop plain sales, design, pure data science, QA-only, PHP/WordPress-only,
   blockchain-only and similar.
4. **Kenya eligibility (strict)**, judged from the posting text. Quote it in `location_as_stated`.
   - **Eligible:**
     - "Worldwide", "Anywhere", "Remote (global)" with no country restriction;
     - an explicit country list that includes Kenya;
     - "Africa" (whole continent, or a list that includes Kenya / East Africa);
     - a time-zone range that includes UTC+3 with no country restriction.
   - **Country wins:** a named country or "within X" / "X only" / "must be based in X" beats any
     EMEA/Africa/worldwide tag. "Remote – Germany (EMEA)" is Germany-only.
   - **Bare "EMEA"** is *not confirmed*: open the posting; shortlist only if the text names Kenya,
     Africa or worldwide hiring (2026-11-26).
   - **Not eligible:**
     - US/Canada/UK/EU/LATAM/APAC-only;
     - "must be authorised to work in…" a country Ben isn't in;
     - a country list without Kenya;
     - a time-zone range that excludes UTC+3;
     - a required on-site or hybrid office.
   - **Unclear** (e.g. "Remote, abroad" with no list): it may stay on the shortlist only if
     everything else fits, and `gaps` must say "Kenya isn't named; confirm before applying".
     Otherwise drop it with reason code `location`.
   - Lead sites' location tags (Himalayas, Remotive) are hints only. The employer's page decides.
   - `remote_live.py` now does a first pass and sets `loc_status` on each kept role: `kenya`,
     `worldwide`, `africa` (confirmed) or `unconfirmed` (e.g. bare EMEA, "Remote" with no place).
     Country-locked roles are dropped as `location_or_timezone`. Only confirmed roles reach the
     auto `shortlist_candidates` (sorted best fit first) or the unchecked rows. You may still hand-check
     an `unconfirmed` role and shortlist it if the employer's page confirms Kenya/Africa/worldwide.

### 2.3 Close review and live check (for each remaining candidate)

- **Open the posting itself** (employer careers page or ATS), not just the aggregator. Confirm all
  of the following:
  - it is still open (no 404, no "no longer accepting", and `validThrough` not in the past);
  - the location rule;
  - the experience asked;
  - the salary as shown;
  - the posted date.
- **Record** in `verified` where and when you checked, e.g. `Greenhouse API, live 2026-10-08`.
  Record in `found_via` where the lead came from.
- **When a site blocks bots** (403 to curl/WebFetch, e.g. DOU.ua, Himalayas), use the box browser.
  A 403 is not proof that the page is gone.
- **Use the exact posting URL** in `url`; it is the job's identity. `publish_run.py` derives a stable
  `id` from the normalised URL (https, lower-case host without `www.`, no fragment or trailing slash,
  no `utm_*`/`ref`/`source`/`gh_src`/`lever-*` parameters, remaining parameters sorted). Use the same
  URL form every day so a role isn't wrongly marked **New**. Prefer the ATS URL
  (e.g. `https://job-boards.greenhouse.io/<co>/jobs/<id>`).
- **Yesterday's shortlist:** keep a role only if it reappears in today's live search and is not in applied_log.csv. If it closed or no longer fits, add it to `dropped` with the reason
  (e.g. `closed`). The page will then list it under "No longer listed since <date>" with that reason.
- **Shortlist 6–10 roles** and rank them 1..N by fit. Assign tiers:
  - `top`: junior-friendly, clearly open to Kenya, close to his current work.
  - `evergreen`: always-open or reposted listings.
  - `stretch`: open to Kenya, but asks for skills or years he doesn't have yet.
- **Every closely reviewed role that didn't make the shortlist** goes into `dropped`, with a specific
  `reason` (e.g. `EU-only; 3-5 yrs`) and one `reason_code`:
  - `location`: Kenya not eligible, or not confirmed
  - `experience`: too senior, or too many years
  - `stale`: more than 30 days old
  - `closed`: removed or closed
  - `stack`: stack mismatch
  - `requirement`: another hard requirement, e.g. a language
  - `other`

## 3. News (about 20–30 min)

Gather **8–12 stories published in the last 48 hours** (before `checked_at`), each verified on the
publisher's page, in these four groups (`news.groups[].id`):

| id | Group | Look for |
|---|---|---|
| `ai` | AI and LLMs | Model releases (especially open weights), agent tooling, developer platforms. Official blogs/press releases first. |
| `startups` | Startups and funding | Funding rounds and launches, especially African/Kenyan startups and agentic-AI companies likely to hire. TechCabal, TechCrunch, Disrupt Africa, The Condia, Techpoint Africa. |
| `hiring` | Hiring market | Junior/remote hiring trends, layoffs, AI-skills demand. Reputable outlets (AP, Reuters, Bloomberg, Rest of World). |
| `kenya` | Kenya fintech | M-PESA/Safaricom, CBK rules, Kenyan fintech launches. Safaricom newsroom, Techweez, Business Daily, TechCabal. |

Aim for 2–4 stories per group. If a group has nothing good in 48 hours, leave the group out rather
than padding it.

For each story:
- `title`: a short factual headline in your own words.
- `summary`: one line of facts from the article. Copy numbers exactly.
- `why`: one line on why it matters for Ben.
- `source`: the publisher.
- `date`: the publication date, as YYYY-MM-DD.
- `url`: the canonical article URL.

Never use a story you only saw in a search snippet; open it first.
List the publishers in `sources.news`.

## 3a. Kenya jobs (no searching needed here)

The page has a **Kenya jobs** section ("Part two", between the remote jobs and the news). This run
does not search for it. Local Search Bot checks MyJobMag and LinkedIn for Nairobi roles each weekday
at about 6:58 AM EAT and writes `/workspace/shared/local-jobs/latest.json` (directory mode 777, so
any agent can write it):

```jsonc
{
  "date": "2026-10-09",                          // YYYY-MM-DD; must equal today in EAT
  "generated_at": "2026-10-09T06:58:00+03:00",
  "sources_checked": ["myjobmag", "linkedin"],
  "errors": [{"source": "linkedin", "message": "..."}],   // strings are accepted too
  "jobs": [{"title": "...", "company": "...", "location": "...", "source": "myjobmag",
            "url": "https://...", "posted": "...", "fit_note": "..."}]   // any field may be missing
}
```

Rules (enforced in `briefing_lib.read_local_jobs` / `attach_local_jobs`):
- `publish_run.py` reads the file only when the run is dated today, and uses its jobs only when its
  `date` is today in EAT. If the file is missing, unreadable, stale or marked `"example": true`, the
  section shows one line: "The local search didn't run today, so there are no Kenya jobs in this
  briefing." Old jobs are never shown.
- The result is snapshotted into the run file as `local_jobs` (`status: "ok"` with the jobs, or
  `status: "not_run"` with a `reason`), so archive pages stay permanent. Runs without
  `local_jobs` (the 2026-10-07 and 2026-10-08 runs as published) show no Kenya section.
- Each job links to its own `url` (non-http URLs are dropped and shown as "no link given"); company,
  location, source (MyJobMag / LinkedIn), posted and fit note appear only when present. Each entry
  in `errors` becomes a small note naming the failed source. Nothing is added or rewritten.
- **Never edit `latest.json` and never add Kenya jobs to `local_jobs` by hand** (roles from Ben's own feeds go in `feed_jobs`, section 3b). If the section says
  the search didn't run, that's the correct output; mention it to Ben instead.

### MyJobMag personalised feed self-check (added 2026-10-14)
`/personalized` redirects to the homepage for any request without Ben's session cookie, which is
why plain curl/requests scans reported "signed out". The fetcher
`/workspace/shared/local-jobs/bin/mjm_personalized.py` reads only myjobmag.co.ke cookies from the
running box Chrome over local CDP (in memory), falls back to opening the page in a background tab of
that Chrome, retries once, and writes `state/myjobmag_personalized_YYYY-MM-DD.json`.
`attach_local_jobs` re-runs it if today's file is missing/failed and the page shows a bold warning
at the top if the feed still can't be read. If you see that warning, tell Ben first.

### No repeats: the shown-roles ledger (added 2026-12-01; replaces the "no exceptions" rule below)
Ben, 1 Dec: "make sure no jobs are listed again once listed in a briefing, unless reposted by the recruiter."
`data/shown_ledger.json` lists every role any published briefing showed (remote cards, Roles in Nairobi rows,
From your feeds rows, dropped rows) with the dates it was shown. It was backfilled from every run JSON and every
archive page since 7 Oct 2026 (`build_ledger` parses the published HTML too) and `publish_run.py` rewrites it on
every build dated today (`write_ledger`). `already_surfaced` merges it with `applied_log.csv` and
`reviewed_jobs.txt` (dated by the `# surfaced in briefing D` headers). Matching: normalised posting URL, employer /
ATS job id (greenhouse, Canonical careers, Lever, Ashby, Workable, SmartRecruiters, LinkedIn job ids; `job_ids`),
or normalised company + title.
- A role shown before is left out of **every** section (`exclude_surfaced`, `attach_unchecked_new`,
  `attach_kenya_board_leads`, `filter_feed_jobs`, and a final `apply_ledger` pass after `drop_expired`), Evergreen
  roles included. Removed roles are listed in the run's `repeats_removed` (section, company, title, url, last shown).
- **Recruiter repost exception:** a new listing (URL and job id never shown) for the same company + title whose own
  posting date is at least 7 days (`REPOST_MIN_DAYS`) after the last showing. `apply_ledger` opens the posting
  (enrich.py, cached) to confirm: its date is used, its employer job links are compared with every job id shown
  before (an aggregator re-listing of the same job id is not a repost), and an unreadable page means "not
  confirmed", so the role stays out. A confirmed repost stays, labelled "Reposted D Month (last shown D Month)".
  The same listing with a refreshed date is never a repost.
- Roles Ben applied to (`applied_log.csv`) never come back, reposted or not.
- "No longer listed since" and the dropped appendix work as before.
- Tests: `LedgerTest` in `tests/test_briefing_checks.py`.

### Fit and Gaps from the posting (added 2026-12-01)
Ben, 1 Dec: "it should tell me WHY it's a good fit for me and why a gap exists." `explain_fit` (after `apply_ledger`)
opens every entry's posting (enrich.py `jd`: JSON-LD description, LinkedIn description block, `<main>`, page body;
cached in `state/enrich_cache.json`) and `fit_reasons.reasons()` compares what the posting asks for with
`/workspace/job-search-plus/config/ben_profile.json` (repo copy `build/ben_profile.json`; edit both): stated
skills (each with where Ben has it, or the note on why he lacks it), years asked, degree / diploma / postgraduate,
student-only wording, "no internship since graduating" bars, public-service grade requirements and certifications.
- Fit example: "Wants Python, LLMs, AI agents and data analysis: matches Kwara APIs and the SACCO loan pipeline;
  Agentic AI Workflow Engine ...". Gaps example: "Asks 3+ years of experience: you have about 1 year (...). Wants
  Spark / big data (not on your CV)."
- A posting that cannot be opened or has under 300 characters of description gets "Not assessed: <exact reason>".
- Hand-written card `fit`/`gaps` that are not filter boilerplate are kept. Local-jobs and feed notes come from
  upstream title screens, so both lines are always rebuilt (the upstream note is kept as `source_fit_note`).
  Generated lines carry `fit_source`/`gap_source` = `posting` and are rebuilt on every build.
- Every remote card, Kenya card, Roles in Nairobi row and feed row shows a **Fit** and a **Gaps** line.
  `validate_run` (runs from 2026-12-01) and `verify_run` fail the build when any of them is empty or matches
  `fit_reasons.GENERIC` ("passed the Kenya board filters", "target-role title", "read the posting before
  applying", "not opened on the employer page", "matched keywords" ...). Never write those phrases.

### Never resurface a role (added 2026-10-14, tightened 2026-11-26)
When the run is dated today, `publish_run.py` drops every remote job, dropped-list entry and Kenya
job whose URL (normalised) or company + title is in `/workspace/job-search-plus/state/reviewed_jobs.txt`,
`applied_log.csv`, or any earlier run in `data/runs/` **including earlier `feed_jobs`**
(`briefing_lib.already_surfaced` / `exclude_surfaced`), then renumbers ranks. After a successful push
it appends every URL it showed to `reviewed_jobs.txt` (feed roles included) under
`# surfaced in briefing YYYY-MM-DD` (lines tagged with today's date are ignored on a same-day rebuild).
The only exception (2026-12-01) is a confirmed recruiter repost (see "No repeats" above). Feed roles shown before are left out with "shown in an earlier briefing",
and `surfaced_exemptions` is ignored (don't write it; it is reported as `exemptions_ignored`).
micro1 roles with the same qualifier title (e.g. "Software Engineer (GitHub Contributor)") within 30
days count as the same role. When shortlisting, skip these URLs up front so the page isn't left short;
don't add them back by hand. A short or empty shortlist is fine: the page shows "No new remote roles
passed the checks today" instead of padding with repeats.

**Unchecked, not dropped:** `dropped` now means "seen; never show again". A role you haven't checked
yet must never go to `dropped` with a reason like "re-check tomorrow" / "not yet read" (validation
fails for runs from 2026-11-27). List it in `jobs` with `unchecked=True` instead, or leave it out so
`attach_unchecked_new` lists it.

After `exclude_surfaced`, `attach_unchecked_new` lists every never-surfaced role from today's
live-search kept list that you didn't hand-check, if it has `loc_status` kenya/worldwide/africa,
`fit_score > 0`, a target title (software/backend/full-stack/AI/automation/integration/solutions/
forward-deployed/sales engineer…; no QA-only, data-entry, crypto, payroll, customer service…), is not
a micro1 repeat and not student/attachment-only. Rows are sorted best fit first, then newest.
Hand-written unchecked rows are re-screened against the same bar. Listing text that clearly locks a
role to the United States is moved to `dropped` instead.

## 3c. Kenya and feed screen (added 2026-11-26)
After `filter_feed_jobs`, `bl.screen_kenya_jobs` reads each Kenya job's and feed role's posting text
(cached 14 days in `job-search-plus/state/posting_text_cache.json`) and:
- **drops ineligible roles** (`reason_code: requirement`): attachment/industrial attachment, student or
  intern-only programmes that need current enrolment, final/3rd/4th-year students, awaiting
  graduation, "no other internship since graduating", "not exposed to workplace experience";
- **drops aggregator reposts** (`reason_code: other`): a listing from an aggregator (CampusBiz,
  Bomahut, Kenyan job blogs, …) whose text names the real employer of a role already applied to or
  shown, with the same core title.
Kenya jobs dropped this way are listed under the dropped roles (found via "Kenya jobs (...)"); feed
roles go to `feed_excluded` with "not eligible" / "repost of an earlier role". `Latest.json` is never
edited.

`counts.filtered_out` is set by `bl.fix_filtered_out` from today's `remote-live` file:
`older_than_window` (older than the 7-day window), `older_than_30_days` (reposts over 30 days),
`senior_title`, `not_target_role`, `location_or_timezone`. You don't need to fill it; don't copy the
old `{"older_than_30_days": <everything stale>}` line from earlier input scripts.

## 3b. From your feeds (signed-in browser pass, added 2026-11-16)

Each morning the parent agent runs a computerUse pass, signed in as Ben, over his MyJobMag
personalised feed (`https://www.myjobmag.co.ke/personalized`) and Fuzu. Those roles go into the run
as `feed_jobs` and render as a **From your feeds** block at the end of the Kenya jobs section
(same olive band and tokens; no new colours). Fill it in `build/inputs/YYYY-MM-DD.py`:

```python
feed_jobs = [dict(title=..., company=..., location='Nairobi', source='MyJobMag personalised',  # or 'Fuzu'
                  url='<exact posting URL from the pass>', posted='YYYY-MM-DD', deadline='YYYY-MM-DD',
                  salary_as_shown='Not shown', fit_note='One factual line.', already_applied=False,
                  also_on=[dict(source='Fuzu', url=..., company=..., posted=..., deadline=...)])]   # same role on the other site
feed_health = {'MyJobMag personalised': {'pulled': 125, 'pulled_is_approximate': True, 'kept': 5, 'signed_in': True, 'error': None},
               'Fuzu': {'pulled': 32, 'pulled_is_approximate': True, 'kept': 2, 'signed_in': True, 'error': None}}
```

- Add **every role the pass kept**, including ones you know are already applied (`already_applied=True`,
  URL optional) or already in Grao's Kenya file. `publish_run.py` (today's run only, `bl.filter_feed_jobs`)
  moves them to `feed_excluded` with the reason (`already applied` by flag, applied_log URL, or
  company + title; `already in Kenya jobs` by URL or company + title; same URL twice is merged), and the
  page prints one "Left out: ..." line. Nothing is ever dropped silently.
- Feed roles shown in any earlier briefing (by URL or company + title) are left out with
  "shown in an earlier briefing" (2026-11-26; Ben asked for no repeats). Student/attachment-only
  roles and aggregator reposts are left out by section 3c.
- If a site wasn't signed in or failed, set `signed_in: False` / `error: '...'`; the block shows a note.
  If you skipped the pass entirely, leave `feed_jobs` out (no block), don't write an empty list.
- Only what the pass showed: exact URLs, dates and salaries as listed. Never apply or contact anyone.
- `verify_run.py` checks the block's count and links (url + `also_on`, in order) against the JSON, the
  error and left-out notes, and that no role repeats one in `local_jobs`. Runs without `feed_jobs`
  (all runs before 2026-11-16) render exactly as before.

## 4. Write the run file

Save the file as `/workspace/briefing-site/data/runs/YYYY-MM-DD.json`, using today's date in EAT.
The formal schema is in `data/run.schema.json`. The easiest start is to copy yesterday's file and
replace every value. Summary of the fields:

```jsonc
{
  "schema_version": 1,
  "run_date": "2026-10-08",                       // must match the file name
  "checked_at": "2026-10-08T07:45:00+03:00",      // when postings were verified, EAT with offset
  "sources": {
    "jobs": ["Remotive API", "Himalayas API (including searches filtered to Kenya)", "..."],
    "news": ["TechCabal", "Safaricom", "..."]
  },
  "counts": {
    "pulled": 1000, "pulled_is_approximate": true,
    "filtered_out": {"older_than_window": 1700, "older_than_30_days": 90, "senior_title": 250, "not_target_role": 400, "location_or_timezone": 300},  // set by publish_run.py
    "filtered_out_is_approximate": true
    // shortlisted, dropped, reviewed_closely, dropped_by_reason, stories: filled in by publish_run.py
  },
  "method": {"filtering_summary": "Of about 1,000 postings pulled, about 150 were more than 30 days old, ..."},
  "jobs": [{
    "rank": 1, "tier": "top",                      // top | evergreen | stretch
    "url": "https://job-boards.greenhouse.io/canonical/jobs/8249005",
    "title": "...", "company": "...",
    "location_as_stated": "Home based - Worldwide",  // quoted from the posting
    "posted": "2026-10-05", "salary_as_shown": "Not shown", "experience_asked": "...",
    "found_via": "Greenhouse API", "verified": "Greenhouse API, live 2026-10-08",
    "fit": "One or two sentences.", "gaps": "One or two sentences.",
    "note": "optional research note, not rendered"
    // "id" is derived from url by publish_run.py
  }],
  "dropped": [{
    "url": "...", "title": "...", "company": "...", "location_as_stated": "...",
    "reason": "EU-only; 3-5 yrs", "reason_code": "location",   // location|experience|stale|closed|stack|requirement|other
    "posted": "", "salary_as_shown": "", "experience_asked": "", "found_via": "", "verified": "", "note": ""
  }],
  "news": {"groups": [
    {"id": "ai", "stories": [
      {"title": "...", "summary": "...", "why": "...", "source": "Mistral blog", "date": "2026-10-07", "url": "https://..."}
    ]}
  ]}
}
```

Quick self-check before publishing:
- Every URL was opened today.
- Kenya eligibility is quoted.
- Nothing older than 30 days is outside the evergreen tier.
- Ranks run 1..N.
- 6–10 jobs and 8–12 stories.

## 5. Publish

```bash
cd /workspace/briefing-site && git pull --ff-only
/workspace/.pwvenv/bin/python /workspace/build/publish_run.py 2026-10-08
```

The command is unchanged: the Kenya jobs file is picked up automatically. Optional flags:
`--local-jobs PATH` (another file, for tests) and `--allow-example` (render a file marked
`"example": true`; only allowed together with `--no-push`).

Or do a dry run first, which builds and verifies but doesn't commit:

```bash
/workspace/.pwvenv/bin/python /workspace/build/publish_run.py 2026-10-08 --no-push --shots /tmp/briefing-shots
```

`publish_run.py` then:

1. **Validates** the run against the rules in `briefing_lib.validate_run` and
   `data/run.schema.json`. It fills in ids and derived counts and writes them back into the file.
   For a run dated today it also snapshots the Kenya jobs file into `local_jobs` (section 3a).
2. **Diffs** against the newest earlier run by job id. Shortlisted roles that weren't on the previous
   shortlist get a **New** label. Roles on the previous shortlist that are missing now appear in
   "No longer listed since <date>", with this run's drop reason if there is one. The first ever run
   shows "First briefing, no earlier run to compare."
3. **Renders** three pages:
   - `index.html`: always the newest run;
   - `archive/YYYY-MM-DD/index.html`: the run's permanent page;
   - `archive/index.html`: all runs, newest first, with Shortlisted, New, No longer listed and
     Stories counts.

   Older archive pages are not touched. Use `--rebuild-all` only after a deliberate design change.
4. **Verifies** in headless Chrome, serving the repo at `/morning-briefing/` as GitHub Pages does:
   - HTTP 200 for every page;
   - counts match the JSON;
   - every job, dropped and story URL is linked, and external links open in a new tab;
   - New labels and the no-longer-listed list match the diff;
   - filters, search, the empty state and Clear work;
   - "Past briefings" links work from the nav and footer, and archive rows and links resolve;
   - the Kenya jobs section matches `local_jobs` (job count, links, error notes), or shows only the
     "didn't run today" line; runs without `local_jobs` have no Kenya section;
   - the From your feeds block matches `feed_jobs` (count, links, notes); absent without `feed_jobs`;
   - colour tokens are exactly v3 plus the three Kenya tokens (`--band-local #f0f2e8`,
     `--sec-local #4d5a22`, `--rule-local #d9ddc8`) and all text pairs pass WCAG AA (lowest is 5.68:1);
   - only the v3 type sizes (14/16/18/22/30/44px) are used;
   - no console errors, no external requests, no overflow at 390px.

   Any failure stops the run before anything is committed.
5. **Copies** the build scripts and this runbook into the repo's `build/` folder.
6. **Commits** as `Ben Waweru Maina <138494503+benweru@users.noreply.github.com>` and pushes to
   `origin main`. Auth comes from `GH_TOKEN`, falling back to `$GITHUB_TOKEN`, via `gh auth setup-git`.
   Output is masked, so the token is never printed; never echo it yourself either. If `origin/main`
   has commits the clone doesn't, it stops instead of force-pushing: run `git pull --rebase`, then
   re-run.
7. **Waits** until the live index, the archive page and the archive index match the local files
   byte for byte, then reports the latest Pages build commit. This usually takes under a minute;
   it times out at 15 minutes.
8. **Prints the morning message** (also on `--no-push`) and saves it to
   `/tmp/morning-briefing-summary-YYYY-MM-DD.txt`: the remote shortlist count with new/no longer
   listed, the story count, a "Kenya jobs:" line (how many Nairobi roles and from which sources,
   any source that failed, or "the local search didn't run today"), and the live link.

## 6. After publishing

Open the live URLs in the box browser and glance at:
- the New labels;
- the no-longer-listed note;
- the archive row.

Then report to Ben, starting from the printed morning message:
- the shortlist, with what's new;
- what dropped off, and why;
- the Kenya jobs count (or that the local search didn't run today), exactly as the message says;
- the live link.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `X.json is not valid` | Fix the listed fields; the messages name the job or story. |
| `already exists with different content` | You passed a file from outside the repo and a different one is already in `data/runs/`. Check which is right; `--force` replaces it. |
| Verification failure about colour tokens or type sizes | Someone changed the CSS in `briefing_lib.py`. Revert, or update `V3_COLOURS`/`TEXT_PAIRS` in `verify_run.py` deliberately, with new contrast checks. |
| Every role shows **New** | The URLs differ from yesterday's (different host or path form). Use the same canonical posting URL. |
| Pages wait times out | Check `gh api repos/benweru/morning-briefing/pages/builds/latest` (with `GH_TOKEN` exported) and the repo's Actions/Pages settings, then re-run the script; it skips the commit if nothing changed. |
| Kenya section says the local search didn't run | Check the `[publish] Kenya jobs:` line for the reason (missing, stale date, unreadable, example). Don't edit the file; tell Ben, and Local Search Bot if it's missing or stale. If the file appears later the same morning, re-running `publish_run.py` for today refreshes the snapshot. |
| Run for a past date | Works. `index.html` keeps showing the newest run; only that day's archive page and the archive index change. |


## Box reset recovery and run generators (added 2026-11-13)

On 2026-11-12 at about 14:04 EAT the box was restored and `/workspace/build/`, this runbook,
`/workspace/job-search-plus/RUNBOOK.md` and `/workspace/job-search-plus/.venv` did not come back.
The scripts were restored on 2026-11-13 from the copy in this repo's `build/` folder (git), which is
why `publish_run.py` copies itself there on every publish. Recovery is the "If the box was reset"
block in section 0.

Changes made during the recovery:
- **Run generators.** Write each day's run file with a small script, `/workspace/build/inputs/YYYY-MM-DD.py`,
  that reads `job-search-plus/out/remote-live-YYYY-MM-DD.json` (counts, `search_health`) and holds the
  hand-verified shortlist, dropped list and news. Run it with `python3`, then publish. `publish_run.py`
  copies `inputs/*.py` into the repo's `build/inputs/`, so the day's research survives a reset too.
- **Push auth.** If neither `GH_TOKEN` nor `GITHUB_TOKEN` is set, `publish_run.py` uses gh's own
  signed-in session (`gh auth status` must pass). Never print or export the token by hand.
- **MyJobMag personalised-feed check.** `BRIEFING_SKIP_MJM_FETCH=1` makes `attach_local_jobs` skip
  re-running `mjm_personalized.py` (which reads browser cookies) when today's state file is missing;
  the page then shows no personalised-feed line. Use it for manual rebuilds outside the morning routine.

Daily order (EAT): Local Search Bot writes `shared/local-jobs/latest.json` at about 6:58-7:11 ->
run `remote_live.py` -> signed-in browser pass of MyJobMag personalised + Fuzu (section 3b) ->
review and verify leads, gather news -> write `build/inputs/YYYY-MM-DD.py`
and run it -> `publish_run.py YYYY-MM-DD --no-push` -> `publish_run.py YYYY-MM-DD` -> report to Ben.
Never include X Money in any section.


## Kenya-based roles, prose and expired roles (added 2026-11-30)

On 30 Nov 2026 the 11:00 rerun found four hand-checked Nairobi roles (Zeraki AI Engineer, Neptune Software
Database Software Engineer, PentaPay Full Stack Developer and ML Engineer) and wrote them into
`method.filtering_summary` as roles "this page has no section for", because `jobs` was the remote list,
`local_jobs` is the teammate's file only and `feed_jobs` accepts only MyJobMag personalised and Fuzu. The same
run kept Riana Infotech's Junior Software Developer in `feed_jobs` on Fuzu's 7 Dec date although Riana's own
post closed it on 12 Nov. Rules from now on:

- **Kenya-based roles you find yourself** (careers watchlist, BrighterMonday, LinkedIn, company sites) go in
  `jobs` with `local: True`, plus `hand_checked: "Hand-checked D Mon"` once opened, or `unchecked: True`.
  Several roles on one careers URL get a `role_anchor` each. Never put a role in prose instead of a card.
- `publish_run.py` adds today's new Kenya board roles from `job-search-plus/out/latest.json` (render.py)
  as unchecked `local` cards, so run `render.py` before publishing.
- **The build fails** if `method.*`, `search_health` / `feed_health` notes, or the `--check-message FILE`
  text names a role ("Company Title") that is not a card, a dropped row, a feed row or an earlier role, or
  if a role in today's local-jobs file ended up nowhere. Write the chat message to a file and pass it with
  `--check-message` on the dry run.
- **Deadlines.** From 1 Dec 2026 every hand-checked `local` job and every `feed_jobs` row needs
  `employer_deadline`: the closing date on the employer's own page (YYYY-MM-DD) or `"Not shown"`. A job
  board's date is not enough. `publish_run.py` moves roles whose earliest closing date has passed, Kenya
  and feed roles whose earliest posted date is 30+ days old, and roles also dropped as closed, off the page
  (jobs to `dropped`, feed rows to `feed_excluded` as `closed` / `older than 30 days`); validation rejects
  any that remain.
- Applications logged on or after a run's own date no longer hide that run's cards on a rebuild.
- Tests: `python3 -m unittest discover -s build/tests -v` from the repo root.

## Posting checks, Kenya section and coverage (added 2026-12-01)

- `publish_run.py` now calls `enrich_cards()` after the generated cards are attached. Each generated card's own
  posting is opened (`/workspace/job-search-plus/live/enrich.py`, JSON-LD JobPosting first, then markup). A card is
  marked `hand_checked: "Posting checked D Mon"` only when that page confirmed the company and the role is open;
  closed postings go to dropped; `unchecked` stays only when the page could not be opened, with the reason in gaps.
  The company is never "Not shown on the listing": it is the posting's company, or "Company not named in posting".
  `BRIEFING_SKIP_ENRICH=1` skips network access (tests only).
- `classify_kenya()` marks a role `local` when the posting location names Kenya or a Kenyan town, the employer site is
  a `.ke` domain, or the employer is in `/workspace/job-search-plus/config/kenya_employers.txt`. From 1 Dec 2026
  (`KENYA_CARDS_IN_SECTION_FROM`) local cards render in the **Kenya jobs** section, not among the remote roles.
- `attach_coverage()` copies `coverage` from `remote-live-<date>.json` into `search_health.coverage`. Add the browser
  pass rows (MyJobMag personalised, Wellfound) by hand in the same shape:
  `{"source": "...", "read": N, "total": M, "unit": "pages"|"results", "complete": N == M, "note": "..."}`.
  Any `complete: false` row is listed under "Source problems" at the top of the page and of the chat message.
- Kenya board leads now also come from `job-search-plus/out/kenya-live-<date>.json` (LinkedIn Nairobi, MyJobMag and
  Fuzu, every page read, every posting opened).

## Page layout (restored 2026-12-01 to the 17 Nov 2026 structure)
Ben, 1 Dec 10:28 EAT: "Stop breaking things that already work! Can we just have the same structure we had exactly 2 weeks
ago?" The three-section layout used for one morning (1 Dec, commit ced624f: Strong fit / collapsed Maybe lists, one
Details line, no appendix or Sources and method) is removed from the code. Every run renders with `render_run_page`, in
this order (reference: `archive/2026-11-17/index.html`, commit ec4e41e):

- **Masthead:** date, "Ben's Morning Briefing", dek, a facts line (shortlisted, dropped, Kenya roles, from your feeds,
  stories, checked time), the live-search line (sources answered, pulled, fit after filters, **Failed sources**), and
  only when a source was read partly a short bold **Source problems (partial coverage):** line. Archive copies add the
  permanent-copy line.
- **Section nav:** Jobs, Kenya jobs, Today in tech, Past briefings.
- **Part one: Jobs, "Remote roles open to Kenya":** intro, "Compared with the D Month briefing: N new, M no longer listed"
  (links to #gone), the **Show** filter toggles (All / Top fit / Evergreen / Stretch) and **Search roles** box, the tier
  groups (Top fit, Evergreen, Stretch; empty ones hidden) with New labels, the empty state with **Clear search and
  filters**, **No longer listed since D Month**, and the collapsed **Appendix: dropped roles** table (a `<details>`
  toggle, closed by default).
- **Part two: Kenya jobs, "Roles in Nairobi":** one list. From 1 Dec 2026 (`KENYA_CARDS_IN_SECTION_FROM`) the run's
  Kenya-based cards (`local: True`: Kenyan location, `.ke` employer site, or an employer in
  `/workspace/job-search-plus/config/kenya_employers.txt`, e.g. Pesapal, even for a Kampala posting) are entries in
  this list (title link, company, location, source, posted, closing date, "Posting checked D Mon" or "Unchecked:
  <reason>"), followed by the local search's rows. Strong fit entries (`fit_group`) come first; nothing is
  collapsed. Then **From your feeds** (h3) with its Left out note.
- **Part three: News, "Today in tech":** AI and LLMs, Startups and funding, Hiring market, Kenya fintech.
- **Footer, "Sources and method":** Job sources, Filtering, News sources, Past briefings + this run's JSON.

Data fixes kept from 30 Nov to 1 Dec (no layout effect): every card names the company from the posting (never "Not
shown on the listing"; "Unchecked" only when the page could not be opened, with the reason); full-coverage scanning
and coverage rows; Kenyan-employer classification; remote-first employers (Canonical) stay remote; a multi-country
location list that includes Kenya is remote, not Kenya; expired/closed roles dropped; student-only internships dropped;
Strong fit ordering inside each tier and inside the Kenya list (`split_fit`, which also lifts Strong fit cards to Top fit).

`verify_run.py` checks the h2 list (Remote roles open to Kenya, Roles in Nairobi, Today in tech, Sources and method),
the filter buttons and search box, the Appendix toggle (closed), No longer listed when anything is gone, Kenya list
count and order (`kenya_entries`), New labels on remote cards, and that no Strong fit / Maybe / Details element is on
the page. `tests/test_briefing_checks.py::Nov17StructureTest` compares a fresh render's outline with the 17 Nov archive
page. Do not change this structure without Ben asking for that specific change.

Morning message (`chat_summary`, 17 Nov format): "Source problems: ..." first when a source failed or was read partly;
"Morning briefing, <date>: N remote roles open to Kenya (X new, Y no longer listed) and M tech stories."; "Kenya jobs:
K roles from the Kenya job boards and careers pages and L Nairobi roles from <sources>."; "From your feeds: F roles from
<sources>, not already listed or applied to."; the link.

## Assessed cards only, wider net, applied dedupe (added 2026-12-08)
Ben, 8 Dec: "Make sure any jobs listed are assessed. I don't want to see 'not assessed' here." / "Widen the net for subsequent searches. But always bring my best fits first." / "Don't set up anything on LinkedIn."
- **Description fallbacks** (`job-search-plus/live/enrich.py`): Next.js flight-payload JSON-LD (micro1), `<header>` kept when stripping it leaves under 300 chars (Pezesha), meta description; a cached entry with a short description from before these fallbacks is re-read once. `fit_reasons.short_jd_is_readable`: a 80-299 char text counts as readable if it has a requirements heading or names a profile skill (MyJobMag).
- **Hold for browser read** (`hold_unassessed`, after `explain_fit`): a shown card (jobs, local_jobs, feed_jobs) whose Fit or Gaps starts with "Not assessed" is removed from the page and listed in `run["needs_browser_read"]` (not in `dropped`, so it can return once assessed). `validate_fit_reasons` fails the build if any shown card still says "Not assessed". The page layout is unchanged.
- **Routine step:** for each `needs_browser_read` entry, open the posting in the box browser, save the description text, write the card's Fit/Gaps from it, and put the card back; if it still can't be read, leave it off.
- **Off-target titles** (`OFF_TARGET_TITLE`, `drop_off_target_titles`; `kenya_live.OFF_TARGET`; `remote_live.TITLE_BAD`): biometric enrolment, market developer, business development, sales roles, data entry. Exceptions: `job-search-plus/config/ben_picked.txt` (roles Ben picked, e.g. Ideon Biometric Enrollment Officer).
- **Applied dedupe** (`drop_applied_cards`): every shown card, Kenya row and feed row is matched against `applied_log.csv` by URL or company + normalised title (case, brackets/REF numbers and a trailing " — Company" ignored).
- **Wider net:** `sources.yaml` role_keywords, `remote_live.TITLE_OK` and `briefing_lib.UNCHECKED_TITLE_OK` add data scientist/science, data engineer, MLOps, DevOps, cloud engineer, QA/test automation, support engineer, ICT officer. Senior/staff/principal/lead stay excluded. `llm` in TITLE_OK is now word-bounded (it matched inside "Enrollment"). Strong fit ordering (`split_fit`, `kenya_entries`) is unchanged, so widened role types sit below.
- **micro1 company:** the portal name "Apply on Job | micro1 Job Portal" is shown as "micro1"; the "| Apply on Job" title suffix is removed.

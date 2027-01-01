"""Fit and Gaps lines from the posting's own requirements, compared with Ben's real profile (added 2026-12-01).

Ben, 1 Dec 10:47 EAT: "For the fit and gaps, we need actual reasons. Right now they just read 'passed the kenya
board filters' it should tell me WHY it's a good fit for me and why a gap exists."

reasons(title, jd_text, months=None, profile=None) -> (fit, gaps)
    jd_text is the posting's description (enrich.py 'jd'). Skills, years, degree, student-only wording,
    certifications and languages are read from it and compared with the profile in
    /workspace/job-search-plus/config/ben_profile.json (repo copy: build/ben_profile.json).
not_assessed(reason) -> (fit, gaps) when the posting could not be read; says exactly why, never guesses.
is_generic(text) -> True for filter boilerplate ("passed the Kenya board filters", "matched keywords", ...).
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE_PATHS = ('/workspace/job-search-plus/config/ben_profile.json', os.path.join(HERE, 'ben_profile.json'))
MIN_JD_CHARS = 300

GENERIC = re.compile(
    r'passed (the )?(kenya board |automated |live[- ]search )?filters|target[- ]role title|matched keywords?|keyword match|'
    r'title matches|not opened on the employer page|read the posting before applying|not summari[sz]ed automatically|'
    r'experience asked not read|listed by the kenya search|filter-passing|open the posting to confirm|'
    r'^\s*(fit|gaps?|unchecked\.?|n/?a|none|tbd|-)\s*$', re.I)

NICE = re.compile(r'nice[- ]to[- ]have|\bbonus\b|preferred|is a plus|\ba plus\b|advantage(ous)?|desirable|ideally|good to have', re.I)
DEGREE = re.compile(r"(bachelor'?s?|\bbsc\b|\bb\.sc|undergraduate degree|degree) (degree )?(in|of)?\s*[^.]{0,60}"
                    r"(computer science|informatics|information technology|software engineering|computer engineering|"
                    r"\bict\b|\bit\b|related field|related discipline|stem)", re.I)
MASTERS = re.compile(r"master'?s degree|\bmsc\b|\bm\.sc\b|\bphd\b|postgraduate degree", re.I)
DIPLOMA = re.compile(r'\bdiploma (in|holders?)\b', re.I)
STUDENT = re.compile(r'(currently|presently) (enrolled|pursuing|a student)|continuing students?|must be (a )?(current |registered )?'
                     r'students?|(industrial )?attachment (letter|placement|period)|introduction letter from (your|the) (university|college)|'
                     r'(in|on) (their|your) (second|third|fourth|final|2nd|3rd|4th) year|expected to graduate', re.I)
YEARS = re.compile(r'(?:at least|minimum(?: of)?|over|\b)\s*(\d{1,2})\s*(?:\+|plus)?\s*(?:(?:-|to|\u2013)\s*(\d{1,2})\s*)?years?', re.I)
NO_PRIOR = re.compile(r'(should|must) not have (undertaken|done|completed) (any )?(other |previous )?internships?|'
                      r'not (been )?exposed to (any )?work ?place experience|no prior (internship|work experience)', re.I)
SERVED_GRADE = re.compile(r'served in the grade of[^.;]{0,80}', re.I)
REQ_HEAD = re.compile(r'(requirements|qualifications|what you will need|what you\'ll need|you will need|you should have|'
                      r'must have|minimum requirements|who you are|what we are looking for|what we\'re looking for)\s*:?\s*', re.I)
CERTS = re.compile(r'\b(ccna|ccnp|aws certified|azure (fundamentals|administrator)|comptia [a-z+]+|itil|cissp|ceh|pmp|scrum master)\b', re.I)

_profile = None


def profile():
    global _profile
    if _profile is None:
        for p in PROFILE_PATHS:
            if os.path.exists(p):
                with open(p, encoding='utf-8') as f:
                    _profile = json.load(f)
                break
        else:
            raise FileNotFoundError('ben_profile.json not found in ' + ' or '.join(PROFILE_PATHS))
    return _profile


def is_generic(text):
    t = (text or '').strip()
    return not t or bool(GENERIC.search(t))


def _rx(entry):
    return re.compile(entry['match'], 0 if entry.get('case') else re.I)


def _sentences(text):
    return [s for s in re.split(r'(?<=[.;!?\u2022])\s+|\n+|\s[\u2022\u25cf\u25aa*-]\s', text or '') if s.strip()]


def _join(xs):
    xs = list(dict.fromkeys(xs))
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1] if xs else ''


def years_asked(text):
    """Smallest 'N years of experience' the posting states (None when it states none)."""
    best = None
    for m in YEARS.finditer(text or ''):
        ctx = (text[m.end():m.end() + 70] + ' ' + text[max(0, m.start() - 40):m.start()]).lower()
        if not re.search(r'experience|relevant|working|professional|industry|hands-on|in a similar', ctx):
            continue
        lo = int(m.group(1))
        if lo > 15:
            continue
        rng = f'{lo}-{m.group(2)}' if m.group(2) else (f'{lo}+' if '+' in m.group(0) or 'least' in m.group(0).lower()
                                                     or 'minimum' in m.group(0).lower() else str(lo))
        if best is None or lo < best[0]:
            best = (lo, rng)
    return best


def requirements(jd):
    """{skills_have: [(name, evidence, nice)], skills_lack: [(name, note, nice)], years, degree, masters, student, certs}"""
    p = profile()
    have, lack = [], []
    sents = _sentences(jd)
    for kind, entries, out in (('have', p['skills'], have), ('lack', p['lacks'], lack)):
        for s in entries:
            rx = _rx(s)
            hits = [x for x in sents if rx.search(x)]
            if hits:
                nice = all(NICE.search(x) for x in hits)
                out.append((s['name'], s.get('evidence') or s.get('note'), nice))
    return dict(have=have, lack=lack, years=years_asked(jd), degree=bool(DEGREE.search(jd or '')),
                masters=bool(MASTERS.search(jd or '')) and not re.search(r"bachelor", jd or '', re.I),
                diploma=bool(DIPLOMA.search(jd or '')) and not DEGREE.search(jd or ''), student=bool(STUDENT.search(__import__('briefing_lib').strip_inclusive_student_text(jd or ''))),
                no_prior=bool(NO_PRIOR.search(jd or '')), served=(SERVED_GRADE.search(jd or '') or [None])[0],
                certs=sorted({c.upper() for c in (m.group(1) for m in CERTS.finditer(jd or ''))}))


SHORT_JD_MIN = 80


def short_jd_is_readable(jd, p=None):
    jd = (jd or '').strip()
    if len(jd) < SHORT_JD_MIN:
        return False
    if re.search(r'requirements?|qualifications?|responsibilit|what you.{0,3}ll do|about the role|you will', jd, re.I):
        return True
    p = p or profile()
    return any(_rx(x).search(jd) for x in p['skills'] + p['lacks'])


def reasons(title, jd, months=None, prof=None):
    """(fit, gaps) for one posting, citing what the posting asks for and where Ben has (or lacks) it."""
    p = prof or profile()
    # 2026-12-08: a short posting can still be a real description (MyJobMag pages of 200-290 chars that list the
    # requirements). It counts as readable when it has a requirements heading or names a skill from Ben's profile.
    if not jd or (len(jd.strip()) < MIN_JD_CHARS and not short_jd_is_readable(jd, p)):
        n = len((jd or '').strip())
        return not_assessed(f'the posting page opened but its description could not be read ({n} characters of text)')
    r = requirements(jd)
    have_years = p.get('experience_years', 1)
    fit, gaps = [], []
    req_have = [(n, ev) for n, ev, nice in r['have'] if not nice]
    nice_have = [(n, ev) for n, ev, nice in r['have'] if nice]
    req_lack = [(n, note) for n, note, nice in r['lack'] if not nice]
    nice_lack = [(n, note) for n, note, nice in r['lack'] if nice]
    # broad labels add little when a specific skill already matched
    broad = {'AI/ML', 'REST APIs', 'automation', 'SQL', 'JavaScript'}
    specific = [x for x in req_have if x[0] not in broad]
    show = (specific + [x for x in req_have if x[0] in broad])[:4]
    if show:
        fit.append('Wants ' + _join([n for n, _ in show]) + ': ' + _evidence([ev for _, ev in show]) + '.')
    if nice_have:
        fit.append('Nice to have: ' + _join([n for n, _ in nice_have[:2]]) + ' (' + _evidence([ev for _, ev in nice_have[:2]]) + ').')
    yrs = r['years']
    # board JSON-LD monthsOfExperience under 12 is a form default (BrighterMonday shows 1), so it is not quoted
    if months is not None and yrs is None and months >= 12:
        y = round(months / 12, 1)
        yrs = (int(y), f'{y:g}')
    if yrs is not None:
        lo, label = yrs
        if lo <= have_years:
            fit.append(f'Asks {label} year{"s" if label not in ("1", "0") else ""} of experience: you have {p["experience_text"]}.')
        else:
            gaps.append(f'Asks {label} years of experience: you have {p["experience_text"]}.')
    if r['degree']:
        fit.append(f'Wants a computing degree: you have a {p.get("degree_short") or p["degree"]}.')
    if r['masters']:
        gaps.append(f'Asks for a postgraduate degree: you have a {p.get("degree_short") or p["degree"]}.')
    if r['diploma']:
        gaps.append(f'Asks for a diploma, not a degree: you hold a {p.get("degree_short") or p["degree"]}; check that degree holders are accepted.')
    if r['no_prior']:
        gaps.append('Bars applicants who have done an internship or job since graduating: your Kwara role (Mar-Sep 2026) may rule you out.')
    if r['served']:
        gaps.append(f'Asks for prior public-service grade ("{r["served"].strip()}"): not on your CV.')
    if r['student']:
        gaps.append(f'Written for current students: you graduated in {p.get("graduated", 2026)}.')
    certs = [c for c in r['certs'] if c != 'CCNA']
    if 'CCNA' in r['certs']:
        fit.append('Mentions CCNA: you hold CCNA (2024).')
    if certs:
        gaps.append('Mentions ' + _join(certs) + ': not on your CV.')
    if req_lack:
        gaps.append('Wants ' + _lack_phrase(req_lack[:4]) + '.')
    if nice_lack:
        gaps.append('Nice to have but not on your CV: ' + _join([n for n, _ in nice_lack[:3]]) + '.')
    if not fit:
        if req_lack:
            fit.append(f'Little overlap: the posting asks for {_join([n for n, _ in req_lack[:3]])}, which is not on your CV.')
        else:
            fit.append('The posting names no tools or stack to compare with your CV' +
                       (f'; it asks for: "{_quote_requirements(jd)}"' if _quote_requirements(jd) else '') + '.')
    if not gaps:
        stated = _join([n for n, _ in req_have[:3]])
        gaps.append(f'None found: you have every skill the posting names ({stated}).' if stated else
                    'None found: the posting names no tool, degree level or years that you lack.')
    return ' '.join(fit), ' '.join(gaps)


def _quote_requirements(jd, n=150):
    """The start of the posting's requirements block, for postings that name no tools."""
    m = REQ_HEAD.search(jd or '')
    if not m:
        return ''
    t = re.sub(r'\s+', ' ', jd[m.end():m.end() + 400]).strip()
    if len(t) > n:
        t = t[:n].rsplit(' ', 1)[0].rstrip(',;:') + ' ...'
    return t


def _evidence(evs):
    """'matches <evidence>; <evidence>' from each skill's evidence, de-duplicated, at most 3."""
    parts = []
    for ev in evs:
        for x in ev.split('; '):
            if any(x in q for q in parts):
                continue
            parts = [q for q in parts if q not in x] + [x]
    return 'matches ' + '; '.join(parts[:3])


def _lack_phrase(items):
    """'Kubernetes (you have Docker only), Rust and Go (not on your CV)'."""
    plain = [n for n, note in items if note == 'not on your CV']
    other = [f'{n} ({note})' for n, note in items if note != 'not on your CV']
    return _join(other + ([_join(plain) + ' (not on your CV)'] if plain else []))


def not_assessed(reason):
    why = (reason or 'the posting page could not be opened').rstrip('.')
    return (f'Not assessed: {why}, so the requirements could not be compared with your CV.',
            f'Not assessed: {why}.')

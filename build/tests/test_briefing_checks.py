"""Checks added 2026-11-30: every named role is a card, expired roles leave the page, Kenya board leads.

Run:  python3 -m unittest discover -s build/tests -v   (from the repo root; stdlib only)
"""
import copy, datetime as dt, glob, json, os, re, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import briefing_lib as bl  # noqa: E402

PROSE_30_NOV = ("Every role on this page, and every one in Dropped, was opened by hand. Nairobi roles verified on employer "
                "pages that this page has no section for: Zeraki AI Engineer (zeraki.app/jobs/ai-engineer-1, KSh 120K-180K, "
                "1-2 years incl. internships, Python and LLM APIs), Neptune Software Database Software Engineer "
                "(BrighterMonday, Oracle/PostgreSQL, posted about 23 Nov), and PentaPay Full Stack Developer and ML Engineer "
                "(pentapay.africa/careers, no years or dates shown). Wellfound was not rerun (browser-only).")


def job(title, company, url, **kw):
    d = dict(rank=1, tier='top', url=url, title=title, company=company, location_as_stated='Nairobi', posted='2026-11-28',
             salary_as_shown='Not shown', experience_asked='Not stated', found_via='test', verified='test',
             fit='fit', gaps='gaps')
    d.update(kw)
    return d


def base_run(**kw):
    r = {'schema_version': 1, 'run_date': '2026-11-30', 'checked_at': '2026-11-30T11:45:00+03:00',
         'sources': {'jobs': ['x'], 'news': ['y']}, 'counts': {'pulled': 1, 'stories': 1},
         'method': {'filtering_summary': 'ok'}, 'jobs': [], 'dropped': [],
         'news': {'groups': [{'id': 'ai', 'stories': [dict(title='t', summary='s', why='w', source='S', date='2026-11-29',
                                                          url='https://example.com/a')]}]}}
    r.update(kw)
    return r


RIANA = dict(title='Junior Software Developer', company='Riana Infotech (RIANA Group)', location='Nairobi', source='Fuzu',
             url='https://riana.zohorecruit.com/jobs/Careers/676824000002014001/JUNIOR-SOFTWARE-DEVELOPER',
             posted='Fuzu 2026-11-30 (Zoho req opened 2026-10-28)', deadline='2026-12-07', fit_note='x', already_applied=False)


class MentionTests(unittest.TestCase):
    def test_extracts_role_phrases(self):
        self.assertEqual(bl.role_mentions(PROSE_30_NOV), ['Zeraki AI Engineer', 'Neptune Software Database Software Engineer',
                                                          'PentaPay Full Stack Developer and ML Engineer'])

    def test_prose_roles_without_cards_fail(self):
        run = base_run(method={'filtering_summary': PROSE_30_NOV})
        errs = bl.validate_mentions(run)
        self.assertEqual(len(errs), 3, errs)
        self.assertIn('Zeraki AI Engineer', errs[0])

    def test_prose_roles_with_cards_pass(self):
        run = base_run(method={'filtering_summary': PROSE_30_NOV}, jobs=[
            job('AI Engineer', 'Zeraki', 'https://www.zeraki.app/jobs/ai-engineer-1', local=True),
            job('Database Software Engineer', 'Neptune Software Ltd', 'https://www.brightermonday.co.ke/listings/x', local=True, rank=2),
            job('Full Stack Developer', 'PentaPay', 'https://www.pentapay.africa/careers', role_anchor='fs', local=True, rank=3),
            job('ML Engineer', 'PentaPay', 'https://www.pentapay.africa/careers', role_anchor='ml', local=True, rank=4)])
        self.assertEqual(bl.validate_mentions(run), [])

    def test_generic_titles_and_earlier_roles_pass(self):
        seen = bl.SeenSet()
        seen.history.append(('2026-10-14', 'surfaced', 'Canonical', 'Junior Ubuntu Software Engineer', ''))
        text = ("Senior Software Engineer roles were filtered. Canonical's Junior Ubuntu Software Engineer is still open "
                "but was shown in October. AI Agent Evaluator listings were US-only.")
        self.assertEqual(bl.validate_mentions(base_run(method={'filtering_summary': text}), seen), [])

    def test_chat_message_is_checked(self):
        errs = bl.validate_mentions(base_run(), extra_texts=[('chat message', 'Also worth a look: Zeraki AI Engineer.')])
        self.assertEqual(len(errs), 1)

    def test_older_runs_are_not_checked(self):
        self.assertEqual(bl.validate_mentions(base_run(run_date='2026-11-27', method={'filtering_summary': PROSE_30_NOV})), [])


class ExpiryTests(unittest.TestCase):
    def test_riana_relist_is_stale(self):
        self.assertEqual(bl.expiry_reason(RIANA, '2026-11-30')[0], 'stale')

    def test_employer_deadline_beats_board_deadline(self):
        j = dict(RIANA, posted='2026-11-30', employer_deadline='12 Nov 2026')
        self.assertEqual(bl.expiry_reason(j, '2026-11-30')[0], 'closed')

    def test_deadline_in_text(self):
        j = job('X', 'Y', 'https://e.com/1', posted='Relisted 2026-11-29, Fuzu closes 2026-11-20')
        self.assertEqual(bl.expiry_reason(j, '2026-11-30', check_age=False)[0], 'closed')
        j['posted'] = 'Relisted 2026-11-29, Fuzu closes 2026-12-06'
        self.assertIsNone(bl.expiry_reason(j, '2026-11-30', check_age=False))

    def test_evergreen_remote_rows_not_age_checked(self):
        j = job('Python Software Engineer', 'Canonical', 'https://job-boards.greenhouse.io/canonical/jobs/1', tier='evergreen',
                posted='Always-open Greenhouse req (first published 2024-11-15)')
        run = base_run(jobs=[j])
        self.assertEqual(bl.expired_entries(run), [])

    def test_drop_expired_moves_rows(self):
        run = base_run(jobs=[job('Old', 'Acme', 'https://e.com/old', local=True, posted='2026-10-01'),
                             job('New', 'Acme', 'https://e.com/new', local=True, rank=2)],
                       feed_jobs=[copy.deepcopy(RIANA)], feed_health={'Fuzu': {'signed_in': False}})
        out = bl.drop_expired(run)
        self.assertEqual(out, {'jobs': 1, 'kenya': 0, 'feed': 1})
        self.assertEqual([j['title'] for j in run['jobs']], ['New'])
        self.assertEqual(run['jobs'][0]['rank'], 1)
        self.assertEqual(run['dropped'][0]['reason_code'], 'stale')
        self.assertEqual(run['feed_jobs'], [])
        self.assertEqual(run['feed_excluded'][0]['reason'], 'older than 30 days')
        self.assertEqual(bl.validate_listing_rules(run), [])

    def test_feed_row_also_dropped_as_closed_fails(self):
        f = dict(RIANA, posted='2026-11-30')
        run = base_run(feed_jobs=[f], feed_health={'Fuzu': {'signed_in': False}},
                       dropped=[dict(url=RIANA['url'], title='Junior Software Developer', company='Riana Infotech Limited (RIANA Group)',
                                     location_as_stated='Nairobi', reason='closed: deadline 12 Nov', reason_code='closed')])
        self.assertTrue(bl.validate_listing_rules(run))

    def test_employer_deadline_required_from_1_dec(self):
        run = base_run(run_date='2026-12-01', jobs=[job('AI Engineer', 'Zeraki', 'https://z.app/1', local=True, posted='2026-11-30')])
        self.assertTrue(any('employer_deadline' in e for e in bl.validate_listing_rules(run)))
        run['jobs'][0]['employer_deadline'] = 'Not shown'
        self.assertEqual(bl.validate_listing_rules(run), [])


class InputAndLeadTests(unittest.TestCase):
    def test_input_coverage(self):
        run = base_run(local_jobs={'status': 'ok', 'jobs': [{'title': 'A', 'company': 'B', 'url': 'https://e.com/a'}]})
        inputs = [{'title': 'A', 'company': 'B', 'url': 'https://e.com/a'}, {'title': 'Data Analyst', 'company': 'C', 'url': 'https://e.com/c'}]
        errs = bl.input_coverage(run, inputs)
        self.assertEqual(len(errs), 1)
        self.assertIn('https://e.com/c', errs[0])

    def test_kenya_board_leads_become_local_cards(self):
        gen = dt.datetime(2026, 11, 30, 6, 50, tzinfo=bl.EAT).isoformat()
        data = {'generated_at': gen, 'sections': {'board_jobs': {'items': [
            {'title': 'AI Engineer \u2014 Zeraki', 'url': 'https://www.zeraki.app/jobs/ai-engineer-1', 'source': 'Careers-watchlist', 'region': 'Kenya'},
            {'title': 'Database Software Engineer', 'company': 'Neptune Software', 'url': 'https://www.brightermonday.co.ke/listings/x',
             'source': 'BrighterMonday', 'region': 'Kenya'},
            {'title': 'Backend Engineer', 'company': 'Far', 'url': 'https://e.com/far', 'source': 'Remotive', 'region': 'US'}]}}}
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
            json.dump(data, f)
        try:
            run = base_run(jobs=[job('AI Engineer', 'Zeraki', 'https://www.zeraki.app/jobs/ai-engineer-1', local=True, hand_checked='Hand-checked 30 Nov')])
            note = bl.attach_kenya_board_leads(run, f.name)
            self.assertIn('added 1', note)
            added = run['jobs'][-1]
            self.assertEqual((added['company'], added['local'], added['unchecked'], added['rank']), ('Neptune Software', True, True, 2))
            self.assertIn('no render.py output', bl.attach_kenya_board_leads(base_run(run_date='2026-12-01'), f.name))
        finally:
            os.unlink(f.name)

    def test_applied_on_run_day_does_not_hide_that_days_cards(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, 'applied.csv')
            with open(log, 'w') as f:
                f.write('date,title,company,url,status\n2026-11-30,Database Software Engineer,Neptune Software,https://e.com/n,submitted\n'
                        '2026-11-20,Old Role,Acme,https://e.com/o,submitted\n')
            old = bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH
            bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = log, os.path.join(d, 'none.txt')
            try:
                seen = bl.already_surfaced(d, '2026-11-30')
                self.assertNotIn(bl._url_key('https://e.com/n'), seen)
                self.assertIn(bl._url_key('https://e.com/o'), seen)
                self.assertIn(bl._url_key('https://e.com/n'), bl.already_surfaced(d, '2026-12-01'))
            finally:
                bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = old


class SummaryTests(unittest.TestCase):
    def test_source_failures_lead_the_message(self):
        run = bl.normalise_run(base_run(jobs=[job('AI Engineer', 'Zeraki', 'https://z.app/1', local=True)],
                                        search_health={'sources': [{'name': 'Wellfound', 'ok': False, 'error': 'browser pass missing'}]}))
        text = bl.chat_summary(run, None, 'https://example.com/')
        self.assertTrue(text.startswith('Source problems: Wellfound'))
        self.assertIn('Kenya-based in the list: Zeraki AI Engineer', text)


class PublishedRunsTests(unittest.TestCase):
    def test_every_published_run_still_validates(self):
        for f in sorted(glob.glob(os.path.join(REPO, 'data', 'runs', '*.json'))):
            r = bl.normalise_run(bl.load_run(f))
            errs, _ = bl.validate_run(r, os.path.basename(f)[:10])
            self.assertEqual(errs, [], f)



# ---------------------------------------------------------------- 2026-12-03 data-quality fixes
def _kept(title, company, url, **kw):
    d = dict(title=title, company=company, url=url, source='Himalayas', location='Worldwide', loc_status='worldwide',
             posted='2026-12-02', fit_score=2, fit_terms=dict(plus=['python'], minus=[]), desc='Remote role', shortlist=True)
    d.update(kw)
    return d


class TitleSuffixTest(unittest.TestCase):
    def test_title_suffixes_are_different_roles(self):
        a = bl._ct_key('Rise Data Labs', 'AI Training Specialist - Arabic Fluency Required')
        b = bl._ct_key('Rise Data Labs', 'AI Training Specialist - Python Developer')
        self.assertNotEqual(a, b)
        self.assertFalse(bl._ct_match(b, [a]))
        self.assertTrue(bl._ct_match(a, [a]))

    def test_place_and_mode_words_and_brackets_are_still_ignored(self):
        k = bl._ct_key('Acme', 'Python Developer')
        for t in ('Python Developer - Nairobi, Kenya', 'Python Developer (Remote)', 'Python Developer [Contract]',
                  'Python Developer II'):
            self.assertTrue(bl._ct_match(bl._ct_key('Acme Inc', t), [k]), t)

    def test_accented_titles_fold(self):
        self.assertEqual(bl._norm_title('Engenheiro de Software Sênior'), bl._norm_title('Engenheiro de Software Senior'))

    def test_build_and_live_title_keys_stay_in_step(self):
        sys.path.insert(0, '/workspace/job-search-plus/live')
        argv, sys.argv = sys.argv, ['remote_live.py', '2026-12-03', '--skip-kenya']
        os.environ.setdefault('REMOTE_LIVE_DRY', '1')
        try:
            import remote_live as rl
        except ImportError:
            self.skipTest('remote_live not importable')
        finally:
            sys.argv = argv
        for t in ('AI Training Specialist - Python Developer', 'Python Developer (Remote) - Kenya', 'Engenheiro Sênior | TF | Remoto',
                  'Backend Engineer, AI Catalog', 'Jr. Developer'):
            self.assertEqual(rl.norm_title(t), bl._norm_title(t), t)


class SeniorAccentTest(unittest.TestCase):
    def test_senior_spellings(self):
        for t in ('Desenvolvedor Python Sênior', 'Ingeniero Sénior', 'SENIOR Engineer', 'Sr Developer', 'Sr. Developer',
                  'Snr Developer', 'Python Developer (Senior)'):
            self.assertTrue(bl.is_senior_title(t), t)
        for t in ('Junior Python Developer', 'Machine Learning Engineer', 'Software Engineer'):
            self.assertFalse(bl.is_senior_title(t), t)

    def test_fit_group_treats_accented_senior_as_not_strong(self):
        self.assertNotEqual(bl.fit_group(dict(title='Desenvolvedor Python Sênior', gaps='', fit='', experience_asked='Not stated')), 'strong')


class LiveKeptAccountingTest(unittest.TestCase):
    """Every kept live role must end as a card, a feed/Kenya row, a dropped row with a reason, or an already-shown role."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = d = self.tmp.name
        os.makedirs(os.path.join(d, 'data', 'runs'))
        self.log = os.path.join(d, 'applied.csv')
        with open(self.log, 'w') as f:
            f.write('date,title,company,url,status\n2026-11-03,Software QA Intern,BURN,https://e.com/burn-qa,submitted\n')
        with open(os.path.join(d, 'reviewed.txt'), 'w') as f:
            f.write('')
        self.old = bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH
        bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = self.log, os.path.join(d, 'reviewed.txt')
        self.kept = [
            _kept('Python Developer', 'Provectus', 'https://himalayas.app/p1'),                          # card
            _kept('Machine Learning Engineer', 'Numrah', 'https://himalayas.app/n1'),                    # card
            _kept('Python Support Developer', 'Misc', 'https://himalayas.app/m1', fit_score=-2,
                  fit_terms=dict(plus=[], minus=['support'])),                                           # no fit
            _kept('Python Developer', 'Lockco', 'https://himalayas.app/l1', loc_status='unconfirmed',
                  location='Poland'),                                                                    # location
            _kept('Python Developer', 'UsOnly', 'https://himalayas.app/u1',
                  desc='Location: Remote - United States'),                                     # US lock
            _kept('Software QA Intern', 'BURN', 'https://himalayas.app/b1'),                             # applied
        ]
        self.live = os.path.join(d, 'remote-live-2026-12-03.json')
        with open(self.live, 'w') as f:
            json.dump(dict(kept=self.kept), f)

    def tearDown(self):
        bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = self.old
        self.tmp.cleanup()

    def _run(self):
        run = base_run(run_date='2026-12-03', jobs=[])
        seen = bl.already_surfaced(self.repo, '2026-12-03')
        note = bl.attach_unchecked_new(run, self.live, seen)
        return run, seen, note

    def test_every_kept_role_is_a_card_or_a_dropped_row_with_a_reason(self):
        run, seen, note = self._run()
        cards = {j['company'] for j in run['jobs']}
        dropped = {d['company']: d for d in run['dropped']}
        self.assertEqual(cards, {'Provectus', 'Numrah'})
        self.assertEqual(set(dropped), {'Misc', 'Lockco', 'UsOnly'})
        self.assertEqual(dropped['Misc']['reason_code'], 'stack')
        self.assertIn('support', dropped['Misc']['reason'])
        self.assertEqual(dropped['Lockco']['reason_code'], 'location')
        self.assertEqual(dropped['UsOnly']['reason_code'], 'location')
        for d in dropped.values():
            self.assertTrue(d['reason'] and d['reason_code'] in bl.DROP_REASONS and d['company'] and d['url'])
        self.assertIn('1 already shown or applied to', note)
        self.assertEqual(bl.reconcile_live_kept(run, self.live, seen).split(':')[0], 'live roles accounted for')
        # the invariant: no kept role is unaccounted for
        self.assertNotIn('WARNING', bl.reconcile_live_kept(run, self.live, seen))

    def test_hand_written_unchecked_row_below_the_bar_becomes_a_dropped_row(self):
        run = base_run(run_date='2026-12-03', jobs=[
            job('Python Support Developer', 'Misc', 'https://himalayas.app/m1', unchecked=True),
            job('Python Developer', 'Ghost', 'https://himalayas.app/ghost', unchecked=True)])
        bl.attach_unchecked_new(run, self.live, bl.already_surfaced(self.repo, '2026-12-03'))
        urls = {d['url']: d for d in run['dropped']}
        self.assertEqual(urls['https://himalayas.app/m1']['reason_code'], 'stack')
        self.assertIn('live-search kept list', urls['https://himalayas.app/ghost']['reason'])
        self.assertEqual(sum(d['url'] == 'https://himalayas.app/m1' for d in run['dropped']), 1)   # not twice

    def test_reconcile_catches_a_role_a_later_step_removed_without_a_reason(self):
        run, seen, _ = self._run()
        run['jobs'] = [j for j in run['jobs'] if j['company'] != 'Numrah']          # a later step loses a card
        msg = bl.reconcile_live_kept(run, self.live, seen)
        self.assertTrue(msg.startswith('WARNING'))
        self.assertIn('Numrah', msg)
        row = [d for d in run['dropped'] if d['company'] == 'Numrah'][0]
        self.assertEqual(row['reason_code'], 'other')
        self.assertIn('no reason', row['reason'])
        self.assertNotIn('WARNING', bl.reconcile_live_kept(run, self.live, seen))   # second pass: now accounted for

    def test_suffix_variant_is_not_hidden_by_an_earlier_different_role(self):
        os.makedirs(os.path.join(self.repo, 'data', 'runs'), exist_ok=True)
        with open(os.path.join(self.repo, 'data', 'runs', '2026-11-30.json'), 'w') as f:
            json.dump(base_run(run_date='2026-11-30', jobs=[
                job('AI Training Specialist - Arabic Fluency Required', 'Rise Data Labs', 'https://himalayas.app/rise-ar')]), f)
        bl.write_ledger(self.repo, '2026-12-03')
        seen = bl.already_surfaced(self.repo, '2026-12-03')
        self.assertFalse(bl.seen_blocks(seen, ['https://himalayas.app/rise-py'], 'Rise Data Labs',
                                        'AI Training Specialist - Python Developer', '2026-12-02')[0])
        self.assertTrue(bl.seen_blocks(seen, ['https://himalayas.app/rise-ar'], 'Rise Data Labs',
                                       'AI Training Specialist - Arabic Fluency Required', '2026-11-30')[0])



class AiTrainerFamilyDropTest(unittest.TestCase):
    """Rise Data Labs 'AI Training Specialist - \u2026' and similar annotation/AI-trainer roles go to a
    single grouped dropped row, not the cards (2026-12-03)."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = d = self.tmp.name
        os.makedirs(os.path.join(d, 'data', 'runs'))
        self.log = os.path.join(d, 'applied.csv')
        with open(self.log, 'w') as f:
            f.write('date,title,company,url,status\n')
        open(os.path.join(d, 'reviewed.txt'), 'w').close()
        self.old = bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH
        bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = self.log, os.path.join(d, 'reviewed.txt')

    def tearDown(self):
        bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = self.old
        self.tmp.cleanup()

    def _live(self, kept):
        path = os.path.join(self.tmp.name, 'remote-live-2026-12-03.json')
        with open(path, 'w') as f:
            json.dump(dict(kept=kept), f)
        return path

    def test_pattern_matches_the_family_and_not_engineering_roles(self):
        for t in ('AI Training Specialist - Python Developer', 'Mathematics AI Training Specialist',
                  'AI Data Annotation and SQL Specialist', 'Generative AI Content Reviewer',
                  'Video Production Specialist for AI Training', 'AI Sound Engineering Trainer',
                  'Legal Document Analysis for AI Training', 'Entry-Level Remote Job - Generative AI Content Reviewer',
                  'Radiologist — Medical Imaging AI Evaluation', 'AI Sound Engineering Specialist',
                  'Radiological Health AI Specialist'):
            self.assertTrue(bl.is_ai_trainer_or_annotation_title(t), t)
        for t in ('Junior AI/ML Engineer (GenAI, AWS)', 'Machine Learning Engineer',
                  'Remote FullStack Engineer \u2013 React + Django \u2013 AI Systems',
                  'Software Engineer \u2014 AI Code Ranking', 'Python Developer', 'Forward Deployed Engineer'):
            self.assertFalse(bl.is_ai_trainer_or_annotation_title(t), t)

    def test_family_at_one_company_is_one_dropped_row_not_cards(self):
        kept = [
            _kept('Junior AI/ML Engineer (GenAI, AWS)', 'Provectus', 'https://himalayas.app/p1'),
            _kept('AI Training Specialist - Python Developer', 'Rise Data Labs', 'https://himalayas.app/rise-py'),
            _kept('AI Training Specialist - Arabic Fluency Required', 'Rise Data Labs', 'https://himalayas.app/rise-ar'),
            _kept('AI Data Annotation and SQL Specialist', 'Rise Data Labs', 'https://himalayas.app/rise-ann'),
            _kept('Machine Learning Engineer', 'Numrah', 'https://himalayas.app/n1'),
        ]
        run = base_run(run_date='2026-12-03', jobs=[])
        seen = bl.already_surfaced(self.repo, '2026-12-03')
        note = bl.attach_unchecked_new(run, self._live(kept), seen)
        companies = {j['company'] for j in run['jobs']}
        self.assertEqual(companies, {'Provectus', 'Numrah'})
        rise_cards = [j for j in run['jobs'] if 'Rise' in (j.get('company') or '')]
        self.assertEqual(rise_cards, [])
        groups = [d for d in run['dropped'] if d.get('company') == 'Rise Data Labs']
        self.assertEqual(len(groups), 1)
        g = groups[0]
        self.assertEqual(g['reason_code'], 'stack')
        self.assertIn('not an engineering role', g['reason'].lower())
        self.assertEqual(g['grouped_count'], 3)
        self.assertTrue(g['grouped'])
        self.assertEqual(len(g['also_on']), 2)
        # every member URL is accounted for so the silent-path check stays quiet
        msg = bl.reconcile_live_kept(run, self._live(kept), seen)
        self.assertNotIn('WARNING', msg)
        self.assertIn('3 AI-training/annotation listing(s)', note)

    def test_grouped_row_stops_members_coming_back_the_next_day(self):
        kept = [
            _kept('AI Training Specialist - Python Developer', 'Rise Data Labs', 'https://himalayas.app/rise-py'),
            _kept('AI Training Specialist - JavaScript Focus', 'Rise Data Labs', 'https://himalayas.app/rise-js'),
        ]
        run = base_run(run_date='2026-12-03', jobs=[])
        bl.attach_unchecked_new(run, self._live(kept), bl.already_surfaced(self.repo, '2026-12-03'))
        with open(os.path.join(self.repo, 'data', 'runs', '2026-12-03.json'), 'w') as f:
            json.dump(run, f)
        bl.write_ledger(self.repo, '2026-12-04')
        seen = bl.already_surfaced(self.repo, '2026-12-04')
        self.assertTrue(bl.seen_blocks(seen, ['https://himalayas.app/rise-py'], 'Rise Data Labs',
                                       'AI Training Specialist - Python Developer', '2026-12-02')[0])
        self.assertTrue(bl.seen_blocks(seen, ['https://himalayas.app/rise-js'], 'Rise Data Labs',
                                       'AI Training Specialist - JavaScript Focus', '2026-12-02')[0])

    def test_a_lone_listing_is_still_dropped_with_the_same_reason(self):
        kept = [_kept('AI Training Specialist - STEM Focus', 'Acme', 'https://himalayas.app/acme-stem')]
        run = base_run(run_date='2026-12-03', jobs=[])
        bl.attach_unchecked_new(run, self._live(kept), bl.already_surfaced(self.repo, '2026-12-03'))
        self.assertEqual(run['jobs'], [])
        self.assertEqual(len(run['dropped']), 1)
        self.assertEqual(run['dropped'][0]['title'], 'AI Training Specialist - STEM Focus')
        self.assertIn('not an engineering role', run['dropped'][0]['reason'].lower())
        self.assertFalse(run['dropped'][0].get('grouped'))


if __name__ == '__main__':
    unittest.main()


# ---------------------------------------------------------------- 2026-12-01 regressions: company, Kenya, coverage
def _fake_fetch(table):
    return lambda url, date, hint: dict(table.get(url) or {'status': 'failed', 'reason': 'HTTP 503 after retries'})


class CompanyFromPostingTest(unittest.TestCase):
    def _run(self, *jobs):
        return base_run(run_date='2026-12-01', jobs=[dict(j) for j in jobs])

    def test_company_read_from_posting_replaces_placeholder(self):
        r = self._run(job('DATA ANALYST', '', 'https://www.brightermonday.co.ke/listings/a', local=True, unchecked=True,
                          gaps='Unchecked. Open the posting to confirm it is still open.'))
        note = bl.enrich_cards(r, fetch=_fake_fetch({'https://www.brightermonday.co.ke/listings/a': dict(
            status='verified', company='Eezy Track Limited', company_source='JSON-LD JobPosting', title='DATA ANALYST',
            location='Nairobi, Kenya', deadline='2026-12-31', posted='2026-11-28')}))
        j = r['jobs'][0]
        self.assertEqual(j['company'], 'Eezy Track Limited', note)
        self.assertNotIn('unchecked', j)
        self.assertTrue(j['hand_checked'].startswith('Posting checked'))
        self.assertNotIn('Unchecked', j['gaps'])

    def test_never_not_shown_on_the_listing(self):
        r = self._run(job('Dev', 'Not shown on the listing', 'https://x.example/careers/dev', local=True, unchecked=True))
        bl.enrich_cards(r, fetch=_fake_fetch({'https://x.example/careers/dev': dict(status='no_company', title='Dev')}))
        self.assertEqual(r['jobs'][0]['company'], bl.NOT_NAMED)
        r2 = self._run(job('Dev', '', 'https://y.example/dev', local=True, unchecked=True))
        bl.enrich_cards(r2, fetch=_fake_fetch({}))
        self.assertTrue(r2['jobs'][0]['unchecked'])
        self.assertIn('HTTP 503', r2['jobs'][0]['company'] + r2['jobs'][0]['gaps'])
        self.assertNotIn('not shown on the listing', r2['jobs'][0]['company'].lower())

    def test_expired_posting_is_dropped(self):
        r = self._run(job('Dev', 'Acme', 'https://acme.example/jobs/1', local=True, unchecked=True))
        bl.enrich_cards(r, fetch=_fake_fetch({'https://acme.example/jobs/1': dict(status='expired', reason='deadline 2026-11-20 has passed')}))
        self.assertEqual(r['jobs'], [])
        self.assertIn('deadline 2026-11-20', r['dropped'][-1]['reason'])

    def test_generated_rows_have_no_placeholder_company(self):
        row = bl.unchecked_job_from_kept(dict(url='https://a.example/1', title='Python Developer', source='Himalayas'))
        self.assertNotIn('not shown', row['company'].lower())

    def test_enrich_parses_jsonld_graph_reference(self):
        sys.path.insert(0, bl.JSP_LIVE)
        import enrich
        h = ('<script type="application/ld+json">{"@graph":[{"@type":"JobPosting","title":"DATA ANALYST",'
             '"validThrough":"2026-12-27T00:00:00Z","datePosted":"2026-11-28","hiringOrganization":{"@id":"#org"},'
             '"jobLocation":{"address":{"addressLocality":"Nairobi","addressCountry":"KE"}}},'
             '{"@type":"Organization","@id":"#org","name":"Futuristic Ltd"}]}</script>')
        info = enrich.from_jsonld(h)
        self.assertEqual(info['company'], 'Futuristic Ltd')
        self.assertEqual(info['deadline'], '2026-12-27')
        self.assertIn('Nairobi', info['location'])


class KenyaClassificationTest(unittest.TestCase):
    EMP = {'pesapal', 'safaricom', 'safaricom plc', 'cellulant'}

    def test_kenyan_employer_goes_to_kenya_section(self):
        r = base_run(run_date='2026-12-01', jobs=[job('IT Support Officer', 'Pesapal', 'https://pesapal.careers-page.com/jobs/1',
                                                      location_as_stated='Remote')])
        bl.classify_kenya(r, employers=self.EMP)
        self.assertTrue(r['jobs'][0]['local'])
        self.assertEqual(r['jobs'][0]['kenya_reason'], 'Kenyan employer')

    def test_kenyan_town_and_ke_domain(self):
        self.assertEqual(bl.kenya_reason(dict(location_as_stated='Mombasa', company='X'), self.EMP), 'posting location is in Kenya')
        self.assertEqual(bl.kenya_reason(dict(location_as_stated='Hybrid', company='X', url='https://jobs.zeraki.co.ke/a'), self.EMP),
                         'employer site is a .ke domain')
        self.assertIsNone(bl.kenya_reason(dict(location_as_stated='Hybrid', url='https://www.brightermonday.co.ke/x'), self.EMP))

    def test_remote_open_to_kenya_stays_remote(self):
        r = base_run(run_date='2026-12-01', jobs=[job('AI Engineer', 'circuscompany', 'https://himalayas.app/x',
                                                      location_as_stated='Remote, open to all countries')])
        bl.classify_kenya(r, employers=self.EMP)
        self.assertFalse(r['jobs'][0].get('local'))

    def test_config_list_loads(self):
        emp = bl.kenya_employers()
        if not emp:
            self.skipTest('job-search-plus config not on this machine')
        for name in ('pesapal', 'safaricom', 'cellulant', 'britam', 'craft silicon'):
            self.assertTrue(bl.is_kenyan_employer(name, emp), name)

    def test_kenya_cards_render_in_kenya_section(self):
        r = base_run(run_date='2026-12-01', jobs=[job('IT Support Officer', 'Pesapal', 'https://p.example/1', local=True,
                                                      hand_checked='Posting checked 1 Dec', employer_deadline='2026-12-31')])
        r = bl.normalise_run(r)
        page = bl.render_run_page(r, None, '', False)
        kenya = page[page.index('id="kenya"'):]
        self.assertIn('Pesapal', kenya)
        jobs_part = page[page.index('id="jobs"'):page.index('id="kenya"')]
        self.assertNotIn('IT Support Officer', jobs_part)


class CoverageReportingTest(unittest.TestCase):
    def test_partial_coverage_is_a_source_problem(self):
        r = base_run(run_date='2026-12-01')
        r['search_health'] = {'sources': [], 'coverage': [
            dict(source='LinkedIn (Nairobi + remote in Kenya)', read=5, total=7, unit='searches read to the last page',
                 complete=False, note='time budget'),
            dict(source='Fuzu (public IT category, last week)', read=111, total=111, unit='listings', complete=True)]}
        probs = bl.coverage_problems(r)
        self.assertEqual(len(probs), 1)
        self.assertIn('5 of 7', probs[0])
        msg = bl.chat_summary(r, None, 'https://x')
        self.assertTrue(msg.startswith('Source problems:'), msg)
        self.assertIn('LinkedIn', msg.splitlines()[0])
        self.assertIn('partial coverage', bl._health_html(r['search_health']))

    def test_complete_coverage_is_quiet(self):
        r = base_run(run_date='2026-12-01')
        r['search_health'] = {'sources': [], 'coverage': [dict(source='MyJobMag', read=16, total=16, unit='x', complete=True)]}
        self.assertEqual(bl.coverage_problems(r), [])

    def test_attach_coverage_from_live_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'remote-live-2026-12-01.json')
            json.dump({'coverage': [dict(source='MyJobMag (public listings)', read=15, total=16, unit='listings', complete=False)]}, open(p, 'w'))
            r = base_run(run_date='2026-12-01')
            note = bl.attach_coverage(r, p)
            self.assertIn('1 partial', note)


class FitSplitTest(unittest.TestCase):
    def _run(self, *jobs):
        return base_run(run_date='2026-12-01', jobs=[dict(j) for j in jobs])

    def test_strong_maybe_and_student_drop(self):
        r = self._run(job('Junior Software Developer', 'Adrian Group', 'https://a/1', local=True, tier='stretch', experience_months=24),
                      job('Full Stack Developer', 'X', 'https://a/2', local=True, tier='stretch', experience_months=12),
                      job('Cloud Engineer', 'Onfon', 'https://a/3', local=True, tier='stretch'),
                      job('Python Developer', 'Y', 'https://a/4', local=True, tier='stretch', experience_months=48),
                      job('Attachment/ Internship- ICT', 'KRA', 'https://a/5', local=True, tier='stretch'),
                      job('Data Science Intern', 'Diageo', 'https://a/6', local=True, tier='stretch', student_only=True))
        note = bl.split_fit(r)
        groups = {j['company']: j['fit_group'] for j in r['jobs']}
        self.assertEqual(groups, {'Adrian Group': 'strong', 'X': 'strong', 'Onfon': 'maybe', 'Y': 'maybe'}, note)
        self.assertEqual([j['fit_group'] for j in r['jobs']], ['strong', 'strong', 'maybe', 'maybe'])
        self.assertEqual(sum('current students' in d['reason'] for d in r['dropped']), 2)


    def test_two_year_rule_and_php_backend(self):
        g = lambda **kw: bl.fit_group(job(kw.pop('title'), 'C', 'https://a/x', **kw))
        self.assertEqual(g(title='SOFTWARE DEVELOPER / MULTIMEDIA SPECIALIST', experience_months=24.0), 'strong')   # no junior word
        self.assertEqual(g(title='Analytics Engineer', experience_months=24.0), 'maybe')                         # not a dev title
        self.assertEqual(g(title='AI and Automation Developer', experience_months=36.0), 'maybe')                # 3+ years
        self.assertEqual(g(title='Laravel Backend Engineer', experience_asked='Not stated on the posting'), 'strong')
        self.assertEqual(g(title='Senior Laravel Developer', experience_asked='Not stated on the posting'), 'maybe')
        self.assertEqual(g(title='Python Developer', experience_asked='Not stated on the posting'), 'maybe')    # unknown years
        self.assertEqual(g(title='Lead Full Stack Engineer', experience_months=12), 'maybe')
        self.assertEqual(g(title='Full Stack Engineering Manager', experience_months=12), 'maybe')
        self.assertEqual(g(title='Principal Python Engineer', experience_months=12), 'maybe')
        self.assertEqual(g(title='Python Software Engineer - Ubuntu Hardware Certification Team', experience_months=1), 'strong')
        self.assertEqual(g(title='Data Analyst-Intern', experience_months=1), 'maybe')

    def test_coverage_line(self):
        r = base_run(run_date='2026-12-01')
        r['search_health'] = {'coverage': [dict(source='LinkedIn (Nairobi + remote in Kenya)', read=7, total=7,
                                                unit='searches read to the last page', complete=True),
                                           dict(source='Remotive', read=120, total=None, unit='postings', complete=True)]}
        line = bl.coverage_line(r)
        self.assertIn('LinkedIn 7 of 7 searches', line)
        self.assertIn('all read to the end', line)
        # 17 Nov message format (restored 2026-12-01): no coverage line when every source was read in full
        self.assertNotIn('Coverage:', bl.chat_summary(r, None, 'https://x'))

    def test_student_text_detection(self):
        self.assertTrue(bl.requirement_facts('ICT Intern', 'Applicants must be currently enrolled in a university.')['student_only'])
        self.assertIsNone(bl.requirement_facts('Graduate Intern', 'Open to graduates who completed their degree in 2025.')['student_only'])
        self.assertEqual(bl.requirement_facts('Dev', 'At least 3 years of relevant experience in Python.')['experience_months'], 36)

    def test_kenya_list_is_strong_fit_first_without_a_maybe_toggle(self):
        r = self._run(job('Cloud Engineer', 'Onfon', 'https://a/3', local=True, fit_group='maybe', hand_checked='Posting checked 1 Dec'),
                      job('Full Stack Developer', 'X', 'https://a/2', local=True, fit_group='strong', hand_checked='Posting checked 1 Dec'))
        page = bl.render_run_page(bl.normalise_run(r), None, '', False)
        k = page[page.index('id="kenya"'):]
        self.assertLess(k.index('https://a/2'), k.index('https://a/3'))
        self.assertNotIn('fit-maybe', page)
        self.assertNotIn('Strong fit', page)


def skeleton(page):
    """Section/toggle outline of a briefing page: eyebrows, h2/h3 headings (job and story titles excluded), collapsible
    summaries, filter buttons and the search box, with numbers and dates removed."""
    page = re.sub(r'(?s)<(style|script)>.*?</\1>', '', page)
    out = []
    for m in re.finditer(r'<(h2|h3|summary|button|p class="eyebrow")([^>]*)>(.*?)</(?:h2|h3|summary|button|p)>|<(input) id="job-search"', page, re.S):
        if m.group(4):
            out.append('search box')
            continue
        tag, attrs, inner = m.group(1).split()[0], m.group(2), m.group(3)
        if 'local-title' in attrs or (tag == 'h3' and 'id="news-' in attrs):
            continue
        txt = re.sub(r'<span class="(n|count)">.*?</span>|<span class="visually-hidden">.*?</span>', '', inner, flags=re.S)
        txt = re.sub(r'<span>.*?</span>', '', txt, flags=re.S) if tag == 'summary' else txt
        txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', txt)).strip()
        txt = re.sub(r'\d+ (January|February|March|April|May|June|July|August|September|October|November|December)', 'DATE', txt)
        out.append(f'{tag}: {txt}')
    return out


class Nov17StructureTest(unittest.TestCase):
    """2026-12-01, Ben: "Can we just have the same structure we had exactly 2 weeks ago?" The page keeps the
    17 Nov 2026 sections, headings, order and toggles; Kenya-based cards sit in the Roles in Nairobi list."""
    def _run(self):
        r = base_run(run_date='2026-12-01', jobs=[
            job('Full Stack Developer', 'RemoteCo', 'https://r/1', location_as_stated='Remote (worldwide)', experience_months=12),
            job('Python Engineer', 'RemoteCo2', 'https://r/2', location_as_stated='Remote', experience_months=48),
            job('IT Support Officer', 'Pesapal', 'https://p/1', local=True, location_as_stated='Kampala, Uganda',
                hand_checked='Posting checked 1 Dec', employer_deadline='2026-12-31'),
            job('System Administrator I', 'Bomet University College', 'https://b/1', local=True, unchecked=True,
                gaps='Unchecked: could not open the posting page (HTTP Error 507: Insufficient Storage). ')],
            dropped=[dict(job('Old Role', 'Gone Co', 'https://d/1'), reason='Spain only.', reason_code='location')])
        r['news']['groups'] = [{'id': g, 'stories': [dict(title='t', summary='s', why='w', source='S', date='2026-11-29',
                                                            url=f'https://example.com/{g}')]} for g in ('ai', 'startups', 'hiring', 'kenya')]
        r['local_jobs'] = {'status': 'ok', 'date': '2026-12-01', 'sources_checked': ['LinkedIn'], 'errors': [],
                           'generated_at': '2026-12-01T07:20:00+03:00',
                           'jobs': [dict(title='AI & Automation Engineer', company='BURN', url='https://l/1', location='Nairobi', source='LinkedIn')]}
        r['feed_jobs'] = [dict(title='IT Officer', company='Ignite', url='https://f/1', source='MyJobMag personalised', fit_note='x')]
        r['feed_health'] = {'MyJobMag personalised': {'signed_in': True, 'pulled': 25, 'kept': 1}}
        r['search_health'] = {'sources': [], 'coverage': [dict(source='Wellfound (browser)', read=70, total=892, unit='results', complete=False)]}
        return bl.normalise_run(r)

    def _prev(self):
        return bl.normalise_run(base_run(run_date='2026-11-30', jobs=[job('Gone Role', 'Old Co', 'https://g/1')]))

    def test_same_outline_as_the_17_november_page(self):
        ref = os.path.join(REPO, 'archive', '2026-11-17', 'index.html')
        if not os.path.exists(ref):
            self.skipTest('17 Nov archive page not in this checkout')
        with open(ref, encoding='utf-8') as f:
            want = skeleton(f.read())
        got = skeleton(bl.render_run_page(self._run(), self._prev(), '', False))
        # 17 Nov only had Top fit cards; this fixture also has a Stretch tier
        self.assertEqual([x for x in got if x != 'h3: Stretch'], want)

    def test_kenya_cards_and_message(self):
        page = bl.render_run_page(self._run(), self._prev(), '', False)
        kenya = page[page.index('id="kenya"'):page.index('id="news"')]
        for s_ in ('Pesapal', 'Kampala, Uganda', 'Closes 2026-12-31', 'BURN', 'Unchecked: could not open the posting page (HTTP Error 507',
                   'From your feeds'):
            self.assertIn(s_, kenya)
        self.assertNotIn('Pesapal', page[page.index('id="jobs"'):page.index('id="kenya"')])
        self.assertIn('Source problems (partial coverage):', page[:page.index('<main>')])
        msg = bl.chat_summary(self._run(), self._prev(), 'https://benweru.github.io/morning-briefing/').splitlines()
        self.assertEqual(msg[0], 'Source problems: Wellfound (browser) partial (70 of 892 results).')
        self.assertTrue(msg[1].startswith('Morning briefing, Tuesday, 1 December 2026: 2 remote roles open to Kenya (2 new, 1 no longer listed)'), msg[1])
        self.assertEqual(msg[2], 'Kenya jobs: 2 roles from the Kenya job boards and careers pages and 1 Nairobi role from LinkedIn.')
        self.assertTrue(msg[3].startswith('From your feeds: 1 role from MyJobMag personalised'))
        self.assertEqual(msg[-1], 'https://benweru.github.io/morning-briefing/')


class RemoteFirstTest(unittest.TestCase):
    def test_worldwide_country_list_is_remote(self):
        countries = ', '.join(['Afghanistan', 'Albania', 'Kenya', 'Kosovo', 'Spain', 'Uganda', 'Zambia'])
        r = base_run(run_date='2026-12-01', jobs=[
            job('Rockstar Fullstack Developer', 'Manara', 'https://himalayas.app/x', local=True,
                kenya_reason='posting location is in Kenya', location_as_stated=countries)])
        bl.classify_kenya(r, employers=set())
        self.assertFalse(r['jobs'][0]['local'])

    def test_canonical_on_a_kenyan_board_is_remote(self):
        r = base_run(run_date='2026-12-01', jobs=[
            job('Python Software Engineer', 'Canonical', 'https://www.brightermonday.co.ke/listings/x', local=True, location_as_stated='Kenya'),
            job('IT Support Officer', 'Pesapal', 'https://p/1', location_as_stated='Kampala, Uganda')])
        bl.classify_kenya(r)
        self.assertEqual({j['company']: bool(j.get('local')) for j in r['jobs']}, {'Canonical': False, 'Pesapal': True})


# ---------------------------------------------------------------- 2026-12-01: Fit/Gaps from the posting, no repeats
import fit_reasons  # noqa: E402

JD_FASTAPI = ("We are hiring a Backend Engineer. Requirements: 3+ years of professional experience building APIs. "
              "Strong Python and FastAPI. PostgreSQL in production. Experience with Kubernetes and AWS. "
              "Bachelor's degree in Computer Science or a related field. Nice to have: Terraform. " * 2)


class FitReasonsTest(unittest.TestCase):
    def test_reasons_cite_the_postings_requirements_and_the_cv(self):
        fit, gaps = fit_reasons.reasons('Backend Engineer', JD_FASTAPI)
        self.assertIn('FastAPI', fit)
        self.assertIn('PostgreSQL', fit)
        self.assertRegex(fit, r'wallet|Kwara')
        self.assertIn('3+ years', gaps)
        self.assertIn('about 1 year', gaps)
        self.assertIn('Kubernetes', gaps)
        self.assertIn('AWS', gaps)
        self.assertFalse(fit_reasons.is_generic(fit) or fit_reasons.is_generic(gaps))

    def test_short_or_missing_description_is_not_assessed(self):
        fit, gaps = fit_reasons.reasons('Engineer', 'Apply now.')
        self.assertTrue(fit.startswith('Not assessed'))
        fit, gaps = fit_reasons.not_assessed('HTTP Error 403: Forbidden')
        self.assertIn('HTTP Error 403', fit)
        self.assertIn('HTTP Error 403', gaps)

    def test_generic_filter_text_is_detected(self):
        for t in ('Passed the Kenya board filters (target-role title, Kenya location). Not opened on the employer page.',
                  'Seniority and duties not summarised automatically; read the posting before applying.',
                  'Passed automated filters (posted in the last 7 days, target-role title).', '', None, 'Gaps'):
            self.assertTrue(fit_reasons.is_generic(t), t)
        self.assertFalse(fit_reasons.is_generic('Wants FastAPI + PostgreSQL: matches the wallet ledger.'))

    def test_explain_fit_replaces_boilerplate_keeps_hand_written_and_posting_notes(self):
        gen = job('Backend Engineer', 'Acme', 'https://e.com/a', fit='Passed the Kenya board filters (target-role title).',
                  gaps='The posting places this role in Kampala, Uganda, not Kenya; check before applying. '
                       'Experience asked not read automatically; read the posting before applying.')
        hand = job('AI Orchestrator', 'Circus', 'https://e.com/h', fit='Agent orchestration, like his workflow engine.',
                   gaps='Freelance contract.')
        dead = job('Data Analyst', 'Gone', 'https://e.com/d', fit='Passed the Kenya board filters.', gaps='')
        row = dict(title='Backend Engineer', company='Beta', url='https://e.com/l', fit_note='matches his n8n pipelines')
        run = base_run(run_date='2026-12-01', jobs=[gen, hand, dead],
                       local_jobs={'status': 'ok', 'date': '2026-12-01', 'jobs': [row]}, feed_jobs=[])
        fetch = _fake_fetch({'https://e.com/a': {'status': 'ok', 'jd': JD_FASTAPI},
                             'https://e.com/l': {'status': 'ok', 'jd': JD_FASTAPI}})
        bl.explain_fit(run, fetch=fetch, today='2026-12-01')
        self.assertIn('FastAPI', gen['fit'])
        self.assertIn('Kampala, Uganda', gen['gaps'])
        self.assertNotIn('read the posting', gen['gaps'])
        self.assertEqual((hand['fit'], hand['gaps']), ('Agent orchestration, like his workflow engine.', 'Freelance contract.'))
        self.assertIn('HTTP 503 after retries', dead['fit'])
        self.assertIn('FastAPI', row['fit_note'])
        self.assertIn('Kubernetes', row['gap_note'])
        self.assertEqual(row['source_fit_note'], 'matches his n8n pipelines')
        self.assertEqual(bl.validate_fit_reasons(run), [])
        # a rebuild regenerates the generated lines and does not duplicate the posting notes
        bl.explain_fit(run, fetch=fetch, today='2026-12-01')
        self.assertEqual(gen['gaps'].count('Kampala'), 1)

    def test_validate_blocks_generic_reasons_from_1_dec(self):
        bad = job('X', 'Y', 'https://e.com/x', fit='Passed the Kenya board filters.', gaps='')
        self.assertTrue(bl.validate_fit_reasons(base_run(run_date='2026-12-01', jobs=[bad])))
        self.assertEqual(bl.validate_fit_reasons(base_run(run_date='2026-11-30', jobs=[bad])), [])
        row = dict(title='T', company='C', url='https://e.com/r', fit_note='Wants Python: matches Kwara.')
        errs = bl.validate_fit_reasons(base_run(run_date='2026-12-01', local_jobs={'status': 'ok', 'jobs': [row]}))
        self.assertTrue(any('gap_note' in e for e in errs))

    def test_rendered_entries_show_fit_and_gaps(self):
        card = job('Backend Engineer', 'Acme', 'https://e.com/k', local=True, fit='Wants Python: matches Kwara.',
                   gaps='Asks 3+ years of experience: you have about 1 year.', reposted='Reposted 1 December (last shown 9 October)')
        row = dict(title='QA Engineer', company='Beta', url='https://e.com/q', fit_note='Wants testing: matches the UAT loan simulator.',
                   gap_note='Wants Java (not on your CV).')
        run = bl.normalise_run(base_run(run_date='2026-12-01', jobs=[card], local_jobs={'status': 'ok', 'date': '2026-12-01', 'sources_checked': ['BrighterMonday'], 'jobs': [row]}))
        page = bl.render_run_page(run, None, '', archived=False)
        self.assertIn('Asks 3+ years of experience', page)
        self.assertIn('Wants Java (not on your CV).', page)
        self.assertIn('Reposted 1 December (last shown 9 October)', page)


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = d = self.tmp.name
        os.makedirs(os.path.join(d, 'data', 'runs'))
        os.makedirs(os.path.join(d, 'archive', '2026-10-09'))
        old = bl.normalise_run(base_run(run_date='2026-10-09', jobs=[
            job('Python Software Engineer - Ubuntu Hardware Certification Team', 'Canonical', 'https://job-boards.greenhouse.io/canonical/jobs/3658005')]))
        # an archive page with no run JSON: the ledger reads the published HTML too
        with open(os.path.join(d, 'archive', '2026-10-09', 'index.html'), 'w') as f:
            f.write(bl.render_run_page(old, None, '../../', archived=True))
        self.log = os.path.join(d, 'applied.csv')
        with open(self.log, 'w') as f:
            f.write('date,title,company,url,status\n2026-11-03,Software QA Intern,BURN,https://e.com/burn-qa,submitted\n')
        with open(os.path.join(d, 'reviewed.txt'), 'w') as f:
            f.write('# surfaced in briefing 2026-11-20\nhttps://e.com/seen-20\n')
        self.old = bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH
        bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = self.log, os.path.join(d, 'reviewed.txt')

    def tearDown(self):
        bl.APPLIED_LOG_PATH, bl.REVIEWED_PATH = self.old
        self.tmp.cleanup()

    def test_archive_page_backfills_the_ledger(self):
        roles = bl.build_ledger(self.repo)
        self.assertTrue(any(r['company'] == 'Canonical' and r['dates'] == ['2026-10-09'] for r in roles.values()))
        self.assertEqual(bl.write_ledger(self.repo, '2026-12-01'), len(roles))
        self.assertTrue(os.path.exists(os.path.join(self.repo, bl.LEDGER_REL)))
        self.assertEqual(len(bl.build_ledger(self.repo)), len(roles))     # idempotent merge

    def test_shown_role_is_blocked_unless_reposted_after_the_last_showing(self):
        seen = bl.already_surfaced(self.repo, '2026-12-01')
        t = 'Python Software Engineer - Ubuntu Hardware Certification Team'
        # same company + title, different board URL, posting dated before the last showing: a repeat
        self.assertEqual(bl.seen_blocks(seen, ['https://brightermonday.co.ke/x'], 'Canonical', t, '2026-10-01'), (True, None))
        self.assertEqual(bl.seen_blocks(seen, ['https://brightermonday.co.ke/x'], 'Canonical', t, ''), (True, None))
        blocked, label = bl.seen_blocks(seen, ['https://brightermonday.co.ke/x'], 'Canonical', t, '2026-12-01')
        self.assertFalse(blocked)
        self.assertEqual(label, 'Reposted 1 December (last shown 9 October)')
        self.assertTrue(bl.seen_blocks(seen, ['https://e.com/seen-20'], 'Z', 'Role', '2026-11-10')[0])
        # the same listing with a refreshed date is not a repost
        self.assertTrue(bl.seen_blocks(seen, ['https://e.com/seen-20'], 'Z', 'Role', '2026-11-30')[0])
        # a cross-post on another board a few days after the last showing is not a repost either
        self.assertTrue(bl.seen_blocks(seen, ['https://other.board/x'], 'Canonical', t, '2026-10-12')[0])
        # applied: never comes back, even with a newer posting date
        self.assertTrue(bl.seen_blocks(seen, ['https://e.com/other'], 'BURN', 'Software QA Intern', '2026-12-01')[0])
        self.assertEqual(bl.seen_blocks(seen, ['https://e.com/new'], 'New Co', 'New Role', '2026-12-01'), (False, None))

    def test_apply_ledger_covers_every_section(self):
        seen = bl.already_surfaced(self.repo, '2026-12-01')
        t = 'Python Software Engineer - Ubuntu Hardware Certification Team'
        run = base_run(run_date='2026-12-01',
                       jobs=[job(t, 'Canonical', 'https://e.com/c1', posted='2026-09-30'), job('New Role', 'New Co', 'https://e.com/n')],
                       local_jobs={'status': 'ok', 'jobs': [dict(title='Role', company='Z', url='https://e.com/seen-20', posted='2026-11-01')]},
                       feed_jobs=[dict(title=t, company='Canonical', url='https://e.com/c2', posted='2026-12-01')])
        # The feed repost is confirmed by reading its page; without this stub apply_ledger tried the real network
        # (and the real enrich cache) and the repost stayed unconfirmed, so feed_jobs came back empty.
        fetch = _fake_fetch({'https://e.com/c2': {'status': 'verified', 'ats_links': ['canonical.com/careers/9999999']}})
        note = bl.apply_ledger(run, seen, fetch=fetch)
        self.assertEqual([j['company'] for j in run['jobs']], ['New Co'])
        self.assertEqual(run['jobs'][0]['rank'], 1)
        self.assertEqual(run['local_jobs']['jobs'], [])
        self.assertEqual(run['feed_jobs'][0]['reposted'], 'Reposted 1 December (last shown 9 October)')
        self.assertEqual(len(run['repeats_removed']), 2)
        self.assertIn('removed 2 role(s)', note)

    def test_today_is_not_its_own_repeat(self):
        with open(os.path.join(self.repo, 'data', 'runs', '2026-12-01.json'), 'w') as f:
            json.dump(base_run(run_date='2026-12-01', jobs=[job('Today Role', 'T Co', 'https://e.com/today')]), f)
        bl.write_ledger(self.repo, '2026-12-01')
        seen = bl.already_surfaced(self.repo, '2026-12-01')
        self.assertFalse(bl.seen_blocks(seen, ['https://e.com/today'], 'T Co', 'Today Role', '2026-11-30')[0])
        self.assertTrue(bl.seen_blocks(bl.already_surfaced(self.repo, '2026-12-02'), ['https://e.com/today'], 'T Co', 'Today Role', '2026-11-30')[0])

    def test_aggregator_relisting_of_a_shown_job_id_is_not_a_repost(self):
        seen = bl.already_surfaced(self.repo, '2026-12-01')
        t = 'Python Software Engineer - Ubuntu Hardware Certification Team'
        same = job(t, 'Canonical', 'https://fuzu.com/jobs/a', posted='2026-11-29')
        new = job(t, 'Canonical', 'https://fuzu.com/jobs/b', posted='2026-11-29')
        run = base_run(run_date='2026-12-01', jobs=[same, new])
        fetch = _fake_fetch({'https://fuzu.com/jobs/a': {'status': 'verified', 'ats_links': ['canonical.com/careers/3658005']},
                             'https://fuzu.com/jobs/b': {'status': 'verified', 'ats_links': ['canonical.com/careers/7777777']}})
        dead = job(t, 'Canonical', 'https://himalayas.app/c', posted='2026-11-30')     # page unreadable: not confirmed
        run['jobs'].append(dead)
        bl.apply_ledger(run, seen, fetch=fetch)
        self.assertEqual([j['url'] for j in run['jobs']], ['https://fuzu.com/jobs/b'])
        self.assertEqual(len(run['repeats_removed']), 2)
        self.assertEqual(run['jobs'][0]['reposted'], 'Reposted 29 November (last shown 9 October)')
        self.assertEqual(bl.job_ids('https://job-boards.greenhouse.io/canonical/jobs/3658005'), {'gh:3658005'})

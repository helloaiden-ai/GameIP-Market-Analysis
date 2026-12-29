"""Regression and invariance checks for the archived case and proposed pilot."""
import contextlib
import csv
from datetime import timedelta
import io
import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

import numpy as np

from analysis import build, interest, market, pilot
from analysis.settings import ROOT, END, REFERENCE, START


class InterestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.days, cls.x = interest.load()
        cls.study = interest.analyze(cls.days, cls.x)

    def test_calendar_and_tie(self):
        self.assertEqual(self.x.shape, (117, 5))
        self.assertLess(END, REFERENCE)
        self.assertEqual(END - START, timedelta(days=90))
        aligned = self.study['windows']['Aligned quarter']
        self.assertEqual(aligned['13']['start'], str(START))
        self.assertEqual(aligned['13']['last'], str(END - timedelta(days=6)))
        for run in aligned.values():
            self.assertEqual({r['name'] for r in run['rows'][:2]}, {'Caleb', 'Sylus'})
        rows = aligned['13']['rows']
        self.assertEqual([r['rank'] for r in rows], [1, 1, 3, 4, 5])
        self.assertEqual([r['mean'] for r in rows[:2]], [190/13, 190/13])
        self.assertEqual([r['leave_one_out_leads'] for r in rows[:2]], [7, 7])
        self.assertEqual([r['zeros'] for r in rows[:2]], [0, 1])

    def test_overlap_and_later_update(self):
        windows = self.study['windows']
        self.assertEqual(windows['With overlap week']['13']['rows'][0]['name'], 'Sylus')
        for label in ('Later update', 'Update without last week'):
            self.assertEqual(windows[label]['13']['rows'][0]['name'], 'Caleb')

    def test_svd_units(self):
        d = self.study['diagnostic']
        self.assertAlmostEqual(sum(d['variance'][:2]), 0.73473, places=5)
        names = self.study['names']
        self.assertEqual([names[interest.order(d[k])[0]] for k in ('score', 'inverse', 'raw')],
                         ['Rafayel', 'Sylus', 'Zayne'])
        # Changing a series' scale does not alter its standardised score.
        modified = self.x.copy()
        modified[:, 0] *= 2
        alt = interest.diagnostic(modified)
        np.testing.assert_allclose(d['score'], alt['score'], atol=1e-10)
        self.assertAlmostEqual(alt['inverse'][0], d['inverse'][0] * 2)

    def test_replay_periods(self):
        summary = self.study['replay']
        self.assertEqual({v['rounds'] for v in summary.values()}, {16})
        self.assertEqual({k:v['hits'] for k,v in summary.items()}, {
            '4-week mean':15, '8-week mean':15, '13-week mean':14, '26-week mean':14,
            '52-week mean':13, 'Expanding mean':12, 'Two-component SVD':9})
        rows = [r for r in self.study['trials'] if r['rule'] == '13-week mean']
        self.assertEqual([r['outcome_start'] for r in rows], list(map(str, self.days[52:-1:4])))
        self.assertEqual(rows[-1]['outcome_last_week'], str(self.days[-2]))
        self.assertTrue(all(r['train_through'] < r['outcome_start'] for r in rows))

    def test_future_changes_cannot_affect_first_shortlist(self):
        modified = self.x.copy()
        modified[52:] = 0
        modified[52:, 2] = 100
        def picks(rows):
            return [(r['rule'], r['first'], r['second']) for r in rows
                    if r['outcome_start'] == str(self.days[52])]
        rerun = interest.replay(self.days, modified)
        self.assertNotEqual(self.study['trials'][0]['leader'], rerun[0]['leader'])
        self.assertEqual(picks(self.study['trials']), picks(rerun))

    def test_invalid_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'invalid.csv'
            lines = (ROOT / 'data/google_trends.csv').read_text(encoding='utf-8').splitlines()
            for row in [lines[1], '2023-12-24,0,0,0,101,0', '2023-12-24,0,0,0,,0']:
                file.write_text('\n'.join([*lines[:2], row]), encoding='utf-8')
                with self.assertRaises(ValueError):
                    interest.load(file)


class SupplyTests(unittest.TestCase):
    def test_search_directions(self):
        s = market.supply()
        m, p = s['merchandise'], s['puzzles']
        self.assertEqual((m['raw'], m['unique'], m['strict']['total']), (10459, 10141, 7726))
        self.assertEqual((p['raw'], p['unique'], p['tagged']['total']), (11784, 11771, 11039))
        self.assertEqual((m['puzzle_mentions_any_title'], p['game_mentions_any_title']), (0, 0))
        self.assertEqual((m['strict']['active'], p['tagged']['active']), (3772, 9348))
        formats = {r['format']:r for r in s['formats']}
        self.assertIsNone(formats['Jigsaw puzzle']['median_jpy'])
        self.assertEqual(formats['Plush']['active'] - formats['Can badge']['active'], 7)
        self.assertEqual(sum(r['active_single_tag'] for r in s['formats']), 2154)
        self.assertEqual(formats['Plush']['active_known_seller'], 748)

    def test_deny_impossible_status_and_prices(self):
        base = market.supply()['merchandise']['strict']
        for change in ({'active':0}, {'p25_jpy':9000}, {'active_known_seller':9999}):
            with self.assertRaises(ValueError):
                market.check_row({**base, **change})


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.p = market.scenarios()['inputs']

    def test_ceiling_and_minimum(self):
        self.assertEqual(market.economics(**self.p),
                         dict(contribution=510, break_even=59, gate=59, rate=.059))
        self.assertEqual(market.economics(**dict(self.p, fixed_cost_jpy=30600))['gate'], 60)
        self.assertEqual(market.economics(**dict(self.p, price_jpy=1650))['gate'], 429)
        self.assertEqual(market.economics(**dict(self.p, price_jpy=2400))['gate'], 50)

    def test_impossible_and_invalid_inputs(self):
        for price in (1250, 1100):
            result = market.economics(**dict(self.p, variable_fee_pct=0, price_jpy=price))
            self.assertIsNone(result['gate'])
        for key, value in [('visitors_per_arm', 0), ('variable_fee_pct', 101), ('minimum_units', -1)]:
            with self.assertRaises(ValueError):
                market.economics(**dict(self.p, **{key:value}))

    def test_pilot_comparison_with_synthetic_counts_only(self):
        def sample(n):
            return dict(self.p, retained_orders=n)
        self.assertTrue(pilot.compare(sample(58), sample(0))['decision'].startswith('Hold'))
        tied = pilot.compare(sample(59), sample(59))
        self.assertEqual(tied['difference'], 0)
        self.assertLess(tied['lower_bound'], 0)
        self.assertTrue(tied['decision'].startswith('Hold'))
        self.assertGreater(pilot.compare(sample(220), sample(60))['lower_bound'], 0)
        with self.assertRaises(ValueError):
            pilot.arm(**sample(1001))
        with self.assertRaises(ValueError):
            pilot.compare(sample(60), dict(sample(60), price_jpy=1500))


class DeliverableTests(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build.build(out)
            for name in ['decision', 'validation']:
                ElementTree.parse(out / f'images/{name}.svg')
            for name, count in [('interest', 100), ('replay', 112), ('pricing', 6), ('svd', 5)]:
                with (out / f'results/{name}.csv').open(encoding='utf-8', newline='') as f:
                    self.assertEqual(len(list(csv.DictReader(f))), count)
            html = (out / 'docs/index.html').read_text(encoding='utf-8')
            self.assertNotIn('{{', html)
            self.assertNotIn('<script src=', html)
            self.assertIn('7,726', html)
            self.assertNotIn('ITEM_STATUS_', html)

    def test_notebook_outputs(self):
        notebook = json.loads((ROOT / 'notebooks/merchandise_decision.ipynb').read_text(encoding='utf-8'))
        namespace = {}
        for cell in notebook['cells']:
            if cell['cell_type'] == 'code':
                with contextlib.redirect_stdout(io.StringIO()) as stream:
                    exec(compile(''.join(cell['source']), cell['id'], 'exec'), namespace)
                self.assertEqual(stream.getvalue(), ''.join(cell['outputs'][0]['text']), cell['id'])

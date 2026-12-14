"""Exercise the documented cases and the read-only CLI using the standard library."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'frontier.py'
EXAMPLE = ROOT / 'references' / 'example.jsonl'
spec = spec_from_file_location('frontier', SCRIPT)
frontier = module_from_spec(spec)
spec.loader.exec_module(frontier)


def events(text):
    return [json.loads(line) for line in text.splitlines() if line.strip()]


# Run the examples users actually copy from the guide, rather than private fixtures.
SAMPLE = events(EXAMPLE.read_text(encoding='utf-8'))
GUIDE = (ROOT / 'references' / 'ledger.md').read_text(encoding='utf-8')
FOLLOWUP, PARK = [events(block) for block in re.findall(r'```jsonl\n(.*?)```', GUIDE, re.S)]


def replay(rows, brief=False):
    return frontier.read_log(json.dumps(row) for row in rows).report(brief)


def flags(rows):
    return {flag.split(':', 1)[0] for flag in replay(rows)['flags']}


def cli(mode, path):
    return subprocess.run(
        [sys.executable, '-X', 'utf8', str(SCRIPT), mode, str(path)],
        capture_output=True, encoding='utf-8', timeout=15,
    )


class FrontierTest(unittest.TestCase):
    def test_sample_has_two_independent_warnings(self):
        self.assertEqual(flags(SAMPLE), {'B', 'C'})
        self.assertEqual(replay(SAMPLE)['reserved']['id'], 'H2')

    def test_variants_share_a_family(self):
        same = SAMPLE[:3] + [dict(SAMPLE[3], family=SAMPLE[2]['family'])]
        self.assertEqual(flags(same), {'A'})
        self.assertEqual(flags(SAMPLE[:4]), set())

    def test_one_trial_can_test_two_predictions(self):
        result = replay(SAMPLE + FOLLOWUP[:1])
        self.assertEqual(result['runs'], 3)
        self.assertIsNone(result['reserved'])
        self.assertEqual(result['flags'], [])
        effects = [r['last_probe']['effect'] for r in result['routes']]
        self.assertEqual(effects, ['against', 'support'])
        self.assertEqual(result['routes'][0]['state'], 'active')

    def test_explicit_refutation_and_reframing(self):
        result = replay(SAMPLE + FOLLOWUP)
        self.assertEqual([r['state'] for r in result['routes']], ['refuted', 'active'])
        self.assertEqual(result['proxy'], FOLLOWUP[2]['proxy'])
        self.assertEqual(result['since_review'], 0)

    def test_park_and_reopen(self):
        parked = SAMPLE + PARK
        self.assertEqual(replay(parked)['routes'][1]['state'], 'parked')
        self.assertIsNone(replay(parked)['reserved'])
        self.assertEqual(flags(parked), {'A', 'C'})
        reopen = {'op': 'reopen', 'id': 'H2', 'why': 'New paired records are available.'}
        self.assertEqual(flags(parked + [reopen, SAMPLE[-1]]), {'B', 'C'})

    def test_cannot_reuse_superseded_evidence(self):
        reopen = {'op': 'reopen', 'id': 'H1', 'why': 'The original records contained misaligned rows.'}
        with self.assertRaises(ValueError):
            replay(SAMPLE + FOLLOWUP + [reopen, FOLLOWUP[1]])

    def test_invalid_runs_and_patches_cannot_refute(self):
        for kind in ('patch', 'invalid'):
            run = dict(SAMPLE[4], kind=kind)
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                replay(SAMPLE + [run, FOLLOWUP[1]])
            with self.assertRaises(ValueError):
                replay(SAMPLE + [dict(run, effects={'H1': 'against'})])
            self.assertEqual(replay(SAMPLE + [run])['reserved']['runs_waited'], 1)
        failed = dict(SAMPLE[4], kind='invalid', id='H2')
        self.assertEqual(replay(SAMPLE + [failed])['reserved']['invalid_at'], 8)

    def test_unclear_result_fulfills_test_but_does_not_refute(self):
        probe = dict(FOLLOWUP[0], effects={'H2': 'unclear', 'H1': 'unclear'})
        self.assertIsNone(replay(SAMPLE + [probe])['reserved'])
        with self.assertRaises(ValueError):
            replay(SAMPLE + [probe, FOLLOWUP[1]])

    def test_evidence_is_route_specific(self):
        wrong_route = dict(FOLLOWUP[1], id='H2')
        with self.assertRaises(ValueError):
            replay(SAMPLE + [FOLLOWUP[0], wrong_route])

    def test_cannot_silently_displace_a_commitment(self):
        with self.assertRaises(ValueError):
            replay(SAMPLE + [dict(SAMPLE[-1], id='H1')])
        with self.assertRaises(ValueError):
            replay(SAMPLE + [SAMPLE[2]])
        other = dict(FOLLOWUP[0], id='H1', effects={'H1': 'support'})
        self.assertIn('B', flags(SAMPLE + [other]))

    def test_park_requires_reopening_condition(self):
        with self.assertRaises(ValueError):
            replay(SAMPLE + [{'op': 'park', 'id': 'H2', 'why': 'Pending'}])

    def test_review_resets_only_the_review_counter(self):
        seq = SAMPLE + [SAMPLE[4]] * 3
        self.assertEqual(flags(seq), {'B', 'C', 'D'})
        self.assertEqual(flags(seq + [FOLLOWUP[2]]), {'B', 'C'})

    def test_brief_excludes_proxy_sources_and_recommendations(self):
        self.assertEqual(replay(SAMPLE + FOLLOWUP, brief=True), {
            'goal': SAMPLE[0]['goal'], 'constraints': SAMPLE[0]['constraints'],
            'facts': [{'line': 2, 'obs': SAMPLE[1]['obs']},
                      {'line': 11, 'obs': FOLLOWUP[3]['obs']}],
        })

    def test_malformed_logs(self):
        invalid = [
            [], [SAMPLE[1]], [SAMPLE[0]] * 2, [SAMPLE[0], None],
            [dict(SAMPLE[0], extra=1)], [dict(SAMPLE[0], constraints='')],
            SAMPLE + [{'op': 'run'}], SAMPLE + PARK + [SAMPLE[-1]],
            SAMPLE + [dict(FOLLOWUP[0], effects={'H2': 'support', 'unknown': 'against'})],
        ]
        for index, rows in enumerate(invalid):
            with self.subTest(case=index), self.assertRaises(ValueError):
                replay(rows)

    def test_read_only_cli_with_spaces_unicode_and_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / 'résumé notes.jsonl'
            log.write_text(EXAMPLE.read_text(encoding='utf-8'), encoding='utf-8-sig')
            before = log.read_bytes()
            for mode in ('check', 'brief'):
                result = cli(mode, log)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), replay(SAMPLE, mode == 'brief'))
                self.assertEqual(log.read_bytes(), before)
            self.assertEqual(list(Path(tmp).iterdir()), [log])
            log.write_bytes(before + b'{"op":"fact","op":"run"}\n')
            error = cli('check', log)
            self.assertEqual(error.returncode, 2)
            self.assertIn('Line 8:', error.stderr)

    def test_readmes_link_to_each_other(self):
        for current, other in [('README.md', 'README.zh-CN.md'), ('README.zh-CN.md', 'README.md')]:
            text = (ROOT / current).read_text(encoding='utf-8')
            self.assertIn(f']({other})', text)

    def test_document_links_resolve_inside_the_package(self):
        for file in [*ROOT.glob('*.md'), *(ROOT / 'references').glob('*.md')]:
            for link in re.findall(r'\]\(([^)]+)\)', file.read_text(encoding='utf-8')):
                if '://' in link:
                    continue
                name, _, anchor = link.partition('#')
                target = (file.parent / name).resolve()
                self.assertTrue(target.is_file() and ROOT in target.parents, link)
                if anchor:
                    lines = target.read_text(encoding='utf-8').lower().splitlines()
                    self.assertIn('## ' + anchor, lines)


if __name__ == '__main__':
    unittest.main()

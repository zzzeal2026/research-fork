"""End-to-end contract tests. No agents, remote services or real research data."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'fork_flush.py'
SAMPLE = ROOT / 'references' / 'example.jsonl'
RULE = 'Count held-out problems answered correctly, without hints.'


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


class ForkFlushTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.work = self.root / 'source'
        self.work.mkdir()
        self.log = self.work / 'private.jsonl'
        rows = [json.loads(s) for s in SAMPLE.read_text(encoding='utf-8').splitlines()]
        rows.append(dict(op='fact', obs='The linear fit missed point 3.', source='private-source'))
        rows.append(dict(op='review', counterexample='private-counterexample',
                         decision='Never try the alternative', proxy='private-metric'))
        self.log.write_text(''.join(json.dumps(row) + '\n' for row in rows), encoding='utf-8')
        self.directory = self.root / 'round one'
        self.reviews = self.directory / 'reviews.json'

    def cli(self, *args, error=False):
        proc = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(SCRIPT), *map(str, args)],
                              cwd=self.root, capture_output=True, encoding='utf-8', timeout=20)
        self.assertEqual(proc.returncode, 2 if error else 0, proc.stderr)
        if error:
            self.assertNotIn('Traceback', proc.stderr)
            return proc.stderr
        return json.loads(proc.stdout)

    def prepare(self, *args, error=False, budget=5):
        return self.cli('prepare', self.log, self.directory, '--workspace', self.work,
                        '--criterion', RULE, '--budget', budget, *args, error=error)

    def compare(self, error=False):
        return self.cli('compare', self.directory, error=error)

    def review(self, branch, score=None, **updates):
        review = read(self.reviews)
        row = review['branches'][branch]
        row.update(status='verified', spent=1, score=score, fresh=True, note='Checked saved output.')
        row.update(updates)
        if row['status'] == 'verified':
            rid = read(self.directory / 'round.json')['round_id']
            report = self.directory / branch / 'RESULT.md'
            report.write_text(f'# {branch} / {rid}\nSynthetic evidence for {branch}.', encoding='utf-8')
        write(self.reviews, review)

    def test_only_neutral_data_crosses_boundary(self):
        original = self.log.read_bytes()
        output = self.prepare('--branches', '3', '--unit', 'minutes', budget=10)
        self.assertTrue(output['pending_commitment'])
        self.assertEqual(len(output['starts']), 3)
        self.assertEqual((output['cap_per_branch'], output['unallocated']), (3, 1))
        for start in map(Path, output['starts']):
            body = start.read_text(encoding='utf-8')
            self.assertIn('The linear fit missed point 3.', body)
            self.assertIn('Keep total practice time fixed.', body)
            self.assertIn(RULE, body)
            for private in ('private-source', 'private-counterexample', 'private-metric', 'H1',
                            'H2', 'Never try the alternative', 'Fictional example', 'Answer cues'):
                self.assertNotIn(private, body)
            self.assertEqual(list((start.parent / 'workspace').iterdir()), [])
        self.assertEqual(self.log.read_bytes(), original)
        self.assertEqual((self.directory / '.gitignore').read_text().strip(), '*')
        self.assertEqual(self.compare()['state'], 'pending')

    def test_copies_are_independent_and_allowlisted(self):
        src = self.work / 'data' / 'données.bin'
        src.parent.mkdir()
        src.write_bytes(b'\x00\xffabc')
        (src.parent / 'unlisted.txt').write_bytes(b'private')
        self.prepare('--include', src.relative_to(self.work))
        rel = src.relative_to(self.work)
        spec = read(self.directory / 'round.json')
        self.assertEqual(spec['files'], {rel.as_posix(): hashlib.sha256(src.read_bytes()).hexdigest()})
        left, right = [self.directory / b / 'workspace' / rel for b in ('b01', 'b02')]
        self.assertEqual(left.read_bytes(), right.read_bytes())
        self.assertFalse((right.parent / 'unlisted.txt').exists())
        left.write_bytes(b'changed')
        self.assertEqual(right.read_bytes(), src.read_bytes())
        self.assertNotEqual(left.read_bytes(), src.read_bytes())

    def test_disallows_log_parent_directories_and_hidden_inputs(self):
        (self.root / 'other').write_text('private')
        (self.work / '.private').write_text('private')
        for entry in ('private.jsonl', '../other', self.root / 'other', '.private', '.', 'missing'):
            with self.subTest(entry=entry):
                self.prepare('--include', entry, error=True)
                self.assertFalse(self.directory.exists())

    def test_link_not_followed(self):
        link = self.work / 'linked'
        try:
            link.symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest('Creating symlinks is unavailable on this host')
        self.prepare('--include', 'linked/source/private.jsonl', error=True)
        self.assertFalse(self.directory.exists())

    def test_bad_configuration_never_overwrites_a_round(self):
        for args in [('--branches', '1'), ('--branches', '6'), ('--direction', 'min'),
                     ('--baseline', '0'), ('--direction', 'max', '--baseline', 'nan')]:
            self.prepare(*args, error=True)
            self.assertFalse(self.directory.exists())
        self.prepare()
        before = self.reviews.read_bytes()
        self.prepare(error=True)
        self.assertEqual(self.reviews.read_bytes(), before)

    def test_no_early_selection_and_no_silent_promotion(self):
        self.prepare('--direction', 'max', '--baseline', '5')
        self.review('b01', 8)
        self.assertEqual(self.compare()['pending'], ['b02'])
        self.review('b02', 99, status='rejected', note='Used hints.')
        before = self.reviews.read_bytes()
        result = self.compare()
        self.assertEqual((result['state'], result['selected']), ('advance', 'b01'))
        self.assertEqual(result['reviewed_spend'], 2)
        self.assertEqual(Path(result['next_workspace']), self.directory / 'b01' / 'workspace')
        self.assertEqual(self.reviews.read_bytes(), before)
        self.assertTrue((self.directory / 'b02').exists())

    def test_minimization_and_parent_fallback(self):
        self.prepare('--direction', 'min', '--baseline', '10')
        self.review('b01', 10)
        self.review('b02', 11)
        self.assertEqual(self.compare()['state'], 'keep')
        self.review('b02', 8)
        self.assertEqual(self.compare()['selected'], 'b02')
        self.review('b01', 8)
        self.assertEqual(self.compare()['state'], 'tie')
        self.assertIsNone(self.compare()['selected'])

    def test_qualitative_round_requires_explicit_choice(self):
        self.prepare()
        self.review('b01', status='blocked', note='No paired observations.')
        self.review('b02')
        self.assertEqual(self.compare()['state'], 'review')
        forms = read(self.reviews)
        forms.update(choice='b01', reason='Unverified candidate')
        write(self.reviews, forms)
        self.compare(error=True)
        forms.update(choice='b02', reason='')
        write(self.reviews, forms)
        self.compare(error=True)
        forms.update(reason='The new construction satisfies each constraint.')
        write(self.reviews, forms)
        self.assertEqual(self.compare()['selected'], 'b02')
        forms.update(choice='keep', reason='No clear gain over parent.')
        write(self.reviews, forms)
        self.assertEqual(self.compare()['state'], 'keep')

    def test_no_valid_branch_retains_parent(self):
        self.prepare()
        self.review('b01', status='blocked', note='A record is missing.')
        self.review('b02', status='inconclusive', note='Uncertainty exceeds the bound.')
        self.assertEqual(self.compare()['state'], 'keep')

    def test_false_independence_overrun_and_bad_score(self):
        self.prepare('--direction', 'max', '--baseline', '1')
        self.review('b01', 2)
        self.review('b02', 9, fresh=False)
        self.compare(error=True)
        self.review('b02', 9, spent=3)
        result = self.compare()
        self.assertEqual((result['state'], result['selected']), ('over_budget', None))
        for score in (True, '7', None, float('nan'), float('inf')):
            self.review('b02', score)
            self.compare(error=True)

    def test_wrong_branch_report_and_changed_prompt(self):
        self.prepare()
        self.review('b01')
        self.review('b02')
        path = self.directory / 'b01' / 'RESULT.md'
        path.write_bytes((self.directory / 'b02' / 'RESULT.md').read_bytes())
        self.compare(error=True)
        self.review('b01')
        (self.directory / 'b01' / 'START.md').write_text('changed acceptance rule')
        self.compare(error=True)

    def test_stale_reviews_and_duplicate_ids(self):
        self.prepare()
        stale = self.reviews.read_bytes()
        self.directory = self.root / 'new round'
        self.reviews = self.directory / 'reviews.json'
        self.prepare()
        self.reviews.write_bytes(stale)
        self.compare(error=True)
        self.reviews.write_text('{"branches":{},"branches":{}}')
        self.compare(error=True)

    def test_frozen_criterion(self):
        self.prepare()
        path = self.directory / 'round.json'
        spec = read(path)
        spec['criterion'] = 'Only check the easy subset.'
        write(path, spec)
        self.compare(error=True)


if __name__ == '__main__':
    unittest.main()

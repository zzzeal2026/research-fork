"""Read a Research Fork JSONL log. No writes, external services or dependencies."""

import argparse
import json
import sys
from pathlib import Path


# Required text fields. Non-text and optional fields are checked separately.
FIELDS = {
    'frame': 'goal proxy',
    'fact': 'obs source',
    'route': 'id family claim probe expect against',
    'reserve': 'id cap',
    'run': 'id kind action obs source',
    'park': 'id why reopen_if',
    'refute': 'id why',
    'reopen': 'id why',
    'review': 'counterexample decision',
}
EXTRA = {'frame': {'constraints'}, 'run': {'effects'}, 'refute': {'evidence'}, 'review': {'proxy'}}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f'Duplicate field: {key}')
        obj[key] = value
    return obj


def text(value):
    return isinstance(value, str) and value.strip() != ''


def validate(row):
    require(isinstance(row, dict), 'Each line must contain a JSON object')
    op = row.get('op')
    require(text(op) and op in FIELDS, 'Missing or unknown op')
    fields = FIELDS[op].split()
    unknown = set(row) - {'op', *fields} - EXTRA.get(op, set())
    require(not unknown, f'Unknown fields: {sorted(unknown)}')
    for key in fields:
        require(text(row.get(key)), f'{op}.{key} must be a nonempty string')
    if op == 'frame':
        limits = row.get('constraints')
        require(isinstance(limits, list) and all(map(text, limits)), 'constraints must be an array of nonempty strings')
    if op == 'review' and 'proxy' in row:
        require(text(row['proxy']), 'proxy must be a nonempty string')
    return op


class Frontier:
    def __init__(self):
        self.frame = None
        self.facts = []
        self.routes = {}
        self.reserved = None
        self.runs = 0
        self.since_review = 0
        self.last_review = None
        self.counterevidence = {}

    def live(self, rid):
        require(rid in self.routes, f'Unregistered route: {rid}')
        route = self.routes[rid]
        require(route['state'] == 'active', f'Route {rid} is inactive. Use reopen first if new evidence warrants it.')
        return route

    def apply(self, n, row):
        op = validate(row)
        require((self.frame is None) == (op == 'frame'), 'The first event must be frame, and frame can appear only once')
        rid = row.get('id')
        if op == 'frame':
            self.frame = {k: row[k] for k in ('goal', 'constraints', 'proxy')}
        elif op == 'fact':
            # Deliberately exclude sources, run notes, proxy and preferred methods.
            self.facts.append({'line': n, 'obs': row['obs']})
        elif op == 'route':
            require(rid not in self.routes, f'Duplicate route: {rid}. Use a new id for a revised prediction.')
            self.routes[rid] = {**row, 'state': 'active', 'untested_changes': 0, 'opened': n}
            del self.routes[rid]['op']
        elif op == 'review':
            self.since_review = 0
            self.last_review = {'line': n, 'decision': row['decision']}
            if 'proxy' in row:
                self.frame['proxy'] = row['proxy']
        elif op == 'reopen':
            require(rid in self.routes and self.routes[rid]['state'] != 'active', 'Only parked or refuted routes can be reopened')
            route = self.routes[rid]
            route.update(state='active', opened=n, why=row['why'])
            route.pop('reopen_if', None)
            route.pop('evidence', None)
        elif op == 'reserve':
            self.live(rid)
            require(self.reserved is None, 'Resolve the outstanding commitment before reserving another test')
            self.reserved = {'id': rid, 'cap': row['cap'], 'line': n, 'runs_waited': 0}
        elif op == 'run':
            self.run(n, row)
        elif op in ('park', 'refute'):
            route = self.live(rid)
            if op == 'refute':
                basis = row.get('evidence')
                require(type(basis) is int and basis > route['opened'] and
                        rid in self.counterevidence.get(basis, ()),
                        'evidence must cite the line of a probe marked against this route since its latest activation')
                route.update(state='refuted', evidence=basis)
            else:
                route.update(state='parked', reopen_if=row['reopen_if'])
            route['why'] = row['why']
            if self.reserved and self.reserved['id'] == rid:
                self.reserved = None

    def run(self, n, row):
        rid, kind = row['id'], row['kind']
        route = self.live(rid)
        require(kind in ('patch', 'invalid', 'probe'), 'kind must be patch, invalid, or probe')
        effects = row.get('effects', {})
        if kind == 'probe':
            require(isinstance(effects, dict) and rid in effects, 'A probe must include the target route in effects')
            for key, effect in effects.items():
                self.live(key)
                require(effect in ('support', 'against', 'unclear'), f'Invalid effect for route: {key}')
            self.counterevidence[n] = {k for k, v in effects.items() if v == 'against'}
        else:
            require('effects' not in row, 'Only a probe can specify effects')
        self.runs += 1
        self.since_review += 1
        route['last_run'] = {'line': n, 'kind': kind}
        if kind == 'patch':
            route['untested_changes'] += 1
        for key, effect in effects.items():
            self.routes[key].update(untested_changes=0, last_probe={'line': n, 'effect': effect})
        if self.reserved:
            if self.reserved['id'] in effects:
                self.reserved = None
            else:
                self.reserved['runs_waited'] += 1
                if self.reserved['id'] == rid and kind == 'invalid':
                    self.reserved['invalid_at'] = n

    def report(self, brief=False):
        require(self.frame is not None, 'The research log is empty')
        if brief:
            return {'goal': self.frame['goal'], 'constraints': self.frame['constraints'], 'facts': self.facts}
        active = [r for r in self.routes.values() if r['state'] == 'active']
        flags = []
        if len({r['family'].strip().casefold() for r in active}) < 2:
            flags.append('A: Fewer than two mechanism families are active. Look for a competing explanation or justify convergence.')
        if self.reserved:
            rid = self.reserved['id']
            if 'invalid_at' in self.reserved:
                flags.append(f'B: The test of {rid} did not run successfully. Check the remaining budget. A failed run does not refute the claim.')
            else:
                flags.append(f'B: The promised test of {rid} is pending. Run it or record why it must wait.')
        for r in active:
            if r['untested_changes'] >= 2:
                flags.append(f"C: {r['id']} has had {r['untested_changes']} changes without a test of its central claim. Check what caused the gains.")
        if self.since_review >= 5:
            flags.append('D: Check whether the proxy and the actual goal could rank two options in opposite orders.')
        return {**self.frame, 'flags': flags, 'reserved': self.reserved, 'runs': self.runs,
                'since_review': self.since_review, 'last_review': self.last_review,
                'routes': list(self.routes.values())}


def read_log(lines):
    board = Frontier()
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            board.apply(n, json.loads(line, object_pairs_hook=unique))
        except ValueError as exc:
            raise ValueError(f'Line {n}: {exc}') from exc
    return board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['check', 'brief'],
                        help='check: replay decisions and flag risks; brief: show the goal, constraints and recorded facts')
    parser.add_argument('log', type=Path, help='Path to a UTF-8 JSONL research log')
    args = parser.parse_args()
    try:
        with args.log.open(encoding='utf-8-sig') as lines:
            result = read_log(lines).report(brief=args.mode == 'brief')
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()

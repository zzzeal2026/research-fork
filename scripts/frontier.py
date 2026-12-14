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
        require(key not in obj, f'字段重复: {key}')
        obj[key] = value
    return obj


def text(value):
    return isinstance(value, str) and value.strip() != ''


def validate(row):
    require(isinstance(row, dict), '每行需要一个 JSON 对象')
    op = row.get('op')
    require(text(op) and op in FIELDS, '未知或缺少 op')
    fields = FIELDS[op].split()
    unknown = set(row) - {'op', *fields} - EXTRA.get(op, set())
    require(not unknown, f'未知字段: {sorted(unknown)}')
    for key in fields:
        require(text(row.get(key)), f'{op}.{key} 必须是非空字符串')
    if op == 'frame':
        limits = row.get('constraints')
        require(isinstance(limits, list) and all(map(text, limits)), 'constraints 应为字符串数组')
    if op == 'review' and 'proxy' in row:
        require(text(row['proxy']), 'proxy 必须是非空字符串')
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
        require(rid in self.routes, f'路线未登记: {rid}')
        route = self.routes[rid]
        require(route['state'] == 'active', f'路线未激活: {rid}；如有新依据，先 reopen')
        return route

    def apply(self, n, row):
        op = validate(row)
        require((self.frame is None) == (op == 'frame'), '首条必须是 frame，且只能声明一次')
        rid = row.get('id')
        if op == 'frame':
            self.frame = {k: row[k] for k in ('goal', 'constraints', 'proxy')}
        elif op == 'fact':
            # Deliberately exclude sources, run notes, proxy and preferred methods.
            self.facts.append({'line': n, 'obs': row['obs']})
        elif op == 'route':
            require(rid not in self.routes, f'重复路线: {rid}；改写预测请另建 id')
            self.routes[rid] = {**row, 'state': 'active', 'untested_changes': 0, 'opened': n}
            del self.routes[rid]['op']
        elif op == 'review':
            self.since_review = 0
            self.last_review = {'line': n, 'decision': row['decision']}
            if 'proxy' in row:
                self.frame['proxy'] = row['proxy']
        elif op == 'reopen':
            require(rid in self.routes and self.routes[rid]['state'] != 'active', '只能重启已搁置或已反驳的路线')
            route = self.routes[rid]
            route.update(state='active', opened=n, why=row['why'])
            route.pop('reopen_if', None)
            route.pop('evidence', None)
        elif op == 'reserve':
            self.live(rid)
            require(self.reserved is None, '上一项承诺尚未处理，不能覆盖')
            self.reserved = {'id': rid, 'cap': row['cap'], 'line': n, 'runs_waited': 0}
        elif op == 'run':
            self.run(n, row)
        elif op in ('park', 'refute'):
            route = self.live(rid)
            if op == 'refute':
                basis = row.get('evidence')
                require(type(basis) is int and basis > route['opened'] and
                        rid in self.counterevidence.get(basis, ()),
                        'evidence 必须指向本次激活后明确削弱该路线的 probe 行号')
                route.update(state='refuted', evidence=basis)
            else:
                route.update(state='parked', reopen_if=row['reopen_if'])
            route['why'] = row['why']
            if self.reserved and self.reserved['id'] == rid:
                self.reserved = None

    def run(self, n, row):
        rid, kind = row['id'], row['kind']
        route = self.live(rid)
        require(kind in ('patch', 'invalid', 'probe'), 'kind 只能是 patch、invalid 或 probe')
        effects = row.get('effects', {})
        if kind == 'probe':
            require(isinstance(effects, dict) and rid in effects, 'probe.effects 必须包含本次目标路线')
            for key, effect in effects.items():
                self.live(key)
                require(effect in ('support', 'against', 'unclear'), f'无效的判别结果: {key}')
            self.counterevidence[n] = {k for k, v in effects.items() if v == 'against'}
        else:
            require('effects' not in row, '补丁或无效运行不能用来判别主张')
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
        require(self.frame is not None, '没有研究记录')
        if brief:
            return {'goal': self.frame['goal'], 'constraints': self.frame['constraints'], 'facts': self.facts}
        active = [r for r in self.routes.values() if r['state'] == 'active']
        flags = []
        if len({r['family'].strip().casefold() for r in active}) < 2:
            flags.append('A: 活跃机制类别不足两类。检查是否有实质分歧，或说明已有收敛依据。')
        if self.reserved:
            rid = self.reserved['id']
            if 'invalid_at' in self.reserved:
                flags.append(f'B: {rid} 验证未成功执行，先核对剩余预算；不可据此否定方向。')
            else:
                flags.append(f'B: {rid} 尚未兑现验证承诺；先验证或明确搁置理由。')
        for r in active:
            if r['untested_changes'] >= 2:
                flags.append(f"C: {r['id']} 已有 {r['untested_changes']} 次改动未检验核心主张，检查归因。")
        if self.since_review >= 5:
            flags.append('D: 复查代理指标是否仍能代表真实目标，寻找排序反转案例。')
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
            raise ValueError(f'第 {n} 行: {exc}') from exc
    return board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['check', 'brief'])
    parser.add_argument('log', type=Path, help='UTF-8 JSONL 研究日志')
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

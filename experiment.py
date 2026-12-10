"""Train, select checkpoints on validation days, or evaluate saved Q-values."""
import argparse
import csv
import json
from pathlib import Path

from dispatch import WEIGHT, router, simulate_day
from incident_generator import CITY, IncidentGenerator
from learning import Policy
from road_conditions import estimate_graph
from routing import load_graph
from traffic import adjust_for_traffic

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results'


class AlwaysConserve:
    def step(self, state, reward):
        return 1

    def finish(self, reward):
        pass


def episode(route, split, day, policy=None):
    seed = 73 if split == 'evaluation' else 42
    source = IncidentGenerator(seed=seed, split=split, day=day)
    _, delays, total, served = simulate_day(CITY, source.release_until, route, policy)
    return dict(day=day, total=total, handled=len(delays), **served,
                delay_sum_s=sum(delays), weighted=sum(WEIGHT[k]*n for k, n in served.items()))


def save_rows(name, rows):
    with (RESULTS / name).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def train(route):
    policy = Policy(training=True)
    validation = []
    best = -1
    for day in range(96):
        episode(route, 'training', day, policy)
        if day + 1 in (24, 96):
            frozen = Policy(policy.table)
            rows = [episode(route, 'validation', i, frozen) for i in range(24)]
            validation.extend(dict(checkpoint=day+1, **row) for row in rows)
            score = sum(row['weighted'] for row in rows)
            if score > best:
                best = score
                (RESULTS / 'model.json').write_text(json.dumps(dict(days=day+1, table=policy.table), indent=2))
    save_rows('validation.csv', validation)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['train', 'evaluate'])
    args = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    route = router(adjust_for_traffic(CITY, estimate_graph(CITY, load_graph(CITY))))
    if args.mode == 'train':
        train(route)
    else:
        policy = Policy(json.loads((RESULTS / 'model.json').read_text())['table'])
        rows = [dict(method=label, **episode(route, 'evaluation', day, p))
                for day in range(8) for label, p in [('baseline', None), ('q_learning', policy),
                      ('always_conserve', AlwaysConserve())]]
        save_rows('evaluation.csv', rows)


if __name__ == '__main__':
    main()

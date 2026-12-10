import argparse
import csv
import json
from collections import deque

from dispatch import DAY, TICK, router, simulate_day
from learning import Policy
from pathlib import Path

from allocation import read_inputs, simulate, write_outputs
from road_conditions import estimate_graph
from traffic import adjust_for_traffic
from routing import fastest_route, load_graph


def main():
    parser = argparse.ArgumentParser(description="Inspect estimated travel times")
    parser.add_argument("scenario", type=Path)
    parser.add_argument("--route", nargs=2, metavar=("FROM", "TO"))
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    parser.add_argument("--model", type=Path, help="frozen Q-table for a scenario with shifts")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--roads-only", action="store_true", help="omit the traffic forecast")
    mode.add_argument("--baseline", action="store_true", help="assume every road is open")
    args = parser.parse_args()
    try:
        graph = load_graph(args.scenario)
        if not args.baseline:
            graph = estimate_graph(args.scenario, graph)
            if not args.roads_only:
                graph = adjust_for_traffic(args.scenario, graph)
        if args.route:
            result = fastest_route(graph, *args.route)
            if result is None:
                print("No directed route connects these nodes.")
            else:
                path, seconds = result
                print(f"{' -> '.join(path)} ({seconds:.2f} s)")
        elif (args.scenario / "shifts.csv").exists():
            with (args.scenario / "incidents.csv").open() as stream:
                rows = deque(sorted(csv.DictReader(stream), key=lambda r: float(r["timestamp"])))

            def release(now):
                while rows and float(rows[0]["timestamp"]) <= now:
                    yield rows.popleft()

            policy = Policy(json.loads(args.model.read_text())["table"]) if args.model else None
            horizon = max(DAY, int(float(rows[-1]["timestamp"]) // TICK + 1) * TICK) if rows else DAY
            plan, delays, total, _ = simulate_day(args.scenario, release, router(graph), policy, horizon)
            print(write_outputs(args.output_dir, plan, delays, total), end="")
        else:
            if args.model:
                parser.error("--model requires a scenario with shifts")
            responders, incidents = read_inputs(args.scenario)
            plan, delays = simulate(graph, responders, incidents)
            print(write_outputs(args.output_dir, plan, delays, len(incidents)), end="")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

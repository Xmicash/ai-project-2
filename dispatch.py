"""Assignment 2 online dispatch. The environment releases calls on a 60-second clock."""
import csv
from collections import defaultdict
from functools import lru_cache
from itertools import combinations

from allocation import PRIORITIES, Incident, Responder
from routing import fastest_route

TICK = 60
BLOCK = 1800
DAY = 43200
WEIGHT = dict(zip(PRIORITIES, (4, 3, 2, 1)))


def read_roster(city):
    with (city / 'responders.csv').open() as stream:
        units = [Responder(row['responder_id'], row['start_location'],
                           set(row['capabilities'].split(';')),
                           float(row['time_until_available']) if row['availability'] == 'Busy' else 0)
                 for row in csv.DictReader(stream)]
    shifts = defaultdict(list)
    with (city / 'shifts.csv').open() as stream:
        for row in csv.DictReader(stream):
            shifts[row['responder_id']].append((float(row['shift_start']), float(row['shift_end'])))
    return units, shifts


def parse_call(row):
    return Incident(row['incident_id'], row['location'], row['priority'], float(row['deadline']),
                    row['required_capability'], float(row['timestamp']), float(row['time_required']))


def router(graph):
    return lru_cache(maxsize=None)(lambda start, end: fastest_route(graph, start, end))


def on_duty(intervals, now):
    return any(start <= now < end for start, end in intervals)


def choose_team(call, free, route, now, action):
    required = set(call.skill.split(';'))
    options = []
    for unit in free:
        if unit.skills.isdisjoint(required):
            continue
        trip = route(unit.location, call.location)
        if trip and now + trip[1] <= call.deadline:
            options.append((unit, trip))
    best = None
    best_key = None
    for size in range(1, min(len(options), len(required)) + 1):
        for team in combinations(options, size):
            covered = set().union(*(unit.skills for unit, _ in team))
            if not required <= covered:
                continue
            # Every member must contribute a skill uniquely within this team.
            if size > 1 and any(required <= set().union(*(u.skills for u, _ in team if u is not unit))
                                for unit, _ in team):
                continue
            travel = max(trip[1] for _, trip in team)
            cost = sum(len(unit.skills) for unit, _ in team)
            score = travel + (60 * cost if action == 1 else 0)
            key = (score, size, travel, tuple(unit.id for unit, _ in team))
            if best_key is None or key < best_key:
                best_key, best = key, team
    return best


def simulate_day(city, release, route, policy=None, horizon=DAY):
    units, shifts = read_roster(city)
    pending, plan, delays = [], [], []
    total = reward = 0
    action = 0
    served = dict.fromkeys(PRIORITIES, 0)
    # Calls still pending at the end of the last shift cannot be newly dispatched.
    for now in range(0, horizon + 1, TICK):
        new = [parse_call(row) for row in release(now)]
        total += len(new)
        pending = [call for call in pending + new if now <= call.deadline]
        free = [u for u in units if u.ready <= now and on_duty(shifts[u.id], now)]
        if policy and now % BLOCK == 0 and now < horizon:
            state = f'{now // 10800},{int(len(pending) >= 3)},{int(len(free) >= 8)}'
            action = policy.step(state, reward)
            reward = 0
        remaining = []
        for call in sorted(pending, key=lambda i: (PRIORITIES.index(i.priority), i.deadline, i.id)):
            team = choose_team(call, free, route, now, action)
            if team is None:
                remaining.append(call)
                continue
            arrival = now + max(trip[1] for _, trip in team)
            for unit, (path, _) in team:
                plan.append(dict(responder_id=unit.id, incident_id=call.id, path=path, time=now))
                unit.location = call.location
                unit.ready = arrival + call.duration
                free.remove(unit)
            delays.append(arrival - call.release)
            served[call.priority] += 1
            reward += WEIGHT[call.priority]
        pending = remaining
    if policy:
        policy.finish(reward)
    return plan, delays, total, served

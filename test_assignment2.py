import copy
import unittest
from unittest.mock import patch

from allocation import Responder, Incident
from dispatch import choose_team, on_duty, simulate_day
from learning import Policy


def route(start, end):
    return [start, end], {'A': 10, 'B': 20, 'C': 0}[start]


class Assignment2Tests(unittest.TestCase):
    def setUp(self):
        self.units = [Responder('a', 'A', {'x'}, 0), Responder('b', 'B', {'y'}, 0)]
        self.row = dict(incident_id='i', location='C', priority='High', deadline=100,
                        required_capability='x;y', timestamp=5, time_required=10)

    def test_release_shift_wait_and_team_finish(self):
        shifts = {'a': [(0, 60), (60, 120)], 'b': [(60, 120)]}
        calls = []
        def release(t):
            calls.append(t)
            return [self.row] if t == 60 else []
        with patch('dispatch.read_roster', return_value=(self.units, shifts)):
            plan, delays, total, _ = simulate_day(None, release, route, horizon=120)
        self.assertEqual(calls, [0, 60, 120])
        self.assertEqual([p['time'] for p in plan], [60, 60])
        self.assertEqual((delays, total), ([75], 1))
        self.assertEqual([u.ready for u in self.units], [90, 90])
        self.assertFalse(on_duty([(0, 60), (120, 180)], 60))

    def test_late_last_member_and_single_multiskilled_unit(self):
        call = Incident('i', 'C', 'High', 15, 'x;y', 0, 10)
        self.assertIsNone(choose_team(call, self.units, route, 0, 0))
        self.units[0].skills.add('y')
        self.assertEqual(len(choose_team(call, self.units, route, 0, 0)), 1)

    def test_preference_changes_team_and_frozen_table_stays_fixed(self):
        self.units[0].skills.update({'y', 'z'})
        self.units[1].skills = {'x'}
        call = Incident('i', 'C', 'High', 30, 'x', 0, 5)
        table = {'s': [0, 1]}
        before = copy.deepcopy(table)
        policy = Policy(table)
        for action, expected in [(0, 'a'), (policy.step('s', 0), 'b')]:
            self.assertEqual(choose_team(call, self.units, route, 0, action)[0][0].id, expected)
        policy.step('unseen', 50)
        policy.finish(25)
        self.assertEqual(table, before)

    def test_q_update_and_terminal_reset(self):
        policy = Policy({'s': [1., 0.], 't': [2., 0.]}, training=True)
        policy.epsilon = 0
        policy.step('s', 0)
        policy.step('t', 3)
        self.assertAlmostEqual(policy.table['s'][0], 1 + .15 * (3 + .8 * 2 - 1))
        policy.finish(4)
        self.assertAlmostEqual(policy.table['t'][0], 2 + .15 * (4 - 2))
        self.assertIsNone(policy.previous)

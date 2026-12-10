"""Tabular Q-learning with epsilon-greedy training and a read-only greedy mode."""
import random


class Policy:
    def __init__(self, table=None, training=False, seed=19):
        self.table = {} if table is None else table
        self.training = training
        self.rng = random.Random(seed)
        self.previous = None
        self.alpha, self.gamma, self.epsilon = 0.15, 0.8, 0.25

    def update(self, target):
        if self.training and self.previous is not None:
            state, action = self.previous
            values = self.table[state]
            values[action] += self.alpha * (target - values[action])

    def step(self, state, reward):
        values = self.table.get(state, [0.0, 0.0])
        self.update(reward + self.gamma * max(values))
        if self.training:
            self.table.setdefault(state, values)
        action = int(values[1] > values[0])
        if self.training and self.rng.random() < self.epsilon:
            action = self.rng.randrange(2)
        self.previous = state, action
        return action

    def finish(self, reward):
        self.update(reward)
        self.previous = None

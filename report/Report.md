---
title: "Emergency response with multiple skills and shifts"
subtitle: "Artificial Intelligence Practicum · Assignment 2"
author: "Michael Zielinski"
date: "December 2026"
geometry: margin=2.3cm
fontsize: 11pt
colorlinks: true
urlcolor: blue
---

**Project repository:** <https://github.com/Xmicash/ai-project-2>  

# 1. Dispatching a team

A call requiring first aid and rescue can be served by one responder with both skills or by two responders who bring one skill each. If they arrive at 70 and 110 seconds, the call's response time is 110 seconds for a release at time zero. With a deadline of 100 seconds the team is ineligible. With a deadline of 120 seconds and 30 seconds of service, both responders become available at the incident location at time 140.

**From Project 1 to Project 2.** Bayesian road inference, the HMM traffic estimate and uniform-cost search still compute travel times on a directed graph. A route cache reuses paths within the fixed city. The change lies downstream. Project 1 searches joint assignments for simultaneously visible incidents, with one responder per call. Project 2 considers calls by descending priority, then earliest absolute deadline and incident ID. It enumerates feasible teams for each call and commits the chosen team before considering the next call. This reduces the scope of each search; a locally attractive team can leave the next call uncovered. No claim of global optimality is made.

**Eligibility.** A unit can depart only once it is free and the departure time falls inside a public shift interval $[start,end)$. A dispatched unit can finish after shift end. Units arriving early wait for the full team and remain occupied throughout service. The allocator enumerates teams up to the number of required skills and discards teams containing a redundant member. Among eligible teams, the baseline minimizes the latest member's travel time. Ties prefer smaller teams and then deterministic IDs.

**What the planner knows.** Every simulated minute the generator releases calls timestamped at or before that tick. A CSV replay uses the same visibility rule. This can delay the first decision on a call by almost a minute. Unserved calls remain pending through their deadlines. The planner sees released incidents, public shifts, current unit status and estimated travel times. The random seed and future incident records are confined to the environment.

# 2. Learning when to conserve skills

The same fastest-team decision can have different downstream consequences. Sending a broadly skilled unit saves time on the current call but may remove the only available crew for a later call. A tabular Q-policy chooses how strongly to conserve that flexibility for the next half hour.

\newpage

**State and actions.** The state combines a three-hour period (four possibilities), whether at least three calls are pending, and whether at least eight units are free and on duty. The resulting 16 states are small enough to inspect. Action 0 applies the fastest-team rule. Action 1 adds a ranking penalty of 60 seconds per capability across team members to their latest travel time. For example, an eligible three-skill responder at 120 seconds scores 300 under action 1; an eligible one-skill responder at 160 seconds scores 220 and is selected. Both actions use the physical arrival time for feasibility and performance.

**Training.** The reward for each half hour sums the priorities of newly assigned on-time incidents (critical 4, high 3, medium 2, low 1). The learning target is $r + 0.8\max_b Q(s',b)$; the update moves 15% of the distance from the old value to the target. At the end of a day the target is just $r$. Training starts from zero and chooses a uniformly random action with probability 0.25, otherwise a greedy action. Training uses 96 generated days and seed 19 for exploration. On 24 validation days the checkpoints after 24 and 96 training days scored 16,564 and 16,574 respectively. The higher score selected the 96-day table. The margins and resulting choice refer specifically to the weighted objective.

**Evaluation protocol.** Eight held-out days use generator seed 73. Both fixed policies and the learned policy receive identical workloads, clocks and rosters. Evaluation disables exploration and Q-updates. The weighted score records the training objective. The other measures show how it distributes service across priorities and how long served incidents wait. The mean pools delays over individual handled calls.

| Eight evaluation days, 3,233 calls | Fastest | Conserve | Learned |
|:-----------------------------------|--------:|---------:|--------:|
| Calls handled by deadline          | 2,403 | 2,399 | 2,415 |
| Critical / high handled            | 188 / 664 | 177 / 667 | 196 / 676 |
| Medium / low handled               | 1,072 / 479 | 1,079 / 476 | 1,068 / 475 |
| Weighted score                     | 5,367 | 5,343 | 5,423 |
| Mean response time for served calls (s) | 525.10 | 531.55 | 517.96 |

**Day-level tradeoff.** On evaluation day 1 (zero-based), I prefer the fastest-team baseline. It handled 335 of the 456 calls, six more than Q-learning. Q-learning handled one additional critical incident (26 versus 25). For this day, I give more weight to the six additional calls served. Across all eight days the learned policy handled 12 more calls, including eight more critical incidents, than the baseline.

**Limits of the comparison.** Each mean response time covers only the calls that policy served. The two policies can serve different calls, so the pooled means alone cannot establish that the same callers received faster service. Eight days from one city and one training seed also leave uncertainty about how well this result generalizes.

\newpage

**Checking shifts and team skills.** My proposed check was to verify that each dispatched responder is on duty and that the team covers the required skills. In the corresponding automated test, a call at second 5 requires skills x and y. The simulator first sees it at its next tick, second 60, when the responder with skill y also starts their shift. Both responders depart at 60. Their travel times are 10 and 20 seconds, so the full team arrives at 80, meets the deadline of 100 and records a response time of 75 seconds. Both become free at 90 after ten seconds of service. The test passed in the assistant-run suite. A separate passing test rejects a team whose last member arrives after the deadline and accepts one responder who has both skills.

# 3. Proposed improvement under a changed shift requirement

Suppose each unit must return to its own station before the end of its shift. A departure-time shift check would then admit some infeasible assignments. For example, if the team assembles at time 110, finishes service at 140, and a responder needs 30 seconds to reach its station, that responder cannot take the job on a shift ending at 160.

The roster would need a base node for each responder and an explicit rule for whether arrival exactly at shift end is allowed. The router would calculate a directed return path for each team member because the outward path can have a different cost or the return trip can be unreachable. Team selection would first find the last member's arrival, then add the shared service duration and each unit's own return time. A team remains feasible only if every unit can meet its return constraint. The simulator would track the return leg and update availability and location on reaching base. This changes future workloads and rewards; the learner would need retraining and fresh paired evaluation.

A targeted check would put one responder exactly at the return boundary, then increase return travel time by one second. A second check would give the outward route a reachable destination but remove its directed path back to base. A paired simulation could then report missed deadlines, calls served by priority and late returns under the modified rule. These are proposed extensions.

**Reproduction.** Run `python -m unittest -v`, `python experiment.py train`, then `python experiment.py evaluate` from the project directory using Python 3.10 or later. Generation is built into the experiment. Seed 42 supplies separate training and validation streams; evaluation uses seed 73. The saved Q-table is in `results/model.json`. The README gives the commands to replay a single day and export its plan.

\newpage

# LLM disclosure

ChatGPT with the GPT-6-based Codex assistant was used to interpret the brief, inspect the first project and lecture materials, design and implement the extension, write tests, run training and evaluation, aggregate outputs, and draft the English report. This includes substantive drafting and language editing. The first substantive prompt for Assignment 2 was:

> Bekijk de vereisten van Assignment 2 en analyseer hoe we ons bestaande emergency-response-systeem uit Assignment 1 kunnen uitbreiden. Welke onderdelen moeten we aanpassen voor meerdere vaardigheden en shifts, en hoe kunnen we Q-learning integreren zonder de bestaande architectuur volledig te veranderen? Stel een stapsgewijs implementatieplan voor en leg de belangrijkste ontwerpkeuzes uit

The author supplied the proposed check on shifts and skills and the interpretation of the day 1 tradeoff. The assistant translated that interpretation, ran the 16 automated tests, reproduced training and frozen evaluation, and checked the reported day 1 counts against the evaluation CSV.

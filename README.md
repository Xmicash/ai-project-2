# Emergency response · Assignment 2

Python 3.10+ and the standard library. Run these commands from this directory.

    python -m unittest -v
    python experiment.py train
    python experiment.py evaluate

Training regenerates the 96 training days and 24 validation days internally with master seed 42. Exploration uses seed 19. Evaluation loads results/model.json and regenerates eight separate evaluation days with seed 73. Both commands use the original generator, workload 1.0, and a fresh roster for every run. Results contain one row per day and policy or validation checkpoint. Running the commands replaces the corresponding outputs. Evaluation alone uses the supplied model.

To inspect one day's assignments and statistics:

    python incident_generator.py --seed 73 --split evaluation --day 0 --output Demo
    python run.py Demo --output-dir output/baseline
    python run.py Demo --model results/model.json --output-dir output/learned

For a team, plan.json contains one row per member. statistics.txt counts a team incident once. The historical --baseline CLI switch from Assignment 1 changes the road assumptions; omit that switch for the Assignment 2 baseline. Legacy scenarios without shifts still run through the original allocator.

## Model changes

The original Bayes road estimator, HMM traffic estimator and UCS router supply an identical directed travel graph to all policies. Paths are cached per graph. The generator is isolated from decision code by its release_until callback. CSV replay exposes rows by timestamp under the same clock. Dispatch checks every 60 s, so a call or newly free unit can wait up to one tick before consideration. The generator clock spans 12 hours.

dispatch.py builds feasible teams of free, on-duty units. All required skills must be represented by the last team arrival, which must be on or before the deadline. Early team members stay and work until the last member's arrival plus the service duration. Shifts are half-open intervals. Eligibility is checked at departure. A crew may finish work after shift end and can be dispatched again only when free and on duty. Responders remain at the incident location after service.

Compared with the original joint batch backtracking, the new allocator greedily processes released incidents by priority, then absolute deadline and ID. This is a scalability choice. It can miss combinations that a joint batch search would find. For each call it enumerates teams up to the number of required skills and excludes redundant members. Baseline chooses the fastest last arrival with deterministic ties (fewer units, shorter travel, IDs). All compared policies use exactly the same allocator, clock and physical constraints.

## Learning

Every 30 simulated minutes a tabular Q-policy chooses how feasible teams will be ranked until the next decision. State is (three-hour time block, at least three pending calls, at least eight free on-duty units). These 16 states omit positions, specific capabilities, and detailed demand. Action 0 minimizes last-member travel time. Action 1 adds a fixed ranking penalty of 60 seconds per capability across selected members, to conserve broadly skilled crews. This penalty only changes team choice; actual travel and deadline checks always use unpenalized times.

Reward for a block is the sum of priority weights for calls dispatched within their arrival deadline (Critical 4, High 3, Medium 2, Low 1). A day's final transition has no bootstrap term. learning.py implements the lecture's update Q(s,a) += alpha * (reward + gamma * max Q(next,.) - Q(s,a)). Alpha is 0.15, gamma 0.8 per half-hour, epsilon 0.25 during training. Q-values start at zero. Frozen evaluation chooses the largest value without updating or exploring; ties and unseen states use action 0. No scaling or fitted preprocessing. This aggregation is only an approximation to a Markov state.

The 24- and 96-day checkpoints compete on total validation reward (earliest wins a tie). The selected table is saved in results/model.json. Evaluation also includes an always-action-1 control to compare learning with each fixed rule.

## Reading the results

results/evaluation.csv records total calls, handled calls, handled counts per priority, summed release-to-last-arrival delay (seconds) and weighted reward. Sum the delay column and divide by the total handled count to get the pooled mean. Day indices start at zero. Eight evaluation days and a single training run limit generalization. See VERSLAG.md for the report outline and checks to perform yourselves.

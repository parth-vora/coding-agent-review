# Does making a coding agent check its own work pay off?

**Results page: https://coding-agent-review.vercel.app**

I planted 17 bugs in [humanize](https://github.com/python-humanize/humanize) and had Claude Haiku 4.5 fix each one
from a user-style bug report, three ways:

- **A, bare:** fix the bug and stop
- **B, test loop:** a Stop hook runs lint and the visible tests when the agent tries to finish and sends failures back
- **C, reviewer:** a second Claude with fresh context reviews the diff against the bug report before the agent can finish

17 bugs × 3 variants × 3 trials = 153 attempts. A hidden test the agent never sees decides each one.

## What I found

| variant | fixed | all 3 trials | wrong "done" | $/fix |
|---|---|---|---|---|
| A bare | 84% | 71% | 14% | $0.15 |
| B test loop | 90% | 82% | 7% | $0.15 |
| C reviewer | 88% | 88% | 7% | $0.22 |

The table looks like self-checking helps. The transcripts say otherwise:

- The bare agent already ran the tests on its own in 50 of 51 attempts. B's hook never caught a wrong fix. All 4 of its blocks were for line length.
- C's reviewer approved all 3 wrong fixes it saw, rejected 1 correct one, and crashed 3 times. It was 35% of C's cost.
- So the gaps above are a few lucky or unlucky attempts, not the checks working.

The most common failure (9 of 19) was fixing the exact example in the report while the same mistake sat a few lines away.
One sentence added to B's prompt ("check whether the same mistake affects other inputs or other places") took that bug
from 1/3 to 3/3, and the transcripts show the agent finding the second case on purpose. It costs more per fix
($0.13 → $0.17) because the agent spends turns looking.

Limits: one model, one small library, bugs I planted. 51 attempts per variant is enough to see the mechanism, not to
pin down rates.

## How it works

```
tasks/
  base-repo/            humanize 4.17.0, commit a95004512dde4e8f0269946bb4af754382347441
  <bug-id>/             bug.patch, task.json (report + difficulty), test_hidden.py
agent/
  run.py                one attempt, runs inside Docker
  variants.py           A/B/C: Stop hooks for the test loop and the reviewer
  test_loop.py          what B checks before letting the agent stop
evals/
  run.py                fresh workspace per attempt -> agent in a container -> grade -> one JSON line
  grade.py              copies the hidden test in after the agent stops and runs it
  check_tasks.py        every hidden test must pass on clean code and fail with the bug
  summarize.py          fix rate, pass^k, false "done" rate, cost per fix
  show.py               readable transcripts
results/                raw JSONL for every attempt, pilots, hill-climb, failure tags
web/                    the results page
```

Some details that mattered:

- The workspace gets fresh git history after the bug is applied, so the agent can't `git diff` to the answer.
- For 8 of the 17 bugs the patch also deletes the visible tests that would catch it.
- My first set of bugs was too easy (every variant 94%), so I rebuilt it around bugs where the obvious fix is incomplete.
  That run is in `results/pilot/`.
- The agent sometimes commits its own fix, so the reviewer diffs against a tagged starting commit.

## Run it

Needs Docker and [uv](https://docs.astral.sh/uv/).

```
cp .env.example .env        # add your Anthropic API key
make image                  # build the agent container
make check-tasks            # free: validate every task both ways
make eval QUICK=1           # 5 tasks x 3 variants x 1 trial, about $1
make eval                   # everything, about $25
make summary                # the table above
make failures               # read failed transcripts
make serve                  # results page on localhost:8000
```

Total API spend for everything here, pilots included: about $33.

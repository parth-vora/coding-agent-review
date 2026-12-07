# coding-agent-review

I wanted to know if a coding agent does better when you make it double-check its work.

So I broke 17 things in [humanize](https://github.com/python-humanize/humanize), wrote a bug report for each like a
user would, and had Claude Haiku 4.5 fix them. Each bug got 3 tries with no check, 3 where the tests had to pass
before it could finish, and 3 where a second Claude reviewed the fix first. A test the agent never sees decides if
the fix worked.

Results page: https://coding-agent-review.vercel.app

| | fixed | said done but wasn't | cost per fix |
|---|---|---|---|
| no check | 84% | 14% | $0.15 |
| tests first | 90% | 7% | $0.15 |
| AI reviewer | 88% | 7% | $0.22 |

Looks like the checks help, but reading the transcripts they mostly didn't. The agent was already running the tests
itself in 50 of 51 runs, and the reviewer let every wrong fix through.

The most common failure was fixing the exact example from the bug report and missing the same bug a few lines down.
I added one sentence to the prompt telling it to look for that, and the worst bug went from 1/3 to 3/3.

It's a small study (one model, one library) and cost about $33 to run.

To run it you need Docker, uv and an Anthropic API key:

```
cp .env.example .env
make image
make eval QUICK=1   # about $1
make summary
```

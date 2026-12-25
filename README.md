# Exact Set Cover Benchmark (Python)

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/cholick0/exact-set-cover-sage64/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/cholick0/exact-set-cover-sage64/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Entry for the make.fun bounty above: exact minimum set cover for a batch
of instances (universe up to 40 elements, up to 64 subsets, up to 64
instances), least CPU time wins.

## Method

`main.py` (Python standard library only) reduces each family by dropping
empty, duplicate and dominated subsets, takes a greedy cover as an upper
bound and a packing bound (elements no two of which share a subset) as a
lower bound, then runs iterative-deepening decision searches from the
lower bound upward. Each search branches on the uncovered element
contained in the fewest subsets, tries its subsets from largest gain
down, and skips candidates whose newly covered elements an earlier
candidate already covers.

Pruning uses the sum of the largest gains over all subsets: if the best
`budget` gains cannot reach the uncovered count, that budget cannot
suffice. Gains for every subset are maintained packed one byte per
subset in a single integer (SWAR), so the bound costs a few big-integer
operations per node instead of a scan over all subsets, and failed
uncovered masks are memoised across budgets.

The program reads the grader's `/input/<id>.in` file and writes
`/output/<id>.out`; with no such file it uses standard input/output, so
the brief's sample can be checked locally:

```bash
python3 main.py < sample_in.txt
```

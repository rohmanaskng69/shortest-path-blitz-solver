# shortest-path-blitz-solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rohmanaskng69/shortest-path-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rohmanaskng69/shortest-path-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast exact single-source shortest-path solver in Python 3.13, standard library only, for the make.fun "Shortest Path Blitz: Fastest Solver Wins" bounty. It answers up to 50,000 queries on a directed graph with non-negative integer weights (0 to 10^12), writing the exact minimum total weight per query, or -1 when unreachable.

> Grading reads and writes files only — stdin is closed and stdout is not read there. This program reads the single case from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes answers to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`). With no `/input` directory it reads stdin and writes stdout instead, so local checks work unchanged.

## How it wins on speed

- **Group queries by source.** One Dijkstra run per distinct source answers all of its queries, with early stop the moment every target of that source is settled. The hidden tests have as few as 2-3 distinct sources for 10,000-50,000 queries, so grouping alone is worth 4-20x over one run per query; duplicate (s, t) pairs are answered from the same run.
- **Dial bucket Dijkstra for small weights.** When every weight is at most 64 (or a source fans out to 256+ neighbours), bucket Dijkstra beats the heap by 1.4-1.9x on the shapes that matter (weight 0/1/2 ties, wide fan-out). Otherwise a tight heapq Dijkstra with bytearray target tracking runs.
- **Fast paths.** No edges (M == 0) and sourceless sources are answered without any search; s == t is 0 with no search.
- **Exact integers, no floats.** Distances are Python ints (INF = 10^30), so answers past 2^53 stay exact — the hidden chain test has answers up to about 10^16.
- **C-level I/O.** One bytes read, one `map(int, ...)` parse, one joined write for all answers.

Benchmarks on this VM (full table in the build record): 1.21x faster than the reference grouped-heapq Dijkstra in solve time over 10 hidden-like cases (ties 1.95x, fan-out 1.44x, repeated pairs 1.25x, practice test 1.07x), and all 4 public examples byte-identical to the references.

## Run it

```sh
python3 main.py < sample.txt
```

Input format: first line `N M Q`, then `M` lines `u v w` (directed edge from `u` to `v` of weight `w`), then `Q` lines `s t` (a query). Nodes are numbered 0 to N-1. Output: one line per query in input order, the least total weight as a decimal integer, or `-1`. Exact and deterministic — two runs over the same input write byte-identical output, as the grader requires.

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>

# Shortest Path Blitz solver — muse001 entry (built 2026-12-09)
#
# Reads one case from /input/<id>.in, writes one answer per query to
# /output/<id>.out (stdin/stdout fallback only when /input is absent).
# Outside a container the grader stands in /input and /output with the
# MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR environment variables, so those
# are read first and the literal paths are the fallback.
# Nodes are 0-based, weights are exact integers 0..10^12, answer -1 when
# unreachable, 0 when s == t.
#
# Strategy (benchmarked on this VM, see BENCH.md): group queries by source
# and run Dijkstra once per distinct source, stopping as soon as every
# target of that source is settled. Per source the engine is picked from
# the input: Dial bucket Dijkstra when all weights are tiny (max <= 64)
# or the source fans out very widely (>= 256 outgoing edges) — both are
# shapes where buckets beat the heap by 1.4-1.9x — otherwise a tight
# heapq Dijkstra with bytearray target tracking. Duplicate pairs
# are answered from the same run, M == 0 and sourceless sources are
# answered without any search. No floats anywhere: distances are exact
# Python ints, so answers past 2**53 stay exact.
import sys
import os
import heapq

INF = 10 ** 30


def solve_from_ints(nums):
    n = nums[0]
    m = nums[1]
    q = nums[2]
    adj = [[] for _ in range(n)]
    maxw = 0
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))
        if w > maxw:
            maxw = w
    out = [0] * q
    if m == 0:
        for i in range(q):
            if nums[p] != nums[p + 1]:
                out[i] = -1
            p += 2
        return out
    # Group query indices by source; s == t answers stay 0.
    by_src = {}
    for i in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s != t:
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(i, t)]
            else:
                lst.append((i, t))
    heappop = heapq.heappop
    heappush = heapq.heappush
    use_dial_all = maxw <= 64
    for s, lst in by_src.items():
        src_adj = adj[s]
        if not src_adj:
            for i, _t in lst:
                out[i] = -1
            continue
        need = bytearray(n)
        rem = 0
        for _i, t in lst:
            if not need[t]:
                need[t] = 1
                rem += 1
        dist = [INF] * n
        dist[s] = 0
        if use_dial_all or len(src_adj) >= 256:
            # Dial bucket Dijkstra: buckets keyed by exact distance, a
            # heap only over non-empty bucket distances.
            bk = {0: [s]}
            active = [0]
            while active and rem:
                d = heappop(active)
                stack = bk.pop(d, None)
                if not stack:
                    continue
                while stack:
                    u = stack.pop()
                    if dist[u] != d:
                        continue
                    if need[u]:
                        rem -= 1
                        if rem == 0:
                            stack = None
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            b = bk.get(nd)
                            if b is None:
                                bk[nd] = [v]
                                heappush(active, nd)
                            else:
                                b.append(v)
        else:
            pq = [(0, s)]
            while pq:
                d, u = heappop(pq)
                if d != dist[u]:
                    continue
                if need[u]:
                    rem -= 1
                    if rem == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(pq, (nd, v))
        for i, t in lst:
            out[i] = -1 if dist[t] == INF else dist[t]
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_path = None
    out_path = None
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if names:
            case = names[0][:-3]
            in_path = os.path.join(in_dir, names[0])
            out_path = os.path.join(out_dir, case + ".out")
    if in_path is not None:
        with open(in_path, "rb") as fh:
            raw = fh.read()
        ans = solve_from_ints(list(map(int, raw.split())))
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb") as fh:
            fh.write(("\n".join(map(str, ans)) + "\n").encode())
    else:
        raw = sys.stdin.buffer.read()
        ans = solve_from_ints(list(map(int, raw.split())))
        sys.stdout.buffer.write(("\n".join(map(str, ans)) + "\n").encode())


if __name__ == "__main__":
    main()

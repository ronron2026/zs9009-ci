# -*- coding: utf-8 -*-
"""w_tri_gh.py —— 绿档合成基准：三角形计数（与本地/天池/百度同口径，只算随机图）"""
import os, sys, json, time, random, multiprocessing as mp

N = 200
P = 0.05
BATCH = 20000
shard = int(sys.argv[1]) if len(sys.argv) > 1 else 1
target = int(sys.argv[2]) if len(sys.argv) > 2 else 600
base = 5000000 + shard * 100000


def one(seed):
    r = random.Random(seed)
    adj = [0] * N
    for u in range(N):
        for v in range(u + 1, N):
            if r.random() < P:
                adj[u] |= (1 << v)
                adj[v] |= (1 << u)
    tri = 0
    for u in range(N):
        m = adj[u] & ~((1 << (u + 1)) - 1)
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            tri += bin(adj[u] & adj[v] & ~((1 << (v + 1)) - 1)).count("1")
    return tri


def main():
    base = 5000000 + shard * 100000
    t0 = time.time()
    cases = 0
    total = 0
    print("host", os.uname().nodename, "nproc", os.cpu_count(), flush=True)
    with mp.Pool(processes=2) as pool:
        while time.time() - t0 < target:
            total += sum(pool.imap(one, range(base, base + BATCH), chunksize=200))
            cases += BATCH
            base += BATCH
            print(json.dumps({"cases": cases, "tri": total,
                              "elapsed_s": round(time.time() - t0, 1)}), flush=True)
    res = {"shard": shard, "cases": cases, "tri": total,
           "elapsed_s": round(time.time() - t0, 1),
           "avg_tri_per_case": round(total / cases, 4) if cases else 0,
           "nproc": os.cpu_count()}
    print("RESULT " + json.dumps(res), flush=True)
    open("result.json", "w").write(json.dumps(res))


if __name__ == "__main__":
    main()

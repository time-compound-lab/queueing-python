"""第4章 離散事象シミュレーションを作る

実行：python3 ch04.py
"""
import heapq

plan = []
heapq.heappush(plan, (3.0, "客 1 が帰る"))
heapq.heappush(plan, (1.5, "客 2 が来る"))
heapq.heappush(plan, (4.2, "客 3 が来る"))
while plan:
    print(heapq.heappop(plan))


# qsim.py に入れる
def serve(gaps, service, c=1):
    """窓口 c 個、列は 1 本。待ち時間のリストを返す"""
    came, t = [], 0.0
    for g in gaps:
        t += g
        came.append(t)
    # 同時なら DONE が先
    DONE, COME = 0, 1
    # 予定表
    plan = [(t, COME, 0) for t in came[:1]]
    # 列と、応対中の人数
    line, busy = deque(), 0
    out = [0.0] * len(came)
    while plan:
        now, what, i = heapq.heappop(plan)
        if what == COME:
            line.append(i)
            # 次の客が来る予定
            k = i + 1
            if k < len(came):
                nxt = (came[k], COME, k)
                heapq.heappush(plan, nxt)
        else:
            busy -= 1
        # 始められるだけ始める
        while line and busy < c:
            j = line.popleft()
            busy += 1
            out[j] = now - came[j]
            end = now + service[j]
            heapq.heappush(plan, (end, DONE, j))
    return out


from qsim import serve

print(serve([0, 1, 1, 1, 6], [5, 3, 2, 1, 2], c=2))


import random

from qsim import waits


def crowd(rho, n, seed):
    """間隔と応対時間（平均 1）を、n 人ぶん作る"""
    rng = random.Random(seed)
    g = [rng.expovariate(rho) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return g, s


g, s = crowd(0.9, 100_000, 1)
a, b = waits(g, s), serve(g, s, 1)
print(f"{max(abs(x - y) for x, y in zip(a, b)):.1e}")


# qsim.py に入れる
def waits_c(gaps, service, c):
    """窓口 c 個、来た順。空く時刻だけを追う、短くて速い版"""
    free, t, out = [0.0] * c, 0.0, []
    for g, s in zip(gaps, service):
        t += g
        # いちばん早く空く窓口
        start = max(t, free[0])
        heapq.heapreplace(free, start + s)
        out.append(start - t)
    return out


from qsim import waits_c

for c in (2, 5, 20):
    g, s = crowd(0.9 * c, 100_000, c)
    a, b = serve(g, s, c), waits_c(g, s, c)
    worst = max(abs(x - y) for x, y in zip(a, b))
    print(f"{c:2} {worst:.1e}")


from statistics import fmean, stdev


def saving(seed, same):
    g, s = crowd(1.8, 20_000, seed)
    now = fmean(waits_c(g, s, 2))
    if not same:
        g, s = crowd(1.8, 20_000, seed + 1000)
    fast = fmean(waits_c(g, [x * 0.95 for x in s], 2))
    return now - fast


for same, name in ((False, "別々の客で"),
                   (True, "同じ客で")):
    d = [saving(seed, same) for seed in range(200)]
    print(f"{fmean(d):.2f} 縮む"
          f"  ぶれ {stdev(d):.2f}  {name}")

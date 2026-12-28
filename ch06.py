"""第6章 M/M/1：出入りのつり合いから、全部が出る

実行：python3 ch06.py
"""
# qsim.py に入れる
def mm1(lam, mu):
    """M/M/1 の公式。利用率、人数、滞在、待ちの平均"""
    rho = lam / mu
    if rho >= 1:
        raise ValueError("利用率が 1 以上：列が伸び続ける")
    W = 1 / (mu - lam)
    return {"rho": rho, "L": lam * W,
            "W": W, "Wq": rho * W}


import bisect
import math
import random
from statistics import fmean

from qsim import ci, mm1, waits

SKIP = 5000


def one_run(lam, mu, seed, n=200_000):
    rng = random.Random(seed)
    gaps = [rng.expovariate(lam) for _ in range(n)]
    service = [rng.expovariate(mu) for _ in range(n)]
    w = waits(gaps, service)
    came, leave, t = [], [], 0.0
    for g, x, s in zip(gaps, w, service):
        t += g
        came.append(t)
        leave.append(t + x + s)
    # 来た順に帰るので、もう帰った人の数は二分探索で分かる
    seen = [i - bisect.bisect(leave, came[i])
            for i in range(SKIP, n)]
    w, service = w[SKIP:], service[SKIP:]
    limit = math.log(100) / (mu - lam)
    return (fmean(w),
            fmean(x == 0 for x in w),
            fmean(k >= 10 for k in seen),
            fmean(x + s > limit
                  for x, s in zip(w, service)))


f = mm1(0.9, 1.0)
theory = (f["Wq"], 1 - f["rho"], f["rho"] ** 10, 0.01)
names = ("待ち時間の平均", "待たない割合",
         "10 人以上いた割合", "46.05 分を超えた割合")
seeds = range(6000, 6020)
runs = [one_run(0.9, 1.0, seed) for seed in seeds]
print("formula  simulation")
for name, t, xs in zip(names, theory, zip(*runs)):
    m, h = ci(xs)
    print(f"{t:7.4f} {m:7.4f} ± {h:.4f}  {name}")


print(" rho formula  simulation")
for rho in (0.3, 0.5, 0.7, 0.8, 0.95):
    xs = [one_run(rho, 1.0, k)[0] for k in seeds]
    m, h = ci(xs)
    print(f"{rho:4.0%} {mm1(rho, 1)['Wq']:7.3f}"
          f" {m:7.3f} ± {h:.3f}")


def two_kinds(rng):
    """9 割は短く、1 割は長い。平均は 1"""
    mean = 0.5 if rng.random() < 0.9 else 5.5
    return rng.expovariate(1 / mean)


def broken(gap, serve_time, seed, n=200_000):
    rng = random.Random(seed)
    g = [gap(rng) / 0.9 for _ in range(n)]
    s = [serve_time(rng) for _ in range(n)]
    return fmean(waits(g, s)[SKIP:])


exp = lambda rng: rng.expovariate(1.0)
one = lambda rng: 1.0
# 半々の確率で、前の客と同時に来る（平均は 1 のまま）
pair = lambda rng: (0.0 if rng.random() < 0.5
                    else rng.expovariate(0.5))
cases = ((exp, exp, "M/M/1 のとおり"),
         (one, exp, "等間隔に来る"),
         (pair, exp, "かたまって来る"),
         (exp, one, "応対がぴったり 1 分"),
         (exp, two_kinds, "1 割の客が長引く"))
print("formula 9.0")
for gap, svc, name in cases:
    xs = [broken(gap, svc, k) for k in seeds]
    m, h = ci(xs)
    print(f"{m:5.1f} ± {h:.1f}  {name}")

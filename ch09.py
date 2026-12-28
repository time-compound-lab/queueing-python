"""第9章 M/G/1：待ち時間を決めるのは、平均ではなくばらつき

実行：python3 ch09.py
"""
# qsim.py に入れる
def mg1(lam, mean, cs2):
    """M/G/1 の、待ち時間の平均"""
    rho = lam * mean
    if rho >= 1:
        raise ValueError("利用率が 1 以上：列が伸び続ける")
    return rho / (1 - rho) * (1 + cs2) / 2 * mean


import math
import random
from statistics import fmean, median

from qsim import ci, mg1, waits

SKIP = 5000
seeds = range(9000, 9020)


def two_kinds(rng):
    mean = 0.5 if rng.random() < 0.9 else 5.5
    return rng.expovariate(1 / mean)


def lognormal(rng):
    """対数正規分布。平均 1、変動係数の 2 乗は 2"""
    v = math.log(1 + 2.0)
    return rng.lognormvariate(-v / 2, math.sqrt(v))


def run(lam, svc, seed, n=200_000):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [svc(rng) for _ in range(n)]
    return fmean(waits(g, s)[SKIP:])


one = lambda rng: 1.0
flat = lambda rng: rng.uniform(0, 2)
exp1 = lambda rng: rng.expovariate(1.0)
kinds = ((one, 0, "ぴったり 1"),
         (flat, 1 / 3, "0〜2 で一様"),
         (exp1, 1, "指数分布"),
         (lognormal, 2, "対数正規分布"),
         (two_kinds, 5.5, "1 割が長引く"))
print(" calc  simulation   cs2")
for svc, cs2, name in kinds:
    m, h = ci([run(0.8, svc, k) for k in seeds])
    f = mg1(0.8, 1, cs2)
    print(f"{f:5.2f} {m:5.2f} ± {h:.2f}"
          f"  {cs2:.2f}  {name}")


def mixed(parts, lam):
    """(割合, 平均) の指数分布が混ざった応対の、待ち時間"""
    mean = sum(p * m for p, m in parts)
    square = sum(p * 2 * m * m for p, m in parts)
    return lam * square / (2 * (1 - lam * mean))


for name, parts in (
        ("いま", ((0.9, 0.5), (0.1, 5.5))),
        ("A 全員 1 割", ((0.9, 0.45), (0.1, 4.95))),
        ("B 長い客だけ", ((0.9, 0.5), (0.1, 4.5)))):
    print(f"{mixed(parts, 0.9):5.1f} 分  {name}")


def pareto(alpha):
    """平均 1 のパレート分布"""
    low = (alpha - 1) / alpha
    return lambda rng: low * rng.paretovariate(alpha)


alpha = 2.2
low = (alpha - 1) / alpha
square = low ** 2 * alpha / (alpha - 2)
f = mg1(0.8, 1, square - 1)
xs = [run(0.8, pareto(alpha), k)
      for k in range(9000, 9100)]
m, h = ci(xs)
print(f"{f:5.2f}         公式")
print(f"{m:5.2f} ± {h:.2f}  100 回の平均")
print(f"{median(xs):5.2f}         100 回の、まん中の値")
print(f"{min(xs):5.2f}         いちばん短い回")
print(f"{max(xs):5.2f}         いちばん長い回")
print(f"{sum(x < f for x in xs)} 回が、公式より短い")


# qsim.py に入れる
def kingman(rho, ca2, cs2, mean=1.0):
    """G/G/1 の、待ち時間の平均の近似"""
    if rho >= 1:
        raise ValueError("利用率が 1 以上：列が伸び続ける")
    return rho / (1 - rho) * (ca2 + cs2) / 2 * mean


from qsim import kingman

# 半々の確率で、前の客と同時に来る（変動係数の 2 乗は 3）
burst = lambda rng: (0.0 if rng.random() < 0.5
                     else rng.expovariate(0.5))


def gg1(rho, gap, svc, seed, n=200_000):
    rng = random.Random(seed)
    g = [gap(rng) / rho for _ in range(n)]
    s = [svc(rng) for _ in range(n)]
    return fmean(waits(g, s)[SKIP:])


print(" rho  approx  simulation")
for gap, ca2, svc, cs2, name in (
        (one, 0, exp1, 1, "等間隔に来る"),
        (burst, 3, exp1, 1, "かたまって来る"),
        (burst, 3, one, 0, "かたまって来て、応対は一定")):
    print(name)
    for rho in (0.5, 0.8, 0.95):
        xs = [gg1(rho, gap, svc, k) for k in seeds]
        m, h = ci(xs)
        f = kingman(rho, ca2, cs2)
        print(f"{rho:4.0%} {f:6.2f}"
              f"  {m:6.2f} ± {h:.2f}")


rng = random.Random(9000)
total = []
# 箱を 2 万個
for _ in range(20_000):
    t, work = rng.expovariate(1.0), 0.0
    # 1 箱に平均 50 人
    while t < 50:
        work += two_kinds(rng)
        t += rng.expovariate(1.0)
    total.append(work)
m = fmean(total)
v = fmean((x - m) ** 2 for x in total)
print(f"{v:.0f}  箱の中の仕事の量の分散")
print(f"{50 * 6.5:.0f}  計算（50 人 × 6.5）")

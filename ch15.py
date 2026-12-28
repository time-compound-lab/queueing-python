"""第15章 窓口の数を、2000 人の記録から決める

実行：python3 ch15.py
"""
import csv
import math
import random
from statistics import fmean, variance

from qsim import ci, mmc, waits_c

days = {}
with open("data/desk.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        row = float(r["arrive"]), float(r["service"])
        days.setdefault(int(r["day"]), []).append(row)
days = list(days.values())

service = [s for d in days for _, s in d]
n, mean = len(service), fmean(service)
cs2 = variance(service) / mean**2
lam = n / (480 * len(days))
print(f"{n} 人  1 分に {lam:.3f} 人")
print(f"応対 {mean:.2f} 分  変動係数の 2 乗 {cs2:.2f}")
print("1 日の人数", *(len(d) for d in days))


for c in (3, 4, 5, 6):
    f = mmc(lam, 1 / mean, c)
    w = f["Wq"] * (1 + cs2) / 2
    print(f"{c} {f['rho']:4.0%} {w:6.2f} 分")


def flow(gaps, service, c):
    return fmean(waits_c(gaps, service, c))


def split(day):
    came = [t for t, _ in day]
    gaps = [b - a for a, b in zip([0.0] + came, came)]
    return gaps, [s for _, s in day]


def test(some_days, c, times=400):
    """記録の値、混ぜた値の下と上の端、記録以上の割合"""
    rng = random.Random(15_000)
    pairs = [split(d) for d in some_days]
    real = fmean(flow(g, s, c) for g, s in pairs)
    mixed = []
    for _ in range(times):
        one = []
        for g, s in pairs:
            rng.shuffle(g)
            rng.shuffle(s)
            one.append(flow(g, s, c))
        mixed.append(fmean(one))
    mixed.sort()
    lo, hi = mixed[times // 40], mixed[-times // 40]
    share = fmean(x >= real for x in mixed)
    return real, lo, hi, share


print("day  real   mixed        share")
for k in range(10):
    real, lo, hi, p = test([days[k]], 4)
    print(f"{k + 1:3} {real:5.2f}"
          f"  {lo:.2f} - {hi:.2f}  {p:6.1%}")


for c in (3, 4, 5):
    real, lo, hi, p = test(days, c)
    print(f"{c} {real:5.2f}  {lo:.2f} - {hi:.2f}"
          f"  {p:6.1%}")


per_hour = [0.0] * 8
for d in days:
    for t, _ in d:
        per_hour[int(t // 60)] += 1 / len(days)
print("9 時から", *(f"{x:.0f}" for x in per_hour))
top = max(per_hour) / 60 * mean
print(f"いちばん忙しい時間の仕事 {top:.1f} アーラン")

size = [len(d) for d in days]
print(f"1 日の人数の分散 ÷ 平均"
      f" {variance(size) / fmean(size):.1f}")


for c in (3, 4, 5, 6):
    m, h = ci([flow(*split(d), c) for d in days])
    print(f"{c} {m:6.2f} ± {h:.2f}")


def learn(some_days):
    """記録から、モデルに要る 3 つのものを取り出す"""
    k = len(some_days)
    rate = [0.0] * 8
    for d in some_days:
        for t, _ in d:
            rate[int(t // 60)] += 1 / 60 / k
    size = [len(d) for d in some_days]
    m = fmean(size)
    sway = math.sqrt(max(0.0, variance(size) - m)) / m
    return rate, sway, [s for d in some_days
                        for _, s in d]


def make_day(model, rng, more=1.0):
    rate, sway, service = model
    busy = max(0.0, rng.gauss(1.0, sway)) * more
    top, t, out = max(rate) * busy, 0.0, []
    while True:
        t += rng.expovariate(top)
        if t >= 480:
            return out
        now = rate[int(t // 60)] * busy
        if rng.random() < now / top:
            out.append((t, rng.choice(service)))


def predict(model, c, seed, days=500, more=1.0):
    rng = random.Random(seed)
    made = [make_day(model, rng, more)
            for _ in range(days)]
    return ci([flow(*split(d), c) for d in made])


model = learn(days)
for c in (3, 4, 5, 6):
    m, h = predict(model, c, 15_000)
    print(f"{c} {m:6.2f} ± {h:.2f}")


def refit(c, times=200, more=1.0):
    rng = random.Random(15_001)
    out = []
    for k in range(times):
        again = [rng.choice(days) for _ in days]
        m, _ = predict(learn(again), c, k, 60, more)
        out.append(m)
    out.sort()
    return out[times // 40], out[-times // 40]


for c in (4, 5):
    lo, hi = refit(c)
    print(f"{c} {lo:5.2f} - {hi:.2f}")


import make_record

rng = random.Random(15_002)
truth = [make_record.one_day(rng)
         for _ in range(2000)]
print("c  formula record  model   truth")
for c in (3, 4, 5, 6):
    a = (mmc(lam, 1 / mean, c)["Wq"]
         * (1 + cs2) / 2)
    b, _ = ci([flow(*split(d), c) for d in days])
    m, _ = predict(model, c, 15_000)
    t, h = ci([flow(*split(d), c) for d in truth])
    print(f"{c} {a:7.2f} {b:6.2f} {m:6.2f}"
          f" {t:7.2f} ± {h:.2f}")


print("c  model     range         truth")
for c in (5, 6):
    m, _ = predict(model, c, 15_000, more=1.2)
    lo, hi = refit(c, more=1.2)
    rng = random.Random(15_003)
    future = [make_record.one_day(rng, 1.2)
              for _ in range(2000)]
    t, _ = ci([flow(*split(d), c) for d in future])
    print(f"{c} {m:6.2f}  {lo:5.2f} - {hi:5.2f}"
          f"  {t:6.2f}")

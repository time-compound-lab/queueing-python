"""第1章 余裕が1 割あるのに、9 人分待つ

実行：python3 ch01.py
"""
# qsim.py に入れる
def waits(gaps, service):
    """窓口 1 つ、来た順。一人ひとりの待ち時間のリスト"""
    w, out = 0.0, []
    for g, s in zip(gaps, service):
        # 来るまでに g だけ片づいた
        w = max(0.0, w - g)
        out.append(w)
        # 自分の分の仕事が増える
        w += s
    return out


print(waits([0, 1, 1, 1, 4], [2, 1, 2, 1, 1]))


from statistics import fmean

n = 1000
print(max(waits([60 / 54] * n, [1.0] * n)))


import random

rng = random.Random(1)
g = [rng.expovariate(0.9) for _ in range(8)]
s = [rng.expovariate(1.0) for _ in range(8)]
print("間隔", *(f"{x:.1f}" for x in g))
print("会計", *(f"{x:.1f}" for x in s))


def shop(rho, n, seed):
    """利用率 rho の店に n 人を流し、待ち時間の平均を返す"""
    rng = random.Random(seed)
    g = [rng.expovariate(rho) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return fmean(waits(g, s))


print(f"{shop(0.9, 1_000_000, 1):.2f} 分")


print(*(f"{shop(0.9, 1_000_000, k):.2f}"
        for k in range(2, 8)))


print(" rho   wait")
for rho in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
    w = shop(rho, 1_000_000, 1)
    print(f"{rho:4.0%} {w:6.2f}")

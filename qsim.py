"""待ち行列の道具箱（本の中で少しずつ作るものを、1 つにまとめたもの）

標準ライブラリだけで動きます。使い方は、それぞれの関数が出てくる章にあります。
"""
import heapq
import math
import random
from collections import deque
from statistics import NormalDist, fmean, pstdev, stdev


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


def ci(xs):
    """平均と、95% 信頼区間の片側の幅"""
    n = len(xs) - 1
    z = NormalDist().inv_cdf(0.975)
    t = z + (z**3 + z) / (4*n) \
        + (5*z**5 + 16*z**3 + 3*z) / (96*n*n)
    return fmean(xs), t * stdev(xs) / math.sqrt(n + 1)


def mm1(lam, mu):
    """M/M/1 の公式。利用率、人数、滞在、待ちの平均"""
    rho = lam / mu
    if rho >= 1:
        raise ValueError("利用率が 1 以上：列が伸び続ける")
    W = 1 / (mu - lam)
    return {"rho": rho, "L": lam * W,
            "W": W, "Wq": rho * W}


def erlang_b(c, a):
    """全部ふさがっている割合。列を作れない窓口 c 個"""
    b = 1.0
    for k in range(1, c + 1):
        b = a * b / (k + a * b)
    return b


def erlang_c(c, a):
    """待たされる確率。列が 1 本の窓口 c 個"""
    b = erlang_b(c, a)
    return b / (1 - a / c * (1 - b))


def mmc(lam, mu, c):
    """M/M/c の公式。利用率、待たされる確率、待ちの平均"""
    a = lam / mu
    if a >= c:
        raise ValueError("窓口が足りない：列が伸び続ける")
    p = erlang_c(c, a)
    return {"rho": a / c, "C": p,
            "Wq": p / (c * mu - lam)}


def arrivals(gaps):
    """間隔のリストから、来た時刻のリストを作る"""
    came, t = [], 0.0
    for g in gaps:
        t += g
        came.append(t)
    return came


def desk(gaps, service, c=1, room=math.inf,
         patience=None, order=None):
    """窓口 c 個。待ち時間と、結末のリストを返す"""
    came = arrivals(gaps)
    n = len(came)
    order = order or range(n)
    out, fate = [0.0] * n, [None] * n
    DONE, QUIT, COME = 0, 1, 2
    plan = [(t, COME, 0) for t in came[:1]]
    line, waiting, busy = [], 0, 0
    while plan:
        now, what, i = heapq.heappop(plan)
        if what == COME:
            if i + 1 < n:
                nxt = (came[i + 1], COME, i + 1)
                heapq.heappush(plan, nxt)
            if busy + waiting >= room:
                fate[i] = "full"
                continue
            heapq.heappush(line, (order[i], i))
            waiting += 1
            if patience:
                end = now + patience[i]
                heapq.heappush(plan, (end, QUIT, i))
        elif what == QUIT:
            if fate[i] is None:
                fate[i], out[i] = "left", patience[i]
                waiting -= 1
        else:
            busy -= 1
        while waiting and busy < c:
            j = heapq.heappop(line)[1]
            if fate[j]:
                continue
            fate[j], out[j] = "served", now - came[j]
            waiting, busy = waiting - 1, busy + 1
            end = now + service[j]
            heapq.heappush(plan, (end, DONE, j))
    return out, fate


def erlang_a(lam, mu, c, theta):
    """待ちきれずに帰る割合と、待たされる割合（M/M/c+M）"""
    if theta <= 0:
        raise ValueError("theta は 0 より大きく")
    p, total, late, queue, n = 1.0, 1.0, 0.0, 0.0, 0
    while n < c or p > total * 1e-12:
        n += 1
        down = min(n, c) * mu + max(0, n - c) * theta
        p *= lam / down
        total += p
        # 桁あふれを防ぐ
        if total > 1e200:
            p, total = p / 1e200, total / 1e200
            late, queue = late / 1e200, queue / 1e200
        if n >= c:
            late += p
            queue += (n - c) * p
    return {"left": theta * queue / total / lam,
            "wait": late / total,
            "Wq": queue / total / lam}


def mg1(lam, mean, cs2):
    """M/G/1 の、待ち時間の平均"""
    rho = lam * mean
    if rho >= 1:
        raise ValueError("利用率が 1 以上：列が伸び続ける")
    return rho / (1 - rho) * (1 + cs2) / 2 * mean


def kingman(rho, ca2, cs2, mean=1.0):
    """G/G/1 の、待ち時間の平均の近似"""
    if rho >= 1:
        raise ValueError("利用率が 1 以上：列が伸び続ける")
    return rho / (1 - rho) * (ca2 + cs2) / 2 * mean


def lumpiness(gaps, service, width):
    """箱の中の仕事の量のばらつきが、ポアソン到着の何倍か"""
    t, boxes = 0.0, {}
    for g, s in zip(gaps, service):
        t += g
        k = int(t / width)
        boxes[k] = boxes.get(k, 0.0) + s
    # 最後の半端な箱は捨てる
    n = int(t / width)
    work = [boxes.get(k, 0.0) for k in range(n)]
    square = sum(s * s for s in service)
    poisson = math.sqrt(square * width / t)
    return pstdev(work) / poisson


def pick(rng, row):
    """割合 row のくじで、行き先を選ぶ。外れたら None"""
    u = rng.random()
    for j, p in enumerate(row):
        if u < p:
            return j
        u -= p
    return None


def network(outside, serve_time, route, until, seed,
            servers=None, skip=0.0):
    """窓口の網。窓口ごとの人数の平均と、滞在の平均"""
    rng = random.Random(seed)
    k = len(outside)
    c = servers or [1] * k
    lines = [deque() for _ in range(k)]
    busy, area = [0] * k, [0.0] * k
    plan, last, stay = [], skip, []
    for i, g in enumerate(outside):
        if g:
            t = rng.expovariate(g)
            heapq.heappush(plan, (t, 0, i, t))
    while plan[0][0] < until:
        now, done, i, born = heapq.heappop(plan)
        if now > skip:
            for j in range(k):
                here = busy[j] + len(lines[j])
                area[j] += here * (now - last)
            last = now
        to = i
        if done:
            busy[i] -= 1
            to = pick(rng, route[i])
            if to is None and born > skip:
                stay.append(now - born)
        else:
            t = now + rng.expovariate(outside[i])
            heapq.heappush(plan, (t, 0, i, t))
        if to is not None:
            lines[to].append(born if done else now)
        for j in {i, to} - {None}:
            while lines[j] and busy[j] < c[j]:
                b = lines[j].popleft()
                busy[j] += 1
                end = now + serve_time[j](rng)
                heapq.heappush(plan, (end, 1, j, b))
    span = last - skip
    return [a / span for a in area], fmean(stay)


def mva(demand, think, users):
    """閉じた網。人数ごとの (処理量, 応答時間)"""
    q, out = [0.0] * len(demand), []
    for n in range(1, users + 1):
        r = [d * (1 + x) for d, x in zip(demand, q)]
        flow = n / (think + sum(r))
        q = [flow * x for x in r]
        out.append((flow, sum(r)))
    return out

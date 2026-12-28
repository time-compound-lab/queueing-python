"""自分の記録で、公式を使ってよいかを判定する（第15章 15.9 節）

実行：python3 mydesk.py data/desk.csv 480 2
　　　（記録の CSV、営業時間〈分〉、待ち時間の平均の目標〈分〉）

CSV の 1 行目は day,arrive,service。日の番号、営業の始まりから来るまでの分、
応対にかかった分。くわしくは付録E。
"""
import csv
import random
import sys
from statistics import fmean, variance

from qsim import ci, mmc, waits_c


def flow(gaps, service, c):
    return fmean(waits_c(gaps, service, c))


def split(day):
    came = [t for t, _ in day]
    gaps = [b - a for a, b in zip([0.0] + came, came)]
    return gaps, [s for _, s in day]


def mix(some_days, c, times=400):
    """順番を混ぜて流した値を、小さい順に"""
    rng = random.Random(15_000)
    pairs = [split(d) for d in some_days]
    mixed = []
    for _ in range(times):
        one = []
        for g, s in pairs:
            rng.shuffle(g)
            rng.shuffle(s)
            one.append(flow(g, s, c))
        mixed.append(fmean(one))
    return sorted(mixed)


def test(some_days, c):
    """記録の値、混ぜた値の下と上の端、記録以上の割合"""
    real = fmean(flow(*split(d), c)
                 for d in some_days)
    mixed = mix(some_days, c)
    cut = len(mixed) // 40
    lo, hi = mixed[cut], mixed[-cut]
    share = fmean(x >= real for x in mixed)
    return real, lo, hi, share


def judge(days, goal, open_min):
    """判定と、窓口の数（決められなければ None）"""
    service = [s for d in days for _, s in d]
    mean = fmean(service)
    fix = (1 + variance(service) / mean**2) / 2
    lam = len(service) / (open_min * len(days))

    def formula(c):
        return mmc(lam, 1 / mean, c)["Wq"] * fix

    first = c = int(lam * mean) + 1
    while formula(c) > goal:
        c += 1
    w = formula(c)
    real, lo, hi, _ = test(days, c)
    print(f"窓口 {c}  公式 {w:.2f} 分")
    print(f"記録 {real:.2f}  "
          f"混ぜて {lo:.2f} - {hi:.2f}")
    if len(days) < 5:
        return "記録が足りない", None
    if real < lo or real > hi:
        why = "順番に意味がある"
    elif w < lo or w > hi:
        why = "順番のほかに違いがある"
    elif hi > goal:
        return "記録が足りない", None
    else:
        return "違いは見つからない", c
    # 公式は使わず、記録をそのまま流して決める
    for c in range(first, len(service) + 1):
        m, h = ci([flow(*split(d), c) for d in days])
        if m + h <= goal:
            return why, c
    return why, None


def load(path, open_min):
    """CSV を読む。おかしな行があれば、行の番号を言って止まる"""
    days = {}
    # 表計算ソフトが付ける、頭の見えない印も読める読み方
    with open(path, encoding="utf-8-sig", newline="") as f:
        try:
            lines = f.read().splitlines()
        except UnicodeDecodeError:
            sys.exit("CSV の文字コードが UTF-8 ではありません。「CSV UTF-8」で保存し直してください")
        rows = csv.DictReader(lines, skipinitialspace=True)
        if rows.fieldnames:
            rows.fieldnames = [n.strip().lower() for n in rows.fieldnames]
        lack = {"day", "arrive", "service"} - set(rows.fieldnames or [])
        if lack:
            sys.exit("1 行目に、この列の名前がありません：" + "、".join(sorted(lack)))
        for r in rows:
            try:
                t, s = float(r["arrive"]), float(r["service"])
            except (TypeError, ValueError):
                sys.exit(f"{rows.line_num} 行目：数字でない所があります")
            if not 0 <= t <= open_min:
                sys.exit(f"{rows.line_num} 行目：来た時刻 {t:g} 分が、営業時間 {open_min:g} 分の外です")
            if not 0 <= s < float("inf"):
                sys.exit(f"{rows.line_num} 行目：応対の時間 {s:g} 分は使えません")
            days.setdefault(r["day"], []).append((t, s))
    # 来た順にそろえる
    return [sorted(d, key=lambda r: r[0]) for d in days.values()]


def main(args):
    if len(args) != 3:
        sys.exit(__doc__)
    try:
        open_min, goal = float(args[1]), float(args[2])
    except ValueError:
        sys.exit("営業時間と目標は、分の数字で書いてください")
    if not (0 < open_min < float("inf") and 0 < goal < float("inf")):
        sys.exit("営業時間と目標は、0 より大きい数にしてください")
    days = load(args[0], open_min)
    service = [s for d in days for _, s in d]
    if len(service) < 2 or sum(service) == 0:
        sys.exit("客が 2 人より少ないか、応対の時間が全部 0 分です")
    print(f"{len(days)} 日  {len(service)} 人")
    why, c = judge(days, goal, open_min)
    print(f"判定：{why}")
    if c:
        print(f"窓口の数：{c}")
    else:
        print("この記録では、窓口の数を決められません")


if __name__ == "__main__":
    main(sys.argv[1:])

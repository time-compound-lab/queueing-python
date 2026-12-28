"""第10章の演習の解答（付録A）

実行：python3 answers/ans10.py
第10章のコード（ch10.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch10.py").read_text(encoding="utf-8"))

def quit_line(last, seed, n=100_000):
    rng = random.Random(seed)
    g, s, p = ([rng.expovariate(x) for _ in range(n)]
               for x in (1.2, 1.0, 0.2))
    key = [-i for i in range(n)] if last else None
    w, fate = desk(g, s, 1, patience=p, order=key)
    yes = [x for x, f in zip(w, fate)
           if f == "served"]
    return 1 - len(yes) / n, fmean(yes)


for last, name in ((0, "来た順"), (1, "あとから来た順")):
    rows = zip(*(quit_line(last, k) for k in seeds))
    a, b = (fmean(x) for x in rows)
    print(f"{a:.1%}  {b:.2f}  {name}")


def gain(svc, seed, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(0.9) for _ in range(n)]
    s = [svc(rng) for _ in range(n)]
    a = fmean(desk(g, s, 1)[0][SKIP:])
    b = fmean(desk(g, s, 1, order=s)[0][SKIP:])
    return a, b


for svc, name in ((exp1, "指数分布"),
                  (two_kinds, "1 割の客が長引く")):
    rows = zip(*(gain(svc, k) for k in seeds))
    a, b = (fmean(x) for x in rows)
    print(f"{a:5.1f} {b:4.1f}  {b / a:.0%}  {name}")

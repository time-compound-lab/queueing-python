"""第12章の演習の解答（付録A）

実行：python3 answers/ans12.py
第12章のコード（ch12.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch12.py").read_text(encoding="utf-8"))

def with_break(seed, rho=0.98):
    rng = random.Random(seed)
    came, t = [], rng.expovariate(rho)
    while t < 480:
        if not 240 <= t < 270:
            came.append(t)
        t += rng.expovariate(rho)
    gaps = [b - a for a, b in zip([0.0] + came, came)]
    return waits(gaps, [rng.expovariate(1.0)
                        for _ in gaps])


a = per_customer([one_day(0.98, 8, k) for k in seeds])
b = per_customer([with_break(k) for k in seeds])
print(f"{a:.1f} 分  {b:.1f} 分")

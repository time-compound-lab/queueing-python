"""第6章の演習の解答（付録A）

実行：python3 answers/ans06.py
第6章のコード（ch06.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch06.py").read_text(encoding="utf-8"))

def over5(seed, lam=2 / 3, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return fmean(w > 5 for w in waits(g, s)[SKIP:])


m, h = ci([over5(k) for k in seeds])
print(f"{2 / 3 * math.exp(-5 / 3):.4f}")
print(f"{m:.4f} ± {h:.4f}")

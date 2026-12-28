"""第1章の演習の解答（付録A）

実行：python3 answers/ans01.py
第1章のコード（ch01.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch01.py").read_text(encoding="utf-8"))

print(waits([0, 1, 1, 1, 1], [2, 1, 2, 1, 1]))


rng = random.Random(1)
n = 1_000_000
g = [rng.expovariate(0.9) for _ in range(n)]
print(f"{fmean(waits(g, [1.0] * n)):.2f} 分")

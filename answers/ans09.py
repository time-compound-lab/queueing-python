"""第9章の演習の解答（付録A）

実行：python3 answers/ans09.py
第9章のコード（ch09.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch09.py").read_text(encoding="utf-8"))

for n in (10_000, 100_000, 1_000_000):
    xs = [run(0.5, pareto(1.5), k, n)
          for k in range(9000, 9010)]
    print(f"{n:8} {median(xs):6.1f} {max(xs):7.1f}")

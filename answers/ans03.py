"""第3章の演習の解答（付録A）

実行：python3 answers/ans03.py
第3章のコード（ch03.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch03.py").read_text(encoding="utf-8"))

print(f"{count_mean([0, 1, 2, 1], [4, 3, 7, 2]):.4f}")


half = [rng.choice((0.5, 1.72)) for _ in range(n)]
print("%.3f %.3f" % seen_and_true(half, s))

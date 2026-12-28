"""第5章の演習の解答（付録A）

実行：python3 answers/ans05.py
第5章のコード（ch05.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch05.py").read_text(encoding="utf-8"))

print(f"{hit_rate(0.1, 10_000):.0%}")
print(f"{corr(shop(0.1, 1_000_000, 1), 1):.2f}")


print(f"{rate_of_runs(0.8, 20_000, 10, 200):.0%}")

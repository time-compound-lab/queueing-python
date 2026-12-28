"""第14章の演習の解答（付録A）

実行：python3 answers/ans14.py
第14章のコード（ch14.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch14.py").read_text(encoding="utf-8"))

for repair in (1.0, 0.5):
    x, r = mva([repair], 8.0, 10)[-1]
    print(f"{x * 8:.2f} 台  直るまで {r:.2f} 時間")


for think in (5.0, 10.0):
    x, r = mva(demand, think, 100)[-1]
    print(f"{think:4} 秒  {x:5.2f} 件  {r:.2f} 秒")

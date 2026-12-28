"""第15章の記録 data/desk.csv を作るプログラム（作りものの窓口）

記録は、この中に書いた「本当の姿」から作ってある。第15章を読み終えるまで、
中を見ないほうが楽しめる。
"""
import math
import random
from pathlib import Path

# 9 時から 17 時まで、1 時間ごとの来客の平均（合計 200 人）
RATE = [14, 20, 30, 37, 36, 27, 20, 16]
MEAN, CS2 = 6.0, 0.8          # 応対の平均（分）と、変動係数の 2 乗
OPEN = 480                    # 営業時間（分）


def one_day(rng, more=1.0):
    """1 日ぶんの [(開店からの分, 応対の分), ...]"""
    busy = rng.gauss(1.0, 0.08) * more    # その日の客の多さ
    top = max(RATE) / 60 * busy
    v = math.log(1 + CS2)
    out, t = [], 0.0
    while True:
        t += rng.expovariate(top)
        if t >= OPEN:
            return out
        if rng.random() < RATE[int(t // 60)] / max(RATE):
            s = MEAN * rng.lognormvariate(-v / 2, math.sqrt(v))
            out.append((t, s))


def main():
    rng = random.Random(15_000)
    path = Path(__file__).resolve().parent / "data/desk.csv"
    with open(path, "w", encoding="utf-8") as f:
        f.write("day,arrive,service\n")
        for day in range(1, 11):
            for t, s in one_day(rng):
                f.write(f"{day},{t:.1f},{s:.1f}\n")


if __name__ == "__main__":
    main()

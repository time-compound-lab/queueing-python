# 『待ち行列理論とシミュレーション入門』のコード

M/M/1・リトルの法則から待ち行列網まで　Pythonで確かめる混雑の数理

Time & Compound Lab の本『待ち行列理論とシミュレーション入門』（ディーン・クラウストン）に載っているコードの全部です。

## 手に入れ方

- 緑の「Code」ボタン →「Download ZIP」で、まとめて手に入ります。
- git を使うなら：`git clone https://github.com/time-compound-lab/queueing-python.git`

## 動かし方

必要なもの：Python 3.12 以上（追加のライブラリは要りません）

例：

```
python3 ch01.py
python3 answers/ans01.py
```

## フォルダ

`qsim.py` は、本で作る道具をまとめたものです。`ch01.py`〜`ch15.py` は章ごとのコードで、どれも `qsim.py` と `data/` のあるフォルダで動かせば、その章だけで動きます。`mydesk.py` は、自分の記録（CSV）と営業時間と目標を渡すと、公式を疑う理由があるかを判定し、窓口の数を答えます（第15章）。`answers/` は付録A の演習の解答で、その章のコードを表示なしで動かしてから、続きとして動きます。`data/` の BC-*.txt.gz と NASA-Jul95-counts.txt.gz は The Internet Traffic Archive（https://ita.ee.lbl.gov/ ）の記録から作りました（NASA の記録は、時刻と件数だけに数え直しています）。desk.csv は `make_record.py` で作った、作りものの記録です。

## 使ってよい範囲

MIT ライセンスです。自由に写し、直し、使ってください。

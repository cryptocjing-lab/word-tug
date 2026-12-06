#!/usr/bin/env python3
"""汇总单词拔河的匿名统计日志。

用法（在自己的电脑上）：
    ssh root@服务器 cat /var/log/nginx/word-tug-events | python3 tools/stats.py

日志每行是：时间<TAB>事件参数，由 deploy/nginx.conf 里的 /t 写入。
"""
import sys
from collections import defaultdict
from urllib.parse import parse_qs

days = defaultdict(lambda: {"dev": set(), "start": 0, "end": 0, "quit": 0})
seen = defaultdict(set)          # 设备 -> 出现过的日期
modes = defaultdict(int)
banks = defaultdict(int)
feedback = []

for line in sys.stdin:
    when, _, args = line.rstrip("\n").partition("\t")
    q = {k: v[0] for k, v in parse_qs(args).items()}
    e, dev, day = q.get("e"), q.get("id", ""), when[:10]
    if not e or len(day) != 10:
        continue
    d = days[day]
    d["dev"].add(dev)
    seen[dev].add(day)
    if e in ("start", "end", "quit"):
        d[e] += 1
    if e == "start":
        modes[q.get("m", "?")] += 1
        if q.get("b"):
            banks[q["b"]] += 1
    if e == "fb":
        feedback.append((when[:16].replace("T", " "), q.get("t", "")))

if not days:
    print("日志里还没有数据。")
    sys.exit()

print("日期         设备数  开局  打完  中途退出  完成率")
for day in sorted(days):
    d = days[day]
    rate = f"{d['end'] * 100 // d['start']}%" if d["start"] else "-"
    print(f"{day}  {len(d['dev']):>6}  {d['start']:>4}  {d['end']:>4}  {d['quit']:>8}  {rate:>6}")

total = len(seen)
back = sum(1 for v in seen.values() if len(v) >= 2)
print(f"\n累计设备 {total} 台，其中 {back} 台在不同日期回来过（回访率 {back * 100 // total}%）。")
print("玩法：" + "，".join(f"{k} {v} 局" for k, v in sorted(modes.items(), key=lambda x: -x[1])))
if banks:
    print("词库：" + "，".join(f"{k} {v} 局" for k, v in sorted(banks.items(), key=lambda x: -x[1])))
print(f"\n意见反馈 {len(feedback)} 条：")
for when, text in feedback:
    print(f"  [{when}] {text}")

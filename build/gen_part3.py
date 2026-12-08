# -*- coding: utf-8 -*-
"""把 一面31题-口播稿.md 抽成前端可用的 part3.py（独立模块「面试题」）。

分成两块：真实问题 11 张（面试官实际问过的）+ 常规题若干张（含后续补充题）。
"""
import io, os, re, pprint

SRC = r"D:/下载/飞书/05.3-Folio（金融投研）/output/story-20261202/一面31题-口播稿.md"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part3.py")

t = io.open(SRC, encoding="utf-8").read()

pat = re.compile(r"\n### (Q(\d+)[^\n]*)\n")
ms = list(pat.finditer(t))
real_cards, common_cards = [], []
for i, m in enumerate(ms):
    end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
    title = m.group(1).strip()
    body = t[m.end():end].split("\n---\n")[0].strip()

    is_real = "（真实问题）" in title
    title = title.replace("（真实问题）", "").strip()
    title = re.sub(r"^Q\d+\s*", "", title)

    ask = ""
    mm = re.search(r"\*\*他在听\*\*[：:]\s*(.+)", body)
    if mm:
        ask = mm.group(1).strip()
        body = (body[:mm.start()] + body[mm.end():]).strip()

    para = [p.strip() for p in body.split("\n") if p.strip() and p.strip() != "---"]
    card = {
        "id": "Q%s" % m.group(2),
        "title": title,
        "real": is_real,
        "kind": "custom",
        "ask": ask,
        "recite": [("照着念", "\n\n".join(para))],
    }
    (real_cards if is_real else common_cards).append(card)

BLOCKS = [
    {
        "key": "0",
        "tab": "真实问题 %d" % len(real_cards),
        "title": "真实问题 · 面试官实际问过的 %d 题" % len(real_cards),
        "sub": "这 %d 题是真实面试里被问过的原话，问法别改，答案自己先顺一遍。" % len(real_cards),
        "cards": real_cards,
    },
    {
        "key": "1",
        "tab": "常规题 %d" % len(common_cards),
        "title": "常规题 · 大概率会碰到的 %d 题" % len(common_cards),
        "sub": "开场、概念、项目、协作、软性五组，按顺序背一遍。",
        "cards": common_cards,
    },
]

out = ["# -*- coding: utf-8 -*-",
       '"""独立模块「面试题」：真实问题在前，常规题与补充题在后。"""',
       "",
       "BLOCKS = " + pprint.pformat(BLOCKS, width=110, sort_dicts=False),
       "",
       "TOTAL = %d" % (len(real_cards) + len(common_cards)),
       ""]
io.open(OUT, "w", encoding="utf-8").write("\n".join(out))

print("real:", len(real_cards), " common:", len(common_cards))
for c in real_cards + common_cards:
    print("  %-5s %-3s %s" % (c["id"], "真" if c["real"] else "  ", c["title"][:34]))

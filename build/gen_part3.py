# -*- coding: utf-8 -*-
"""把 一面31题-口播稿.md 抽成前端可用的 part3.py（速查模块第 4 个板块）。"""
import io, os, re, pprint

SRC = r"D:/下载/飞书/05.3-Folio（金融投研）/output/story-20261202/一面31题-口播稿.md"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part3.py")

t = io.open(SRC, encoding="utf-8").read()

# 只取两个部分里的题目块
pat = re.compile(r"\n### (Q(\d+)[^\n]*)\n")
ms = list(pat.finditer(t))
cards = []
for i, m in enumerate(ms):
    end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
    title = m.group(1).strip()
    body = t[m.end():end].split("\n---\n")[0].strip()

    real = "（真实问题）" in title
    title = title.replace("（真实问题）", "").strip()
    # 去掉标题里的 Q 号
    title = re.sub(r"^Q\d+\s*", "", title)

    ask = ""
    mm = re.search(r"\*\*他在听\*\*[：:]\s*(.+)", body)
    if mm:
        ask = mm.group(1).strip()
        body = (body[:mm.start()] + body[mm.end():]).strip()
    # 口播正文：去掉多余的「他在听」残留与分隔
    para = [p.strip() for p in body.split("\n") if p.strip() and p.strip() != "---"]
    recite = "\n\n".join(para)

    cards.append({
        "id": "Q%s" % m.group(2),
        "title": title,
        "real": real,
        "kind": "custom",
        "ask": ask,
        "recite": [("照着念", recite)],
    })

BLOCK = {
    "key": "3",
    "title": "一面 31 题",
    "sub": "21—31 是真实面试官问过的原题（带「真实问题」标记），先背这 11 张；1—20 是常规题。每题一段能直接念的稿。",
    "cards": cards,
}

out = ["# -*- coding: utf-8 -*-",
       '"""板块 3：一面 31 题（Q21—Q31 为真实问题，排在最前）"""',
       "",
       "BLOCK = " + pprint.pformat(BLOCK, width=110, sort_dicts=False),
       ""]
io.open(OUT, "w", encoding="utf-8").write("\n".join(out))

print("cards:", len(cards), " real:", sum(1 for c in cards if c["real"]))
for c in cards:
    n = len(re.sub(r"\s", "", c["recite"][0][1]))
    print("  %-5s %-3s %-30s %d" % (c["id"], "真" if c["real"] else "  ", c["title"][:28], n))

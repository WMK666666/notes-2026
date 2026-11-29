# -*- coding: utf-8 -*-
"""从《技术点九问-主稿.md》抽出前端要的结构，生成 techq_data.py。

只做结构搬运，不改一个字：表格逐行原样搬，加粗标记保留给前端 md() 处理。
"""
import io
import os
import pprint
import re

BASE = r"D:/下载/飞书/05.3-Folio（金融投研）/output/story-20261129"
SRC = os.path.join(BASE, "技术点九问-主稿.md")
OUT = r"D:/下载/飞书/05.3-Folio（金融投研）/output/interview-web-20261126/build/techq_data.py"


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_sep(line):
    return bool(re.match(r"^\|[\s:\-\|]+\|$", line.strip()))


def parse(md):
    lines = md.split("\n")
    chapters = []          # [{"no": "0", "title": ..., "blocks": [...] }]
    cur_ch = None
    cur_sec = None
    i, n = 0, len(lines)

    def new_sec(title):
        return {"title": title, "note": "", "cols": [], "rows": [], "paras": [], "lists": []}

    while i < n:
        ln = lines[i]
        s = ln.strip()

        if s.startswith("## "):
            cur_ch = {"title": s[3:].strip(), "secs": [], "tables": [], "paras": [], "lists": []}
            chapters.append(cur_ch)
            cur_sec = None
            i += 1
            continue

        if s.startswith("### "):
            cur_sec = new_sec(s[4:].strip())
            cur_ch["secs"].append(cur_sec)
            i += 1
            continue

        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                if not is_sep(lines[i]):
                    rows.append(split_row(lines[i]))
                i += 1
            if cur_sec is not None:
                cur_sec["cols"] = rows[0] if rows else []
                cur_sec["rows"] = rows[1:] if rows else []
            elif cur_ch is not None:
                cur_ch["tables"].append(rows)
            continue

        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                t = lines[i].strip()[1:]
                buf.append(t.strip())
                i += 1
            txt = " ".join(x for x in buf if x)
            if cur_sec is not None and not cur_sec["note"]:
                cur_sec["note"] = txt
            elif cur_ch is not None:
                cur_ch["paras"].append(txt)
            continue

        m = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m:
            if cur_sec is not None:
                cur_sec["lists"].append(m.group(2))
            else:
                cur_ch["lists"].append(m.group(2))
            i += 1
            continue

        if cur_ch and s and s != "---":
            if cur_sec is not None:
                cur_sec["paras"].append(s)
            else:
                cur_ch["paras"].append(s)
        i += 1

    return chapters


def sec_no(title):
    m = re.match(r"^(\d+\.\d+)\s", title)
    return m.group(1) if m else ""


def split_tag(title):
    if "｜" in title:
        a, b = title.rsplit("｜", 1)
        a, b = a.strip(), b.strip()
    else:
        a, b = title.strip(), ""
    # 去掉标题里的 "2.1 " 序号：卡上已经有 T2.1 了，名字里不该重复
    a = re.sub(r"^\d+\.\d+\s+", "", a)
    return a, b


def main():
    md = io.open(SRC, encoding="utf-8").read()
    chapters = parse(md)

    # 建索引：2.x / 3.x 的九问节
    tq = {}
    for ch in chapters:
        for sec in ch["secs"]:
            no = sec_no(sec["title"])
            if no:
                tq[no] = sec

    blocks = []

    # ---------- 板块 0：先看这几页 ----------
    c0 = next(c for c in chapters if c["title"].startswith("第 0 章"))
    c1 = next(c for c in chapters if c["title"].startswith("第 1 章"))
    c5 = next(c for c in chapters if c["title"].startswith("第 5 章"))
    cap = next(c for c in chapters if c["title"].startswith("附录"))

    b0cards = []

    # 九问句式（第 0 章的表）
    if c0["tables"]:
        rows0 = c0["tables"][0]
        b0cards.append({
            "id": "T0.1", "name": "九问的万能句式", "proj": "通用", "blind": True,
            "note": "九个问题其实是四种问法：为什么用、不用行不行、它落在哪、坏了怎么办。先背这一页，后面每个技术点都是往里填。",
            "cols": rows0[0], "rows": rows0[1:],
        })

    # 四个替代方向
    alt_rows = []
    for item in c0["lists"]:
        m = re.match(r"^\*\*(.+?)\*\*(?:——|—)(.*)$", item)
        if m:
            alt_rows.append([m.group(1), m.group(2).strip()])
    if alt_rows:
        b0cards.append({
            "id": "T0.2", "name": "四个高频替代方向", "proj": "通用", "blind": True,
            "note": "第 3 问（替代是什么）基本从这四个里挑，挑一个说清「为什么否决它」就够。",
            "cols": ["方向", "它是什么、为什么可能被否决"], "rows": alt_rows,
        })

    # 三条纪律 + 项目徽标
    disc = [x for x in c0["lists"] if x not in c0["lists"][:len(alt_rows)]]
    rules = []
    for item in disc:
        item = re.sub(r"^\*\*(.+?)\*\*", r"**\1**", item)
        rules.append(["纪律", item])
    proj_note = ""
    for p in c0["paras"]:
        if "徽标" in p or "仅投研" in p:
            proj_note = p
    rule_rows = [["规矩 " + str(k + 1), v] for k, v in enumerate(disc)]
    if proj_note:
        rule_rows.append(["项目徽标", proj_note])
    b0cards.append({
        "id": "T0.3", "name": "答题纪律与项目徽标怎么用", "proj": "通用", "blind": False,
        "note": "这几条是答题时的语气纪律，不是知识。项目徽标那一段最要紧：说串项目比说错细节更致命。",
        "cols": ["项", "内容"],
        "rows": rule_rows,
    })

    # 技术点地图
    if c1["tables"]:
        rows1 = c1["tables"][0]
        b0cards.append({
            "id": "T0.4", "name": "技术点地图", "proj": "通用", "blind": False,
            "note": "十八个技术点，只有五个两边都有。这张表是防串用的，考前扫一遍。",
            "cols": rows1[0], "rows": rows1[1:],
        })

    # 高危问法
    if c5["tables"]:
        rows5 = c5["tables"][0]
        b0cards.append({
            "id": "T0.5", "name": "五个高危问法", "proj": "通用", "blind": True,
            "note": "这五个问题他一定会挑一个问。先看「他真正在问什么」，再看怎么答。",
            "cols": rows5[0], "rows": rows5[1:],
        })

    # 附录
    appx_paras = [p for p in cap["paras"] if p]
    if appx_paras:
        b0cards.append({
            "id": "T0.6", "name": "附录一页纸", "proj": "通用", "blind": False,
            "note": "考前十分钟只看这一张。",
            "cols": [], "rows": [], "paras": appx_paras,
        })

    blocks.append({
        "key": "0", "title": "先看这几页", "sub": "九问句式 · 技术点地图 · 高危问法 · 一页纸",
        "cards": b0cards,
    })

    # ---------- 板块 1：核心 12 ----------
    cards1 = []
    for no in ["2.%d" % k for k in range(1, 13)]:
        sec = tq.get(no)
        if not sec:
            continue
        name, proj = split_tag(sec["title"])
        cards1.append({
            "id": "T" + no, "name": name, "proj": proj, "blind": True,
            "note": sec["note"],
            "cols": sec["cols"], "rows": sec["rows"],
        })
    blocks.append({
        "key": "1", "title": "核心 12 个技术点", "sub": "九问全填 · 每问一句能背的话 + 被追问补一句",
        "cards": cards1,
    })

    # ---------- 板块 2：次要 6 ----------
    cards2 = []
    for no in ["3.%d" % k for k in range(1, 7)]:
        sec = tq.get(no)
        if not sec:
            continue
        name, proj = split_tag(sec["title"])
        cards2.append({
            "id": "T" + no, "name": name, "proj": proj, "blind": True,
            "note": sec["note"] if sec["note"] else "被问到就答三句，别主动展开。",
            "cols": sec["cols"], "rows": sec["rows"],
        })
    blocks.append({
        "key": "2", "title": "次要 6 个技术点", "sub": "每个只背三问 · 被问到才答，别主动展开",
        "cards": cards2,
    })

    # ---------- 板块 3：工程栈 ----------
    c4 = next(c for c in chapters if c["title"].startswith("第 4 章"))
    cards3 = []
    if c4["tables"]:
        rows4 = c4["tables"][0]
        head = rows4[0]
        for k, r in enumerate(rows4[1:], 1):
            cards3.append({
                "id": "T4.%d" % k, "name": r[0], "proj": r[1] if len(r) > 1 else "", "blind": True,
                "note": "工程栈只答一句就够，别展开——展开会显得在凑技术名词。",
                "cols": [head[1], head[2], head[3]],
                "rows": [[r[1], r[2], r[3]]],
            })
    blocks.append({
        "key": "3", "title": "工程栈选型", "sub": "十二项 · 每项一句话：选它因为什么、换掉损失什么",
        "cards": cards3,
    })

    total = sum(len(b["cards"]) for b in blocks)

    out = ['# -*- coding: utf-8 -*-',
           '"""技术点 × 九问 的前端数据（由 gen_techq.py 从主稿自动生成，勿手改）"""',
           '',
           'BLOCKS = ' + pprint.pformat(blocks, width=110, sort_dicts=False),
           '',
           'TOTAL = %d' % total,
           '']
    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))

    print("written:", OUT)
    print("blocks:", [(b["title"], len(b["cards"])) for b in blocks])
    print("total cards:", total)
    for b in blocks:
        for c in b["cards"]:
            print("   %-8s %-2d行 %-28s %s" % (c["id"], len(c["rows"]), c["name"][:26], c["proj"]))


if __name__ == "__main__":
    main()

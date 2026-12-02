# -*- coding: utf-8 -*-
"""把 ckjv.asia 的 ckjv.js 圣经数据解析为干净的知识库文本。
清洗规则与网站 database.html 的 printdatabase/removeEnglish 一致：
去掉 <HY></HY> 标记、去掉（English）英文对照括注、去掉全角空格。
"""
import re, json, sys

SRC = "/Users/wangxiaodong/Documents/小芥末/知识库资料/ckjv原始数据.js"
OUT = "/Users/wangxiaodong/Documents/小芥末/知识库资料/CKJV中文英王钦定本_全文.txt"

raw = open(SRC, encoding="utf-8-sig").read()

# 标准 66 卷书名映射（缩写 -> 全书名）
BOOK_NAMES = {
    "创": "创世记", "出": "出埃及记", "利": "利未记", "民": "民数记", "申": "申命记",
    "书": "约书亚记", "士": "士师记", "得": "路得记", "撒上": "撒母耳记上", "撒下": "撒母耳记下",
    "王上": "列王纪上", "王下": "列王纪下", "代上": "历代志上", "代下": "历代志下",
    "拉": "以斯拉记", "尼": "尼希米记", "斯": "以斯帖记", "伯": "约伯记", "诗": "诗篇",
    "箴": "箴言", "传": "传道书", "歌": "雅歌", "赛": "以赛亚书", "耶": "耶利米书",
    "哀": "耶利米哀歌", "结": "以西结书", "但": "但以理书", "何": "何西阿书", "珥": "约珥书",
    "摩": "阿摩司书", "俄": "俄巴底亚书", "拿": "约拿书", "弥": "弥迦书", "鸿": "那鸿书",
    "哈": "哈巴谷书", "番": "西番雅书", "该": "哈该书", "亚": "撒迦利亚书", "玛": "玛拉基书",
    "太": "马太福音", "可": "马可福音", "路": "路加福音", "约": "约翰福音", "徒": "使徒行传",
    "罗": "罗马书", "林前": "哥林多前书", "林后": "哥林多后书", "加": "加拉太书", "弗": "以弗所书",
    "腓": "腓立比书", "西": "歌罗西书", "帖前": "帖撒罗尼迦前书", "帖后": "帖撒罗尼迦后书",
    "提前": "提摩太前书", "提后": "提摩太后书", "多": "提多书", "门": "腓利门书", "来": "希伯来书",
    "雅": "雅各书", "彼前": "彼得前书", "彼后": "彼得后书", "约壹": "约翰一书", "约贰": "约翰二书",
    "约叁": "约翰三书", "犹": "犹大书", "启": "启示录",
    # 原文中实际使用的变体缩写
    "林後": "哥林多后书", "帖後": "帖撒罗尼迦后书", "提後": "提摩太后书", "彼後": "彼得后书",
    "约一": "约翰一书", "约二": "约翰二书", "约三": "约翰三书",
}

verse_re = re.compile(r'^"([\u4e00-\u9fff]+\d+:\d+)\s(.*?)",?\s*$')
verses = []
for line in raw.splitlines():
    mm = verse_re.match(line.strip())
    if mm:
        ref, text = mm.group(1), mm.group(2)
        text = text.replace("<HY>", "").replace("</HY>", "")
        text = re.sub(r'（[A-Za-z][^）]*）', '', text)  # 英文对照括注
        text = text.replace("[", "").replace("]", "")
        text = text.replace("\u3000", "")  # 全角空格（原文用于“　神”前）
        text = text.replace('\\"', '"').strip()
        verses.append((ref, text))

# 按 书缩写 -> 章 分组
abbr_order = []
groups = {}
for ref, text in verses:
    abbr, chap = re.match(r'([\u4e00-\u9fff]+)(\d+):\d+', ref).groups()
    if abbr not in groups:
        groups[abbr] = {}
        abbr_order.append(abbr)
    groups[abbr].setdefault(int(chap), []).append((ref, text))

lines_out = ["中文英王钦定本 Chinese King James Version（CKJV）",
             "来源：https://www.ckjv.asia/ckjv_god_sc/database.html",
             "说明：已去除原文中的英文对照括注与标记，纯中文经文，按书卷、章节排列，每节一行，节引用格式如 创1:1。",
             ""]
nchap = 0
for i, abbr in enumerate(abbr_order):
    full = BOOK_NAMES.get(abbr, abbr)
    lines_out.append("")
    lines_out.append(f"==== {full}（{abbr}） ====")
    for chap in sorted(groups[abbr]):
        nchap += 1
        lines_out.append("")
        lines_out.append(f"—— {full} 第{chap}章 ——")
        for ref, text in groups[abbr][chap]:
            lines_out.append(f"{ref} {text}")

open(OUT, "w", encoding="utf-8").write("\n".join(lines_out) + "\n")

missing = [a for a in abbr_order if a not in BOOK_NAMES]
stats = {"书卷数": len(abbr_order), "章数": nchap, "节数": len(verses),
         "首节": verses[0], "末节": verses[-1],
         "未识别缩写": missing, "书卷顺序": [BOOK_NAMES.get(a, a) for a in abbr_order]}
print(json.dumps(stats, ensure_ascii=False, indent=1))
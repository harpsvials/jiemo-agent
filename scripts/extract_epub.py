#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提取大卫鲍森 epub 为纯文本，按 spine 顺序，每章加【标题】标记。"""
import zipfile, re, html as H, os

SRC = "/Users/wangxiaodong/Downloads/大卫鲍森新旧约纵览全集.epub"
OUT = "/Users/wangxiaodong/Documents/小芥末/知识库资料/大卫鲍森新旧约纵览全集_全文.txt"

z = zipfile.ZipFile(SRC)
container = z.read("META-INF/container.xml").decode("utf-8")
opf_path = re.search(r'full-path="([^"]+)"', container).group(1)
opf = z.read(opf_path).decode("utf-8")
base = opf_path.rsplit("/", 1)[0] + "/" if "/" in opf_path else ""

manifest = {}
for m in re.finditer(r"<(?:\w+:)?item\b[^>]*>", opf):
    tag = m.group(0)
    i = re.search(r'id="([^"]+)"', tag)
    h = re.search(r'href="([^"]+)"', tag)
    if i and h:
        manifest[i.group(1)] = h.group(1)
spine = re.findall(r'<(?:\w+:)?itemref[^>]*idref="([^"]+)"', opf)

def clean_html(t):
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"<(script|style|head)[^>]*>.*?</\1>", "", t, flags=re.S | re.I)
    b = re.search(r"<body[^>]*>(.*)</body>", t, re.S | re.I)
    body = b.group(1) if b else t
    body = re.sub(r"<(br|/p|/div|/h[1-6]|/li)[^>]*>", "\n", body, flags=re.I)
    body = re.sub(r"<[^>]+>", "", body)
    body = H.unescape(body)
    lines = [re.sub(r"[ \t　]+", " ", l).strip() for l in body.split("\n")]
    return "\n".join(l for l in lines if l)

parts = ["《大卫鲍森新旧约纵览全集》",
         "来源：用户提供的 EPUB 电子书（大卫·鲍森 David Pawson 讲道整理）",
         "说明：按原书章节顺序提取为纯文本，【】内为章节标题。", ""]
n = 0
for idref in spine:
    href = manifest.get(idref)
    if not href or not href.endswith((".html", ".xhtml", ".htm")):
        continue
    path = base + href
    try:
        raw = z.read(path)
    except KeyError:
        continue
    t = raw.decode("utf-8", errors="ignore")
    title = ""
    mt = re.search(r"<title[^>]*>(.*?)</title>", t, re.S | re.I)
    if mt:
        title = H.unescape(re.sub(r"<[^>]+>", "", mt.group(1))).strip()
    if not title:
        mh = re.search(r"<h[12][^>]*>(.*?)</h[12]>", t, re.S | re.I)
        if mh:
            title = H.unescape(re.sub(r"<[^>]+>", "", mh.group(1))).strip()
    text = clean_html(t)
    if len(text) < 30:
        continue
    if "catalog" in href or "目录" in title:
        continue
    n += 1
    parts.append(f"【{title or '第%d节' % n}】\n{text}\n")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(parts))
print(f"章节数: {n} | 输出: {os.path.getsize(OUT)//1024}KB")
print("前300字:", "\n".join(parts)[:300])
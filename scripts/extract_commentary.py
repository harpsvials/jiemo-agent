# -*- coding: utf-8 -*-
"""按阅读顺序提取圣经背景注释 PDF 文本（自动识别单栏/双栏），带 PDF 页码标记。"""
import pymupdf, re, json, sys

if len(sys.argv) == 4:
    JOBS = [(sys.argv[1], sys.argv[2], sys.argv[3])]
else:
    JOBS = [
    ("/Users/wangxiaodong/Documents/小芥末/知识库资料/旧约圣经背景注释ok.pdf",
     "/Users/wangxiaodong/Documents/小芥末/知识库资料/旧约圣经背景注释_全文.txt",
     "旧约圣经背景注释（IVP Bible Background Commentary: Old Testament 中文版）"),
    ("/Users/wangxiaodong/Documents/小芥末/知识库资料/新约圣经背景注释.pdf",
     "/Users/wangxiaodong/Documents/小芥末/知识库资料/新约圣经背景注释_全文.txt",
     "新约圣经背景注释（IVP Bible Background Commentary: New Testament 中文版）"),
]

def clean(t):
    t = t.replace("\u3000", " ").replace("\xa0", " ")
    t = re.sub(r'[ \t]+', ' ', t)
    return t.strip()

def page_text(page):
    W, H = page.rect.width, page.rect.height
    blocks = [b for b in page.get_text("blocks") if b[6] == 0 and clean(b[4])]
    # 去掉页眉页脚（页面上下边缘的窄条）
    blocks = [b for b in blocks if not (b[3] < 55 or b[1] > H - 50)]
    if not blocks:
        return ""
    left  = [b for b in blocks if (b[0]+b[2])/2 < W/2 and (b[2]-b[0]) < 0.62*W]
    right = [b for b in blocks if (b[0]+b[2])/2 >= W/2 and (b[2]-b[0]) < 0.62*W]
    wide  = [b for b in blocks if (b[2]-b[0]) >= 0.62*W]
    two_col = len(left) >= 3 and len(right) >= 3
    if not two_col:
        return "\n".join(clean(b[4]) for b in sorted(blocks, key=lambda b: (b[1], b[0])))
    # 双栏：以跨栏块为分界带，带内先左栏后右栏
    out = []
    wide.sort(key=lambda b: b[1])
    prev = -1e9
    for wb in wide:
        band_l = sorted([b for b in left  if prev <= b[1] < wb[1]], key=lambda b: b[1])
        band_r = sorted([b for b in right if prev <= b[1] < wb[1]], key=lambda b: b[1])
        out += [clean(b[4]) for b in band_l + band_r]
        out.append(clean(wb[4]))
        prev = wb[3]
    out += [clean(b[4]) for b in sorted([b for b in left if b[1] >= prev], key=lambda b: b[1])]
    out += [clean(b[4]) for b in sorted([b for b in right if b[1] >= prev], key=lambda b: b[1])]
    return "\n".join(out)

stats = []
for src, dst, title in JOBS:
    d = pymupdf.open(src)
    parts = [title, "来源文件：" + src.split("/")[-1],
             "说明：按阅读顺序提取（双栏页已按左栏→右栏重排），【PDF第N页】为原 PDF 文件页码，用于溯源。", ""]
    total = 0
    for i, page in enumerate(d, 1):
        t = page_text(page)
        total += len(t)
        parts.append(f"\n【PDF第{i}页】\n{t}")
    open(dst, "w", encoding="utf-8").write("\n".join(parts) + "\n")
    stats.append({"书": title.split("（")[0], "页数": d.page_count, "提取字符数": total, "输出": dst})
    d.close()
print(json.dumps(stats, ensure_ascii=False, indent=1))
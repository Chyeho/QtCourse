# -*- coding: utf-8 -*-
from docx import Document
from lxml import etree
W="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
doc = Document(r"C:\Users\Administrator\Desktop\实验3-QtSQL数据库模块与View-Model结构的使用_2026秋.docx")
cell = doc.tables[0].rows[4].cells[0]
ps = cell.paragraphs
def dump(p, tag):
    print("###", tag, repr(p.text))
    ppr = p._p.find(W+"pPr")
    if ppr is not None:
        print(" pPr:", etree.tostring(ppr, encoding="unicode").replace('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"',''))
    for r in p._p.findall(W+"r"):
        rpr = r.find(W+"rPr")
        if rpr is not None:
            print(" rPr:", etree.tostring(rpr, encoding="unicode").replace('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"',''))
for i,p in enumerate(ps):
    t=p.text.strip()
    if t in ("主要代码：","问题：","实验总结：") or t.startswith("出错分析"):
        dump(p, "anchor#%d"%i)
        nxt=ps[i+1]
        dump(nxt, "next#%d"%(i+1))

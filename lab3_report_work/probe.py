# -*- coding: utf-8 -*-
from docx import Document
from lxml import etree
doc = Document(r"C:\Users\Administrator\Desktop\实验3-QtSQL数据库模块与View-Model结构的使用_2026秋.docx")
cell = doc.tables[0].rows[4].cells[0]
ps = cell.paragraphs
for i in [60,61,103,104,127,128,129]:
    print("=== P%d text=%r ===" % (i, ps[i].text))
    print(etree.tostring(ps[i]._p, pretty_print=True, encoding="unicode")[:1200])

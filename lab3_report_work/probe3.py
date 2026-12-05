# -*- coding: utf-8 -*-
from docx import Document
doc = Document(r"C:\Users\Administrator\Desktop\实验3-QtSQL数据库模块与View-Model结构的使用_2026秋.docx")
t = doc.tables[0]
for ri in [1,2]:
    print("row", ri, [c.text for c in t.rows[ri].cells])

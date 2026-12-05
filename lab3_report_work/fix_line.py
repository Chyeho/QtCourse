# -*- coding: utf-8 -*-
from docx import Document
TARGET = r"C:\Users\Administrator\Desktop\实验3-QtSQL数据库模块与View-Model结构的使用_2026秋.docx"
doc = Document(TARGET)
cell = doc.tables[0].rows[4].cells[0]
new = 'm_model->setFilter("NAME LIKE \'%" + kw + "%\' OR MOBILEPHONE LIKE \'%" + kw + "%\' OR ID LIKE \'%" + kw + "%\' OR ID_CARD LIKE \'%" + kw + "%\'");'
for p in cell.paragraphs:
    if "setFilter" in p.text:
        for r in p.runs:
            r.text = ""
        p.runs[0].text = new if p.runs else None
        if not p.runs:
            p.add_run(new)
        else:
            p.runs[0].text = new
        print("fixed:", p.text)
doc.save(TARGET)

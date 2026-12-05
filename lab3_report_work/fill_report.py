# -*- coding: utf-8 -*-
import shutil
from copy import deepcopy
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

TARGET = r"C:\Users\Administrator\Desktop\实验3-QtSQL数据库模块与View-Model结构的使用_2026秋.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

doc = Document(TARGET)
cell = doc.tables[0].rows[4].cells[0]
ps = cell.paragraphs


def clear_runs(p):
    for r in p._p.findall(W + "r"):
        p._p.remove(r)


def write_line(p, text, code=False):
    run = p.add_run(text)
    if code:
        run.font.name = "Consolas"
        rpr = run._element.get_or_add_rPr()
        rf = rpr.get_or_add_rFonts()
        rf.set(qn("w:eastAsia"), "Consolas")
        rf.set(qn("w:ascii"), "Consolas")
        rf.set(qn("w:hAnsi"), "Consolas")
        run.font.size = Pt(9)


def fill_after(anchor, lines, code=False, occurrence=0):
    idxs = [i for i, p in enumerate(ps) if p.text.strip() == anchor]
    assert len(idxs) > occurrence, "anchor not found: %s" % anchor
    ai = idxs[occurrence]
    first = ps[ai + 1]
    clear_runs(first)
    write_line(first, lines[0], code)
    prev = first._p
    for line in lines[1:]:
        new_p = deepcopy(first._p)
        for r in new_p.findall(W + "r"):
            new_p.remove(r)
        prev.addnext(new_p)
        prev = new_p
        write_line(Paragraph(new_p, first._parent), line, code)


# ---------- 各步骤主要代码 ----------
code1 = [
    "CREATE DATABASE hospital_system DEFAULT CHARACTER SET utf8mb4;",
    "USE hospital_system;",
    "CREATE TABLE patient (",
    "    ID VARCHAR(32) PRIMARY KEY, ID_CARD VARCHAR(20), NAME VARCHAR(50),",
    "    SEX TINYINT, DOB VARCHAR(20), HEIGHT DOUBLE, WEIGHT DOUBLE,",
    "    MOBILEPHONE VARCHAR(20), AGE INT, CREATEDTIMESTAMP VARCHAR(30)",
    ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;",
    "-- department、user、doctor、history 表按 ER 图同理建立，并设置主键与外键约束",
]

code2 = [
    "m_stack = new QStackedWidget(this);",
    "m_loginPage    = new LoginWidget(this);        // 登录页",
    "m_welcomePage  = new WelcomeWidget(this);      // 欢迎页",
    "m_patientPage  = new PatientWidget(this);     // 患者管理页",
    "m_patientEditPage = new PatientEditWidget(this); // 编辑患者页",
    "m_stack->addWidget(m_loginPage);",
    "m_stack->addWidget(m_welcomePage);",
    "m_stack->addWidget(m_patientPage);",
    "m_stack->addWidget(m_patientEditPage);",
    "// 全局样式表统一医疗蓝主题：白色圆角卡片、蓝色主按钮、蓝底白字表头",
]

code3 = [
    "void MainWindow::gotoPage(PageIndex index, const QString &title) {",
    "    m_stack->setCurrentIndex(index);",
    "    setPageTitle(title);",
    "}",
    "void MainWindow::goBack() {",
    "    switch (m_stack->currentIndex()) {",
    "    case PagePatientEdit: gotoPage(PagePatient, \"患者管理\"); break;",
    "    case PagePatient:     gotoPage(PageWelcome, \"欢迎\");     break;",
    "    case PageWelcome:     gotoPage(PageLogin, \"登录\");       break;",
    "    }",
    "}",
]

code4 = [
    "m_db = QSqlDatabase::addDatabase(\"QMYSQL\");",
    "m_db.setHostName(\"localhost\");",
    "m_db.setPort(3306);",
    "m_db.setDatabaseName(\"hospital_system\");",
    "m_db.setUserName(\"root\");",
    "m_db.setPassword(\"****\");",
    "if (!m_db.open()) {",
    "    m_lastError = m_db.lastError().text();  // 连接失败记录错误并弹窗提示",
    "    return false;",
    "}",
]

code5 = [
    "QSqlQuery query(Database::instance().db());",
    "query.prepare(\"SELECT ID, FULLNAME FROM `user` WHERE USERNAME=? AND PASSWORD=?\");",
    "query.addBindValue(username);",
    "query.addBindValue(password);",
    "if (query.exec() && query.next()) {",
    "    m_currentUserId = query.value(\"ID\").toString();",
    "    gotoPage(PageWelcome, \"欢迎\");",
    "} else {",
    "    QMessageBox::warning(this, \"登录失败\", \"用户名或密码错误\");",
    "}",
]

code6 = [
    "m_model = new PatientModel(this, Database::instance().db());",
    "m_model->setTable(\"patient\");",
    "m_model->setEditStrategy(QSqlTableModel::OnManualSubmit);",
    "// 模糊查询：编号 / 姓名 / 身份证 / 手机号",
    "m_model->setFilter(\"NAME LIKE '\" + kw + \"%' OR MOBILEPHONE LIKE '\" + kw + \"%\");",
    "m_model->select();",
    "// 删除：选中行弹确认框，removeRow + submitAll，失败 revertAll 回滚",
    "// 性别映射：数据库 1/0 在视图层显示为 男/女",
    "QVariant PatientModel::data(const QModelIndex &idx, int role) const {",
    "    if (role == Qt::DisplayRole && idx.column() == 3)",
    "        return QSqlTableModel::data(idx).toInt() == 1 ? \"男\" : \"女\";",
    "    return QSqlTableModel::data(idx, role);",
    "}",
]

code7 = [
    "if (edit->isAddMode())",
    "    query.prepare(\"INSERT INTO patient (ID,ID_CARD,NAME,SEX,DOB,HEIGHT,\"",
    "                  \"WEIGHT,MOBILEPHONE,AGE,CREATEDTIMESTAMP) VALUES (?,?,?,?,?,?,?,?,?,?)\");",
    "else",
    "    query.prepare(\"UPDATE patient SET ID_CARD=?,NAME=?,SEX=?,DOB=?,HEIGHT=?,\"",
    "                  \"WEIGHT=?,MOBILEPHONE=?,AGE=? WHERE ID=?\");",
    "// 绑定表单字段，年龄按出生日期计算；保存成功后 patientPage->refresh() 刷新视图",
]

for i, c in enumerate([code1, code2, code3, code4, code5, code6, code7]):
    fill_after("主要代码：", c, code=True, occurrence=i)

# ---------- AI 辅助过程 ----------
ai = {
    "问题：": ["程序连接 MySQL 时报 “Driver not loaded”，QMYSQL 驱动不可用，患者列表无法加载数据库记录。"],
    "提示词：": ["Qt6（MinGW）环境下如何编译并部署 MySQL 驱动 qsqlmysql.dll？运行时还需要哪些依赖库？"],
    "AI方案：": ["使用 Qt 源码中的 mysql 插件工程，通过 qmake + mingw32-make 编译生成 qsqlmysql.dll，放入 plugins/sqldrivers；并将 libmysql.dll、libssl-3-x64.dll、libcrypto-3-x64.dll 复制到程序运行目录。"],
    "运行/数据验证：": ["部署依赖后重启程序，登录成功，患者列表正确显示数据库中的记录；随后连续执行查询、新增、修改、删除，界面显示与数据库内容保持一致。"],
    "发现的问题：": ["驱动 dll 就位后仍提示 Driver not loaded，排查发现缺少 libssl、libcrypto 等运行时依赖；编译阶段还多次报“不完整类型”错误，原因是缺少对应 Qt 头文件 include。"],
    "自己的修改：": ["按编译报错逐一补全 QHeaderView、QSqlTableModel、QComboBox 等头文件；字符串替换改用 QLatin1String 消除重载歧义；核对连接参数与表字段，确认数据流向后再进行结果验证。"],
}
for anchor, lines in ai.items():
    fill_after(anchor, lines, code=False)

# ---------- 实验总结 ----------
summary = [
    "本实验基于 Qt6 + MySQL 实现医院诊疗系统患者信息管理，按 MVC 分离界面页面、QSqlTableModel 模型与 Database 单例数据访问。通过 QStackedWidget 完成登录、欢迎、患者列表、编辑表单四个页面切换；用 QSqlQuery 参数化查询完成登录校验，用 QSqlTableModel 绑定 TableView 实现列表显示、模糊查询、删除确认与增改刷新，并在模型层将性别 1/0 映射为男/女显示。",
    "开发中主要遇到两类问题：一是本机未内置 MySQL 驱动，需自行编译 qsqlmysql.dll 并补齐 libmysql、ssl、crypto 运行库；二是 Qt 私有类型报不完整类型错误，需显式包含对应头文件。对 AI 生成的数据库访问与 Model/View 代码，我通过实际连接数据库、核对表字段、在程序内连续执行增删改查并比对界面与数据库内容进行验证。",
    "异常处理上区分了空输入、凭据错误、连接失败与提交失败；查询无结果、未选中删除、连接失败均有明确提示，删除需确认，保存后模型 select() 刷新，保证了数据一致性。医生/科室管理与操作记录为选做项，后续可继续补充。",
]

# 定位“实验总结：”锚点，跳过其后红字说明段，从第一个空段开始填
sum_idx = [i for i, p in enumerate(ps) if p.text.strip() == "实验总结："][0]
ti = sum_idx + 1
while ps[ti].text.strip() != "":
    ti += 1
first = ps[ti]
clear_runs(first)
write_line(first, summary[0], code=False)
prev = first._p
for line in summary[1:]:
    new_p = deepcopy(first._p)
    for r in new_p.findall(W + "r"):
        new_p.remove(r)
    prev.addnext(new_p)
    prev = new_p
    write_line(Paragraph(new_p, first._parent), line, code=False)

# ---------- 表头：姓名 / 学号 / 班级 ----------
def set_header(cell_idx, text):
    p = doc.tables[0].rows[1].cells[cell_idx].paragraphs[0]
    clear_runs(p)
    p.add_run(text)

set_header(1, "程迪宏")
set_header(3, "2024414290206")
set_header(5, "软件工程2班")

doc.save(TARGET)
print("saved")

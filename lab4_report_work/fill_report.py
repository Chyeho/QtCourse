# -*- coding: utf-8 -*-
import shutil
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

SRC = r"D:\soft\qt\qt6\projects\QtCourse\lab4_report_work\SOURCE.docx"
OUT = r"D:\soft\qt\qt6\projects\QtCourse\lab4_report_work\实验4-多线程程序设计_2026秋-程迪宏.docx"
SHOTS = r"D:\soft\qt\qt6\projects\QtCourse\lab4_thread\shots"

shutil.copy(SRC, OUT)
doc = Document(OUT)
cell = doc.tables[0].rows[4].cells[0]
ps = cell.paragraphs

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def clear_runs(p):
    for r in p._p.findall(W + "r"):
        p._p.remove(r)


def style_run(run, code=False):
    if code:
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        rpr = run._element.get_or_add_rPr()
        rf = rpr.get_or_add_rFonts()
        rf.set(qn("w:ascii"), "Consolas")
        rf.set(qn("w:hAnsi"), "Consolas")
        rf.set(qn("w:eastAsia"), "Consolas")
    else:
        run.font.name = "宋体"
        run.font.size = Pt(12)
        rpr = run._element.get_or_add_rPr()
        rf = rpr.get_or_add_rFonts()
        rf.set(qn("w:ascii"), "宋体")
        rf.set(qn("w:hAnsi"), "宋体")
        rf.set(qn("w:eastAsia"), "宋体")


def write_line(p, text, code=False):
    clear_runs(p)
    run = p.add_run(text)
    style_run(run, code)


def new_para_after(prev_p):
    p = OxmlElement("w:p")
    prev_p._p.addnext(p)
    return Paragraph(p, prev_p._parent)


# ---------- 封面信息 ----------
row1 = doc.tables[0].rows[1].cells
row1[1].paragraphs[0].add_run("程迪宏")
row1[3].paragraphs[0].add_run("2026124")
row1[5].paragraphs[0].add_run("软件工程2班")
for c in (row1[1], row1[3], row1[5]):
    for r in c.paragraphs[0].runs:
        style_run(r, False)

# ---------- 各步骤内容 ----------
steps = [
    {
        "desc": "采用 subdirs 顶层工程，划分为 server（服务器）与 client（客户端）两个子项目；界面按参考图实现登录页与聊天页，并采用青绿色系简约配色美化。",
        "code": [
            "# lab4_thread.pro（subdirs 顶层工程）",
            "TEMPLATE = subdirs",
            "SUBDIRS += server client",
            "",
            "# server.pro / client.pro",
            "QT += widgets network",
            "CONFIG += c++17",
            "TARGET = chatserver   # 客户端为 chatclient",
            "",
            "// 登录页：标题横幅 + 分组表单（服务器IP地址、昵称）+ 登录按钮",
            "m_ipEdit = new QLineEdit(\"127.0.0.1\");",
            "m_nameEdit = new QLineEdit();",
            "form->addRow(\"服务器IP地址：\", m_ipEdit);",
            "form->addRow(\"昵称：\", m_nameEdit);",
            "",
            "// 聊天页：左侧聊天记录 QTextEdit，右侧在线用户 QListWidget",
            "// 底部：消息输入框 + 发送 + 退出",
            "h->addWidget(m_chatEdit, 1);",
            "h->addWidget(m_userList);",
            "bottom->addWidget(m_msgEdit);",
            "bottom->addWidget(sendBtn);",
            "bottom->addWidget(quitBtn);",
        ],
        "imgs": ["client_login.png"],
    },
    {
        "desc": "在服务器与客户端窗口类中声明网络通讯相关槽函数，连接按钮点击、连接建立、可读、断开等信号，作为后续通讯与调试的原型。",
        "code": [
            "// serverwindow.h",
            "private slots:",
            "    void onToggleServer();    // 启动 / 停止服务器",
            "    void onNewConnection();   // 有新客户端接入",
            "    void onReadyRead();        // 读取客户端发来的数据",
            "    void onDisconnected();     // 客户端断开连接",
            "",
            "// clientwindow.h",
            "private slots:",
            "    void onLogin();            // 点击“登录聊天室”",
            "    void onSend();             // 点击“发送”",
            "    void onLogout();           // 点击“退出”",
            "    void onConnected();        // 与服务器连接成功",
            "    void onDisconnected();     // 与服务器断开",
            "    void onReadyRead();        // 读取服务器数据",
            "    void onErrorOccurred(QAbstractSocket::SocketError err);",
        ],
        "imgs": ["server_log.png"],
    },
    {
        "desc": "服务器点击“启动服务器”后在 8888 端口监听，新连接到来时创建 QTcpSocket 并登记到在线用户表，通过 write/flush 向指定连接发送 JSON 数据。",
        "code": [
            "void ServerWindow::onToggleServer()",
            "{",
            "    if (!m_server) {",
            "        m_server = new QTcpServer(this);",
            "        connect(m_server, &QTcpServer::newConnection,",
            "                this, &ServerWindow::onNewConnection);",
            "        if (!m_server->listen(QHostAddress::Any, SERVER_PORT)) {",
            "            appendLog(\"服务器启动失败：\" + m_server->errorString());",
            "            return;",
            "        }",
            "        appendLog(QString(\"服务器已启动，监听端口 %1\").arg(SERVER_PORT));",
            "    } else {",
            "        for (auto *sock : m_users.keys()) sock->close();",
            "        m_server->close();",
            "        m_server->deleteLater();",
            "        m_server = nullptr;",
            "        m_users.clear();",
            "    }",
            "}",
            "",
            "void ServerWindow::onNewConnection()",
            "{",
            "    while (m_server->hasPendingConnections()) {",
            "        QTcpSocket *sock = m_server->nextPendingConnection();",
            "        m_users.insert(sock, \"\");",
            "        connect(sock, &QTcpSocket::readyRead, this, &ServerWindow::onReadyRead);",
            "        connect(sock, &QTcpSocket::disconnected, this, &ServerWindow::onDisconnected);",
            "        appendLog(\"新的用户连接上了：\" + sock->peerAddress().toString());",
            "    }",
            "}",
            "",
            "void ServerWindow::sendTo(QTcpSocket *sock, const QJsonObject &obj)",
            "{",
            "    QByteArray data = QJsonDocument(obj).toJson(QJsonDocument::Compact);",
            "    data += '\\n';",
            "    sock->write(data);",
            "    sock->flush();",
            "}",
        ],
        "imgs": ["server_log.png"],
    },
    {
        "desc": "客户端填写 IP 与昵称后连接服务器，连接成功后发送 login 消息；输入消息点击“发送”后按 JSON 格式发送给服务器。",
        "code": [
            "void ClientWindow::onLogin()",
            "{",
            "    const QString ip = m_ipEdit->text().trimmed();",
            "    m_username = m_nameEdit->text().trimmed();",
            "    if (ip.isEmpty() || m_username.isEmpty()) {",
            "        QMessageBox::warning(this, \"提示\", \"请填写服务器IP地址和昵称\");",
            "        return;",
            "    }",
            "    m_socket->abort();",
            "    m_socket->connectToHost(ip, SERVER_PORT);",
            "}",
            "",
            "void ClientWindow::onConnected()",
            "{",
            "    QJsonObject obj;",
            "    obj[\"type\"] = \"login\";",
            "    obj[\"username\"] = m_username;",
            "    sendJson(obj);",
            "    m_stack->setCurrentIndex(1);",
            "}",
            "",
            "void ClientWindow::onSend()",
            "{",
            "    const QString text = m_msgEdit->text().trimmed();",
            "    if (text.isEmpty()) return;",
            "    QJsonObject obj;",
            "    obj[\"type\"] = \"message\";",
            "    obj[\"text\"] = text;",
            "    sendJson(obj);",
            "    m_msgEdit->clear();",
            "}",
        ],
        "imgs": ["client_chat.png"],
    },
    {
        "desc": "服务器按换行符切分接收缓存，逐行解析 JSON，按 login/message 等类型分别处理，并在日志中打印收到的 JSON 内容便于调试。",
        "code": [
            "void ServerWindow::onReadyRead()",
            "{",
            "    auto *sock = qobject_cast<QTcpSocket *>(sender());",
            "    QByteArray buffer = sock->property(\"buffer\").toByteArray();",
            "    buffer += sock->readAll();",
            "    while (true) {",
            "        int idx = buffer.indexOf('\\n');",
            "        if (idx < 0) break;",
            "        QByteArray line = buffer.left(idx).trimmed();",
            "        buffer = buffer.mid(idx + 1);",
            "        if (line.isEmpty()) continue;",
            "        QJsonParseError err;",
            "        QJsonDocument doc = QJsonDocument::fromJson(line, &err);",
            "        if (err.error != QJsonParseError::NoError || !doc.isObject()) continue;",
            "        handleMessage(sock, doc.object());",
            "    }",
            "    sock->setProperty(\"buffer\", buffer);",
            "}",
            "",
            "void ServerWindow::handleMessage(QTcpSocket *sock, const QJsonObject &obj)",
            "{",
            "    const QString type = obj.value(\"type\").toString();",
            "    if (type == \"login\") {",
            "        m_users[sock] = obj.value(\"username\").toString();",
            "        QJsonObject join;",
            "        join[\"type\"] = \"newuser\";",
            "        join[\"username\"] = m_users.value(sock);",
            "        broadcast(join, sock);",
            "        refreshUserList();",
            "    } else if (type == \"message\") {",
            "        QJsonObject msg;",
            "        msg[\"type\"] = \"message\";",
            "        msg[\"sender\"] = m_users.value(sock, \"unknown\");",
            "        msg[\"text\"] = obj.value(\"text\").toString();",
            "        broadcast(msg);",
            "    }",
            "}",
        ],
        "imgs": ["server_log.png"],
    },
    {
        "desc": "客户端解析服务器下发的 message、userlist、newuser、quit 等消息，更新聊天记录与右侧在线用户列表，当前登录用户后标记 *。",
        "code": [
            "void ClientWindow::handleMessage(const QJsonObject &obj)",
            "{",
            "    const QString type = obj.value(\"type\").toString();",
            "    if (type == \"message\") {",
            "        appendChat(obj.value(\"sender\").toString() + \"：\"",
            "                   + obj.value(\"text\").toString());",
            "    } else if (type == \"userlist\") {",
            "        m_userList->clear();",
            "        const QJsonArray arr = obj.value(\"userlist\").toArray();",
            "        for (const auto &v : arr) {",
            "            const QString name = v.toString();",
            "            m_userList->addItem(name == m_username ? name + \"*\" : name);",
            "        }",
            "    } else if (type == \"newuser\") {",
            "        appendChat(\"系统：\" + obj.value(\"username\").toString() + \" 加入了聊天室\");",
            "    } else if (type == \"quit\") {",
            "        appendChat(\"系统：\" + obj.value(\"username\").toString() + \" 离开了聊天室\");",
            "    }",
            "}",
        ],
        "imgs": ["client_chat.png"],
    },
    {
        "desc": "客户端退出或异常断开时，服务器在 disconnected 槽中清理连接、广播 quit 通知并刷新用户列表，保证多端在线人数与列表一致。",
        "code": [
            "// 服务器端：清理断开的客户端并广播退出通知",
            "void ServerWindow::removeClient(QTcpSocket *sock)",
            "{",
            "    const QString name = m_users.value(sock);",
            "    if (!name.isEmpty()) {",
            "        QJsonObject leave;",
            "        leave[\"type\"] = \"quit\";",
            "        leave[\"username\"] = name;",
            "        broadcast(leave, sock);",
            "    }",
            "    m_users.remove(sock);",
            "    refreshUserList();",
            "    appendLog(QString(\"用户 %1 离开聊天室\").arg(name));",
            "}",
            "",
            "void ServerWindow::onDisconnected()",
            "{",
            "    auto *sock = qobject_cast<QTcpSocket *>(sender());",
            "    removeClient(sock);",
            "    sock->deleteLater();",
            "}",
            "",
            "// 客户端：主动退出与断线回到登录页",
            "void ClientWindow::onLogout()",
            "{",
            "    QJsonObject obj; obj[\"type\"] = \"logout\";",
            "    sendJson(obj);",
            "    m_socket->flush();",
            "    m_socket->disconnectFromHost();",
            "    backToLogin();",
            "}",
            "",
            "void ClientWindow::onDisconnected()",
            "{",
            "    appendChat(\"系统：已与服务器断开连接\");",
            "    backToLogin();",
            "}",
        ],
        "imgs": ["server_quit.png", "client_quit.png"],
    },
]

# 找到所有“主要代码及运行结果截图”锚点
anchors = [p for p in cell.paragraphs if p.text.strip() == "主要代码及运行结果截图"]
assert len(anchors) == len(steps), f"anchor count {len(anchors)} != {len(steps)}"

for anchor, step in zip(anchors, steps):
    prev = anchor
    # 说明文字
    np = new_para_after(prev)
    write_line(np, step["desc"])
    prev = np
    # 代码
    for line in step["code"]:
        np = new_para_after(prev)
        write_line(np, line if line else " ", code=True)
        prev = np
    # 截图
    for img in step["imgs"]:
        np = new_para_after(prev)
        np.alignment = 1  # 居中
        run = np.add_run()
        run.add_picture(f"{SHOTS}\\{img}", width=Inches(4.2))
        prev = np

# ---------- AI 辅助过程 / 测试 / 总结 ----------
def fill_after_label(label, text):
    idxs = [i for i, p in enumerate(cell.paragraphs) if p.text.strip() == label]
    if not idxs:
        return
    i = idxs[0]
    target = cell.paragraphs[i + 1]
    write_line(target, text)


fill_after_label("问题：",
    "使用 QTcpServer/QTcpSocket 实现多客户端聊天室时，如何按行分隔接收 JSON 消息，"
    "避免一条 TCP 报文被拆成多次到达导致解析失败；以及客户端异常退出后，"
    "服务器如何清理连接并同步在线用户列表。")
fill_after_label("提示词：",
    "基于 Qt6 编写 TCP 聊天室服务器与客户端：服务器用 QTcpServer 监听 8888 端口，"
    "每个连接用 QTcpSocket 管理；协议为每行一个 JSON 对象；实现登录、广播消息、"
    "在线用户列表推送；客户端主动退出或异常关闭时，服务器移除该用户并向其他人推送退出通知，"
    "给出关键代码，并说明线程承担的任务与跨对象通信方式。")
fill_after_label("AI方案：",
    "服务器在 readyRead 信号中把读到的字节追加到该 socket 的缓存属性，按 '\\n' 切分逐行解析 "
    "QJsonObject；登录时记录昵称并广播 newuser、推送 userlist；message 类型广播给所有在线连接；"
    "disconnected 信号触发 removeClient，广播 quit 并刷新用户列表。客户端用 QTcpSocket 连接，"
    "connected 后发送 login，收到 message/userlist/newuser/quit 分别更新界面。"
    "网络读写均走信号槽与事件循环，界面线程不阻塞等待。")
fill_after_label("并发/运行验证：",
    "启动服务器后同时打开 3 个客户端登录并互相发送消息，三个窗口消息一致、右侧用户列表均为 3 人；"
    "结束其中一个进程后，其余窗口列表人数减一并出现离开提示，服务器日志记录“用户 xx 离开聊天室”，"
    "服务器未崩溃，其余客户端收发正常。")
fill_after_label("发现的问题：",
    "初期直接在 readyRead 中 readAll 后按整包解析，快速连续发送或网络分包时会出现 JSON 解析失败；"
    "另外直接结束客户端进程时若只依赖 logout 消息，连接不会被清理，残留 socket 仍留在用户表中。")
fill_after_label("自己的修改：",
    "为每个 socket 增加按行缓存与换行切分；在 disconnected 槽中统一执行清理，"
    "不依赖客户端是否发送 logout；发送数据后调用 flush 保证及时写出；"
    "中文昵称与消息统一使用 UTF-8 的 QJsonDocument 序列化。")

fill_after_label("测试1：",
    "多客户端同时在线与广播：启动服务器，3 个客户端 wliu、wliu1、wliu2 同时登录并分别发送消息，"
    "三个客户端聊天区均收到全部广播消息，右侧在线列表一致显示 3 人，无重复或遗漏。")
fill_after_label("测试2：",
    "客户端异常退出：直接结束 wliu2 客户端进程模拟异常断开，服务器日志记录其离开，"
    "其余客户端列表更新为 2 人并提示“wliu2 离开了聊天室”，服务器未崩溃，其他客户端收发正常。")
fill_after_label("测试3：",
    "连续发送与断线重连：连续快速输入并发送多条消息，界面未卡死、消息顺序正常；"
    "停止服务器后客户端提示连接错误，重新启动服务器再次登录可正常收发。")

# 实验总结
summary = (
    "出错分析与解决：① JSON 分包/粘包问题，通过按行缓存、换行切分逐行解析解决；"
    "② 异常退出导致残留连接，在 disconnected 槽中统一清理用户表与 socket；"
    "③ 中文昵称/消息乱码，统一使用 UTF-8 的 QJsonDocument 序列化，命令行参数通过 QApplication::arguments() 解码；"
    "④ 界面卡死风险，网络读写均采用信号槽异步方式，不在界面线程阻塞等待。\n"
    "本次实验基于客户机/服务器模型，使用 QTcpServer 与 QTcpSocket 完成了多用户聊天室，"
    "实现登录、消息广播、在线用户列表同步与退出清理；通信数据采用 JSON 结构化传输，"
    "跨对象通信通过 Qt 信号槽与事件循环解耦。AI 生成的 Socket 与 JSON 代码经过三客户端并发、"
    "退出与断线场景实测验证，重点修正了分包解析、异常连接清理和界面响应方面的问题。"
)
fill_after_label("实验总结：", summary)

doc.save(OUT)
print("saved", OUT)

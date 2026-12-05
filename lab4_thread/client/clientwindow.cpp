#include "clientwindow.h"

#include <QTcpSocket>
#include <QStackedWidget>
#include <QLineEdit>
#include <QTextEdit>
#include <QListWidget>
#include <QPushButton>
#include <QLabel>
#include <QGroupBox>
#include <QFormLayout>
#include <QVBoxLayout>
#include <QHBoxLayout>
#include <QMessageBox>
#include <QJsonDocument>
#include <QJsonArray>
#include <QTimer>

static const quint16 SERVER_PORT = 8888;

static const char *APP_STYLE =
    "QMainWindow{background:#f5f8f7;}"
    "QLineEdit{background:#ffffff;border:1px solid #cfd8dc;border-radius:6px;"
    "padding:7px;font-size:14px;color:#2c3e50;}"
    "QLineEdit:focus{border:1px solid #16a085;}"
    "QPushButton{background:#16a085;color:white;border:none;border-radius:6px;"
    "padding:8px 18px;font-size:14px;}"
    "QPushButton:hover{background:#138d75;}"
    "QPushButton:pressed{background:#117a65;}"
    "QGroupBox{background:#ffffff;border:1px solid #d5dedc;border-radius:10px;"
    "margin-top:12px;font-size:14px;color:#2c3e50;}";

ClientWindow::ClientWindow(const QString &ip, const QString &nick,
                           const QString &firstMsg, QWidget *parent)
    : QMainWindow(parent), m_socket(nullptr),
      m_pendingIp(ip), m_pendingFirstMsg(firstMsg)
{
    setWindowTitle("程迪宏的聊天室");
    resize(760, 540);

    m_socket = new QTcpSocket(this);
    connect(m_socket, &QTcpSocket::connected, this, &ClientWindow::onConnected);
    connect(m_socket, &QTcpSocket::disconnected, this, &ClientWindow::onDisconnected);
    connect(m_socket, &QTcpSocket::readyRead, this, &ClientWindow::onReadyRead);
    connect(m_socket, &QAbstractSocket::errorOccurred,
            this, &ClientWindow::onErrorOccurred);

    m_stack = new QStackedWidget(this);
    setCentralWidget(m_stack);

    setupLoginPage();
    setupChatPage();

    setStyleSheet(APP_STYLE);

    // 命令行演示参数：自动填充并登录（不影响正常双击启动流程）
    if (!nick.isEmpty()) {
        if (!m_pendingIp.isEmpty())
            m_ipEdit->setText(m_pendingIp);
        m_nameEdit->setText(nick);
        QTimer::singleShot(300, this, &ClientWindow::onLogin);
    }
}

QLabel *ClientWindow::createBanner()
{
    auto *banner = new QLabel("程迪宏的聊天室（2026124）");
    banner->setFixedHeight(54);
    banner->setAlignment(Qt::AlignCenter);
    banner->setStyleSheet(
        "QLabel{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
        "stop:0 #1abc9c,stop:1 #16a085);color:white;font-size:20px;font-weight:bold;}");
    return banner;
}

void ClientWindow::setupLoginPage()
{
    auto *page = new QWidget;
    auto *v = new QVBoxLayout(page);
    v->setContentsMargins(0, 0, 0, 0);
    v->setSpacing(16);

    v->addWidget(createBanner());
    v->addStretch();

    auto *group = new QGroupBox;
    group->setMaximumWidth(380);
    auto *form = new QFormLayout(group);
    form->setHorizontalSpacing(16);
    form->setVerticalSpacing(14);
    form->setLabelAlignment(Qt::AlignRight);

    m_ipEdit = new QLineEdit("127.0.0.1");
    m_nameEdit = new QLineEdit();
    m_nameEdit->setMaxLength(16);
    form->addRow("服务器IP地址：", m_ipEdit);
    form->addRow("昵称：", m_nameEdit);

    auto *loginBtn = new QPushButton("登录聊天室");
    loginBtn->setCursor(Qt::PointingHandCursor);
    connect(loginBtn, &QPushButton::clicked, this, &ClientWindow::onLogin);
    auto *btnRow = new QHBoxLayout;
    btnRow->addStretch();
    btnRow->addWidget(loginBtn);
    btnRow->addStretch();
    form->addRow(btnRow);

    auto *centerRow = new QHBoxLayout;
    centerRow->addStretch();
    centerRow->addWidget(group);
    centerRow->addStretch();
    v->addLayout(centerRow);

    v->addStretch();
    m_stack->addWidget(page);
}

void ClientWindow::setupChatPage()
{
    auto *page = new QWidget;
    auto *v = new QVBoxLayout(page);
    v->setContentsMargins(16, 0, 16, 16);
    v->setSpacing(12);

    v->addWidget(createBanner());

    auto *h = new QHBoxLayout;
    m_chatEdit = new QTextEdit;
    m_chatEdit->setReadOnly(true);
    m_chatEdit->setStyleSheet(
        "QTextEdit{background:#ffffff;border:1px solid #d5dedc;border-radius:8px;"
        "font-size:14px;color:#2c3e50;}");

    m_userList = new QListWidget;
    m_userList->setFixedWidth(150);
    m_userList->setStyleSheet(
        "QListWidget{background:#ffffff;border:1px solid #d5dedc;border-radius:8px;"
        "font-size:14px;color:#2c3e50;}");

    h->addWidget(m_chatEdit, 1);
    h->addWidget(m_userList);
    v->addLayout(h);

    auto *bottom = new QHBoxLayout;
    m_msgEdit = new QLineEdit;
    m_msgEdit->setPlaceholderText("输入消息内容…");
    auto *sendBtn = new QPushButton("发送");
    sendBtn->setCursor(Qt::PointingHandCursor);
    auto *quitBtn = new QPushButton("退出");
    quitBtn->setCursor(Qt::PointingHandCursor);
    connect(sendBtn, &QPushButton::clicked, this, &ClientWindow::onSend);
    connect(quitBtn, &QPushButton::clicked, this, &ClientWindow::onLogout);
    bottom->addWidget(m_msgEdit);
    bottom->addWidget(sendBtn);
    bottom->addWidget(quitBtn);
    v->addLayout(bottom);

    m_stack->addWidget(page);
}

void ClientWindow::onLogin()
{
    const QString ip = m_ipEdit->text().trimmed();
    m_username = m_nameEdit->text().trimmed();

    if (ip.isEmpty() || m_username.isEmpty()) {
        QMessageBox::warning(this, "提示", "请填写服务器IP地址和昵称");
        return;
    }

    m_socket->abort();
    m_socket->connectToHost(ip, SERVER_PORT);
}

void ClientWindow::onConnected()
{
    QJsonObject obj;
    obj["type"] = "login";
    obj["username"] = m_username;
    sendJson(obj);
    m_stack->setCurrentIndex(1);

    if (!m_pendingFirstMsg.isEmpty()) {
        const QString firstMsg = m_pendingFirstMsg;
        m_pendingFirstMsg.clear();
        QTimer::singleShot(300, this, [this, firstMsg] {
            QJsonObject msg;
            msg["type"] = "message";
            msg["text"] = firstMsg;
            sendJson(msg);
        });
    }
}

void ClientWindow::onSend()
{
    const QString text = m_msgEdit->text().trimmed();
    if (text.isEmpty())
        return;

    QJsonObject obj;
    obj["type"] = "message";
    obj["text"] = text;
    sendJson(obj);
    m_msgEdit->clear();
}

void ClientWindow::onLogout()
{
    QJsonObject obj;
    obj["type"] = "logout";
    sendJson(obj);
    m_socket->flush();
    m_socket->disconnectFromHost();
    backToLogin();
}

void ClientWindow::onReadyRead()
{
    QByteArray buffer = m_socket->property("buffer").toByteArray();
    buffer += m_socket->readAll();

    while (true) {
        int idx = buffer.indexOf('\n');
        if (idx < 0)
            break;

        QByteArray line = buffer.left(idx).trimmed();
        buffer = buffer.mid(idx + 1);
        if (line.isEmpty())
            continue;

        QJsonParseError err;
        QJsonDocument doc = QJsonDocument::fromJson(line, &err);
        if (err.error != QJsonParseError::NoError || !doc.isObject())
            continue;

        handleMessage(doc.object());
    }

    m_socket->setProperty("buffer", buffer);
}

void ClientWindow::handleMessage(const QJsonObject &obj)
{
    const QString type = obj.value("type").toString();

    if (type == "message") {
        const QString sender = obj.value("sender").toString();
        const QString text = obj.value("text").toString();
        appendChat(sender + "：" + text);

    } else if (type == "userlist") {
        m_userList->clear();
        const QJsonArray arr = obj.value("userlist").toArray();
        for (const auto &v : arr) {
            const QString name = v.toString();
            const QString item = (name == m_username) ? name + "*" : name;
            m_userList->addItem(item);
        }

    } else if (type == "newuser") {
        appendChat(QString("系统：%1 加入了聊天室").arg(obj.value("username").toString()));

    } else if (type == "quit") {
        appendChat(QString("系统：%1 离开了聊天室").arg(obj.value("username").toString()));

    } else if (type == "sys") {
        appendChat(obj.value("text").toString());
    }
}

void ClientWindow::onDisconnected()
{
    appendChat("系统：已与服务器断开连接");
    backToLogin();
}

void ClientWindow::onErrorOccurred(QAbstractSocket::SocketError)
{
    QMessageBox::warning(this, "连接错误", m_socket->errorString());
    backToLogin();
}

void ClientWindow::sendJson(const QJsonObject &obj)
{
    QByteArray data = QJsonDocument(obj).toJson(QJsonDocument::Compact);
    data += '\n';
    m_socket->write(data);
    m_socket->flush();
}

void ClientWindow::appendChat(const QString &line)
{
    m_chatEdit->append(line);
}

void ClientWindow::backToLogin()
{
    m_chatEdit->clear();
    m_userList->clear();
    m_msgEdit->clear();
    m_stack->setCurrentIndex(0);
}

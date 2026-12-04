#include "serverwindow.h"

#include <QTcpServer>
#include <QTcpSocket>
#include <QJsonDocument>
#include <QJsonArray>
#include <QVBoxLayout>
#include <QHBoxLayout>
#include <QLabel>

static const quint16 SERVER_PORT = 8888;

static const char *BTN_STYLE =
    "QPushButton{background:#16a085;color:white;border:none;border-radius:6px;"
    "padding:8px 18px;font-size:14px;} "
    "QPushButton:hover{background:#138d75;} "
    "QPushButton:pressed{background:#117a65;}";

ServerWindow::ServerWindow(QWidget *parent)
    : QMainWindow(parent), m_server(nullptr)
{
    setWindowTitle("聊天室服务器");
    resize(720, 520);

    auto *central = new QWidget(this);
    setCentralWidget(central);
    auto *mainLayout = new QVBoxLayout(central);
    mainLayout->setContentsMargins(16, 16, 16, 16);
    mainLayout->setSpacing(10);

    auto *title = new QLabel("服务器日志", this);
    title->setStyleSheet("font-size:15px; font-weight:600; color:#2c3e50;");
    mainLayout->addWidget(title);

    m_logEdit = new QTextEdit(this);
    m_logEdit->setReadOnly(true);
    m_logEdit->setStyleSheet(
        "QTextEdit{background:#ffffff; border:1px solid #d5dedc; border-radius:8px;"
        "font-family:Consolas, monospace; font-size:13px; color:#2c3e50;}");
    mainLayout->addWidget(m_logEdit);

    auto *bottom = new QHBoxLayout();
    bottom->addStretch();
    m_toggleBtn = new QPushButton("启动服务器", this);
    m_toggleBtn->setCursor(Qt::PointingHandCursor);
    m_toggleBtn->setStyleSheet(BTN_STYLE);
    bottom->addWidget(m_toggleBtn);
    mainLayout->addLayout(bottom);

    connect(m_toggleBtn, &QPushButton::clicked, this, &ServerWindow::onToggleServer);

    setStyleSheet("QMainWindow{background:#f5f8f7;}");
}

ServerWindow::~ServerWindow()
{
    if (m_server) {
        for (auto *sock : m_users.keys())
            sock->close();
        m_server->close();
    }
}

void ServerWindow::onToggleServer()
{
    if (!m_server) {
        m_server = new QTcpServer(this);
        connect(m_server, &QTcpServer::newConnection,
                this, &ServerWindow::onNewConnection);

        if (!m_server->listen(QHostAddress::Any, SERVER_PORT)) {
            appendLog("服务器启动失败：" + m_server->errorString());
            delete m_server;
            m_server = nullptr;
            return;
        }
        appendLog(QString("服务器已启动，监听端口 %1").arg(SERVER_PORT));
        m_toggleBtn->setText("停止服务器");
    } else {
        for (auto *sock : m_users.keys())
            sock->close();
        m_server->close();
        m_server->deleteLater();
        m_server = nullptr;
        m_users.clear();
        m_toggleBtn->setText("启动服务器");
        appendLog("服务器已停止");
    }
}

void ServerWindow::onNewConnection()
{
    while (m_server->hasPendingConnections()) {
        QTcpSocket *sock = m_server->nextPendingConnection();
        m_users.insert(sock, "");

        connect(sock, &QTcpSocket::readyRead, this, &ServerWindow::onReadyRead);
        connect(sock, &QTcpSocket::disconnected, this, &ServerWindow::onDisconnected);

        appendLog(QString("新的用户连接上了：%1:%2")
                      .arg(sock->peerAddress().toString())
                      .arg(sock->peerPort()));
    }
}

void ServerWindow::onReadyRead()
{
    auto *sock = qobject_cast<QTcpSocket *>(sender());
    if (!sock)
        return;

    QByteArray buffer = sock->property("buffer").toByteArray();
    buffer += sock->readAll();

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
        if (err.error != QJsonParseError::NoError || !doc.isObject()) {
            appendLog("JSON 解析失败：" + err.errorString());
            continue;
        }

        QJsonObject obj = doc.object();
        appendLog("JSON received\n"
                  + QString::fromUtf8(QJsonDocument(obj).toJson(QJsonDocument::Indented)));
        handleMessage(sock, obj);
    }

    sock->setProperty("buffer", buffer);
}

void ServerWindow::handleMessage(QTcpSocket *sock, const QJsonObject &obj)
{
    const QString type = obj.value("type").toString();

    if (type == "login") {
        QString name = obj.value("username").toString().trimmed();
        if (name.isEmpty())
            name = QString("user%1").arg(sock->peerPort());
        m_users[sock] = name;
        appendLog(QString("用户 %1 登录").arg(name));

        QJsonObject join;
        join["type"] = "newuser";
        join["username"] = name;
        broadcast(join, sock);
        refreshUserList();

    } else if (type == "message") {
        const QString sender = m_users.value(sock, "unknown");
        const QString text = obj.value("text").toString();

        appendLog("broadcast received");

        QJsonObject msg;
        msg["type"] = "message";
        msg["sender"] = sender;
        msg["text"] = text;
        broadcast(msg);

        appendLog("Sending to all - "
                  + QString::fromUtf8(QJsonDocument(msg).toJson(QJsonDocument::Compact)).trimmed());

    } else if (type == "logout") {
        removeClient(sock);
    }
}

void ServerWindow::onDisconnected()
{
    auto *sock = qobject_cast<QTcpSocket *>(sender());
    if (!sock)
        return;

    removeClient(sock);
    sock->deleteLater();
}

void ServerWindow::broadcast(const QJsonObject &obj, QTcpSocket *exclude)
{
    for (auto *sock : m_users.keys()) {
        if (exclude && sock == exclude)
            continue;
        sendTo(sock, obj);
    }
}

void ServerWindow::sendTo(QTcpSocket *sock, const QJsonObject &obj)
{
    QByteArray data = QJsonDocument(obj).toJson(QJsonDocument::Compact);
    data += '\n';
    sock->write(data);
    sock->flush();
}

QStringList ServerWindow::userList() const
{
    return m_users.values();
}

void ServerWindow::refreshUserList()
{
    QJsonObject ul;
    ul["type"] = "userlist";
    QJsonArray arr;
    for (const QString &name : m_users.values())
        arr.append(name);
    ul["userlist"] = arr;
    broadcast(ul);
}

void ServerWindow::removeClient(QTcpSocket *sock)
{
    const QString name = m_users.value(sock);
    if (!name.isEmpty()) {
        QJsonObject leave;
        leave["type"] = "quit";
        leave["username"] = name;
        broadcast(leave, sock);
    }
    m_users.remove(sock);
    refreshUserList();
    if (!name.isEmpty())
        appendLog(QString("用户 %1 离开聊天室").arg(name));
}

void ServerWindow::appendLog(const QString &line)
{
    m_logEdit->append(line);
}

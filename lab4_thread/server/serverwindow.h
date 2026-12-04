#ifndef SERVERWINDOW_H
#define SERVERWINDOW_H

#include <QMainWindow>
#include <QHash>
#include <QPushButton>
#include <QTextEdit>
#include <QJsonObject>

class QTcpServer;
class QTcpSocket;

class ServerWindow : public QMainWindow
{
    Q_OBJECT
public:
    explicit ServerWindow(QWidget *parent = nullptr);
    ~ServerWindow() override;

private slots:
    void onToggleServer();          // 启动 / 停止服务器
    void onNewConnection();          // 有新客户端接入
    void onReadyRead();              // 读取客户端发来的数据
    void onDisconnected();           // 客户端断开连接

private:
    QTcpServer *m_server;
    QHash<QTcpSocket *, QString> m_users;   // 在线客户端 -> 昵称

    void broadcast(const QJsonObject &obj, QTcpSocket *exclude = nullptr);
    void sendTo(QTcpSocket *sock, const QJsonObject &obj);
    QStringList userList() const;
    void refreshUserList();
    void removeClient(QTcpSocket *sock);
    void appendLog(const QString &line);
    void handleMessage(QTcpSocket *sock, const QJsonObject &obj);

    QPushButton *m_toggleBtn;
    QTextEdit   *m_logEdit;
};

#endif // SERVERWINDOW_H

#ifndef CLIENTWINDOW_H
#define CLIENTWINDOW_H

#include <QMainWindow>
#include <QJsonObject>
#include <QAbstractSocket>
#include <QString>

class QTcpSocket;
class QStackedWidget;
class QLineEdit;
class QTextEdit;
class QListWidget;
class QPushButton;
class QLabel;

class ClientWindow : public QMainWindow
{
    Q_OBJECT
public:
    explicit ClientWindow(const QString &ip = QString(),
                          const QString &nick = QString(),
                          const QString &firstMsg = QString(),
                          QWidget *parent = nullptr);

private slots:
    void onLogin();                 // 点击“登录聊天室”
    void onSend();                  // 点击“发送”
    void onLogout();                 // 点击“退出”
    void onConnected();             // 与服务器连接成功
    void onDisconnected();          // 与服务器断开
    void onReadyRead();             // 读取服务器数据
    void onErrorOccurred(QAbstractSocket::SocketError err);

private:
    QTcpSocket *m_socket;
    QString m_username;

    QString m_pendingIp;
    QString m_pendingFirstMsg;

    QStackedWidget *m_stack;
    QLineEdit  *m_ipEdit;
    QLineEdit  *m_nameEdit;
    QTextEdit  *m_chatEdit;
    QListWidget *m_userList;
    QLineEdit  *m_msgEdit;

    void setupLoginPage();
    void setupChatPage();
    QLabel *createBanner();
    void appendChat(const QString &line);
    void sendJson(const QJsonObject &obj);
    void handleMessage(const QJsonObject &obj);
    void backToLogin();
};

#endif // CLIENTWINDOW_H

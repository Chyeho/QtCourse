#include <QApplication>
#include "clientwindow.h"

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);

    // 可选命令行参数：chatclient.exe [服务器IP] [昵称] [首发消息]
    // 不传参数时进入正常登录界面流程。
    const QStringList args = app.arguments();
    const QString ip = args.size() > 1 ? args[1] : QString();
    const QString nick = args.size() > 2 ? args[2] : QString();
    const QString firstMsg = args.size() > 3 ? args[3] : QString();

    ClientWindow w(ip, nick, firstMsg);
    w.show();

    return app.exec();
}

import os
import sys

from PySide6.QtCore import QUrl
from PySide6.QtGui import QFont, QFontDatabase, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

import Libs.General
from Libs.ThemeManager import theme_manager
from Libs.UI import ToolRunner, ui
from Tools.UI import registry_data

TITLE = "Silly Tools :3"


def load_fonts():
    font_paths = [
        "Fonts/determination-mono-web-font/DeterminationSansWebRegular-369X.ttf",
        "Fonts/Press_Start_2P/PressStart2P-Regular.ttf",
    ]
    for path in font_paths:
        QFontDatabase.addApplicationFont(Libs.General.resource_path(path))

    QGuiApplication.setFont(QFont("Determination Sans Web", 12))


def main():
    QQuickStyle.setStyle("Basic")

    app = QGuiApplication(sys.argv)
    app.setApplicationName(TITLE)
    app.setOrganizationName("SillyTools")

    icon_name = "Assets/icon.ico" if os.name == "nt" else "Assets/icon.png"
    app.setWindowIcon(QIcon(Libs.General.resource_path(icon_name)))

    load_fonts()

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("registry", registry_data())
    engine.rootContext().setContextProperty("ui", ui)
    tool_runner = ToolRunner(ui, engine)
    engine.rootContext().setContextProperty("toolRunner", tool_runner)
    engine.rootContext().setContextProperty("themeBridge", theme_manager)
    engine.rootContext().setContextProperty("titleFont", "Press Start 2P")
    engine.rootContext().setContextProperty("bodyFont", "Determination Sans Web")

    qml_file = Libs.General.resource_path("qml/main.qml")
    engine.load(QUrl.fromLocalFile(qml_file))

    if not engine.rootObjects():
        return 1

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

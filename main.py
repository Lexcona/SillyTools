import json
import os
import random
import sys

from PySide6.QtCore import QUrl
from PySide6.QtGui import QFont, QFontDatabase, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

import Libs.General
from Libs.ConfigManager import config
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


DEFAULT_STARTUP = {
    "enabled": True,
    "gif": "Assets/images/boykisser.gif",
    "sound": "Assets/sounds/boykisser/boykisser-1.ogg",
    "soundDelayMs": 400,
    "animation": "spinFade",  # "fade" or "spinFade"
    "introMs": 700,
    "holdMs": 1200,
    "outroMs": 700,
    "spinDegrees": 360,
    "closeOnClick": True,
}


def _normalize_startup(entry: dict) -> dict:
    merged = DEFAULT_STARTUP.copy()
    if isinstance(entry, dict):
        merged.update(entry)
    return merged


def load_startup_config(path: str = "startup.json") -> dict:
    """Load a startup animation config from startup.json.

    Supported formats:
    - A list of startup entries: [ {...}, {...} ]
    - An object with an "items" list: { "pick": "random"|"first", "items": [ ... ] }
    - A single startup entry object: { "gif": "...", ... }

    For lists, an enabled entry is selected ("random" by default).
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return DEFAULT_STARTUP.copy()
    except Exception as error:
        print(f"Failed to load {path}: {error}")
        return DEFAULT_STARTUP.copy()

    pick = "random"
    items = None

    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        if isinstance(data.get("items"), list):
            items = data["items"]
            pick = str(data.get("pick", "random")).lower()
        else:
            return _normalize_startup(data)

    if not isinstance(items, list):
        return DEFAULT_STARTUP.copy()

    enabled = [entry for entry in items if isinstance(entry, dict) and entry.get("enabled", True)]
    if not enabled:
        return {"enabled": False}

    if pick == "first":
        chosen = enabled[0]
    else:
        chosen = random.choice(enabled)

    return _normalize_startup(chosen)


def main():
    QQuickStyle.setStyle("Basic")

    app = QGuiApplication(sys.argv)
    app.setApplicationName(TITLE)
    app.setOrganizationName("SillyTools")

    icon_name = "Assets/icon.ico" if os.name == "nt" else "Assets/icon.png"
    app.setWindowIcon(QIcon(Libs.General.resource_path(icon_name)))

    load_fonts()

    startup_path = "startup.json"
    if os.path.exists(startup_path):
        startup_config = load_startup_config(startup_path)
    else:
        # Backward-compatible fallback: allow legacy settings.json startup keys.
        startup_config = {
            "enabled": config.read("startup/enabled", DEFAULT_STARTUP["enabled"]),
            "gif": config.read("startup/gif", DEFAULT_STARTUP["gif"]),
            "sound": config.read("startup/sound", DEFAULT_STARTUP["sound"]),
            "soundDelayMs": config.read("startup/soundDelayMs", DEFAULT_STARTUP["soundDelayMs"]),
            "animation": config.read("startup/animation", DEFAULT_STARTUP["animation"]),
            "introMs": config.read("startup/introMs", DEFAULT_STARTUP["introMs"]),
            "holdMs": config.read("startup/holdMs", DEFAULT_STARTUP["holdMs"]),
            "outroMs": config.read("startup/outroMs", DEFAULT_STARTUP["outroMs"]),
            "spinDegrees": config.read("startup/spinDegrees", DEFAULT_STARTUP["spinDegrees"]),
            "closeOnClick": config.read("startup/closeOnClick", DEFAULT_STARTUP["closeOnClick"]),
        }

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("registry", registry_data())
    engine.rootContext().setContextProperty("ui", ui)
    tool_runner = ToolRunner(ui, engine)
    engine.rootContext().setContextProperty("toolRunner", tool_runner)
    engine.rootContext().setContextProperty("themeBridge", theme_manager)
    engine.rootContext().setContextProperty("titleFont", "Press Start 2P")
    engine.rootContext().setContextProperty("bodyFont", "Determination Sans Web")
    engine.rootContext().setContextProperty("startupConfig", startup_config)

    qml_file = Libs.General.resource_path("qml/main.qml")
    engine.load(QUrl.fromLocalFile(qml_file))

    if not engine.rootObjects():
        return 1

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

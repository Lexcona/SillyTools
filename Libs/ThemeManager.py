from PySide6.QtCore import Property, QObject, Signal, Slot

import themes
from Libs.ConfigManager import config


def _to_hex(rgba) -> str:
    return "#{:02x}{:02x}{:02x}".format(rgba[0], rgba[1], rgba[2])


def _palette_colors(palette) -> dict:
    colors = {}
    for name in dir(palette):
        if name.startswith("_"):
            continue
        value = getattr(palette, name)
        if isinstance(value, (list, tuple)) and len(value) >= 3:
            colors[name.lower()] = _to_hex(value)
    return colors


class ThemeBridge(QObject):
    themeChanged = Signal()
    colorsChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        default_name = next(iter(themes.theme_dict))
        name = config.read("theme", default_name)
        if name not in themes.theme_dict:
            name = default_name

        self._name = name
        themes.current_theme = themes.theme_dict[name]
        self._colors = _palette_colors(themes.current_theme["pallet"])

    # ------------------------------------------------------------------ theme
    @Property(str, notify=themeChanged)
    def currentTheme(self) -> str:
        return self._name

    @Property("QStringList", constant=True)
    def themeNames(self) -> list:
        return list(themes.theme_dict.keys())

    @Property("QVariantMap", notify=colorsChanged)
    def colors(self) -> dict:
        return self._colors

    @Slot(str)
    def setTheme(self, name: str):
        if name not in themes.theme_dict:
            return

        self._name = name
        themes.current_theme = themes.theme_dict[name]
        self._colors = _palette_colors(themes.current_theme["pallet"])
        config.write("theme", name)

        self.themeChanged.emit()
        self.colorsChanged.emit()

    @Slot(str, result=str)
    def color(self, name: str) -> str:
        colors = self._colors
        return colors.get((name or "").lower(), colors.get("text", "#cdd6f4"))


theme_manager = ThemeBridge()

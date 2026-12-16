"""Catppuccin theme data shared by the backends and the QML front-end."""

import ColorPallets.Catpuccin
from ColorPallets.Catpuccin import Frappe, Latte, Macchiato, Mocha

from Libs.UI import ui
from Vars.General import console, default_error_result_text, default_result_text

theme_dict = {
    "Catpuccin Mocca": {
        "pallet": ColorPallets.Catpuccin.Mocha
    },
    "Catpuccin Macchiato": {
        "pallet": ColorPallets.Catpuccin.Macchiato
    },
    "Catpuccin Frappe": {
        "pallet": ColorPallets.Catpuccin.Frappe
    },
    "Catpuccin Latte": {
        "pallet": ColorPallets.Catpuccin.Latte
    },
}

current_theme = theme_dict[next(iter(theme_dict))]


def set_colored_result(tag: str, text: str, color_name: str = "Mauve"):
    """Show a result in a tool card and mirror it to the console."""
    if not tag:
        return

    try:
        if text != default_result_text:
            console.print(text, style=color_name.lower())
    except Exception:
        print(text)

    ui.set_result(tag, text, color_name)


def set_image_result(tag: str, source: str, color_name: str = "Mauve"):
    """Show an image (local path or URL) in an image result."""
    if not tag:
        return

    ui.set_result(tag, "" if source is None else str(source), color_name)


__all__ = [
    "Frappe",
    "Latte",
    "Macchiato",
    "Mocha",
    "current_theme",
    "default_error_result_text",
    "default_result_text",
    "set_colored_result",
    "set_image_result",
    "theme_dict",
]

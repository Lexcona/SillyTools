import json

import ColorPallets.Catpuccin.Mocha
import Libs.General

import themes
from Libs.UI import ui

def json_formater():
    result_text = "random.json_formater_result_text"

    json_data = ui.get_value("random.json_formater_json_input").strip()

    if not json_data:
        themes.set_colored_result(result_text, "you kinda forgot the json data...", "Red")
        return

    try:
        data = json.loads(json_data)
    except Exception:
        themes.set_colored_result(result_text, f"{json_data}\nno real json :(", "Red")
        return

    themes.set_colored_result(result_text, json.dumps(data, indent=4), "Mauve")


def all_tools():
    from Tools.UI import registry_data

    long_bar = "---------------------------------\n"

    info_text = "Silly Tools toolset:\n\n"
    info_text += long_bar
    for category in registry_data():
        info_text += f"{category['name']}:\n"
        for tool in category["tools"]:
            info_text += f" - {tool['name']}\n"
        info_text += long_bar

    themes.set_colored_result("random.all_tools", info_text, "Mauve")

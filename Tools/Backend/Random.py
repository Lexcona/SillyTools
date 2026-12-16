import json

import ColorPallets.Catpuccin.Mocha
import Libs.General

import themes
from Libs.UI import ui
from Libs.Wrappers import StegCloak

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


def stegcloak_hide():
    result_text = "random.stegcloak_result_text"

    message = ui.get_value("random.stegcloak_message_input")
    password = ui.get_value("random.stegcloak_password_input")
    cover = ui.get_value("random.stegcloak_cover_input")

    if not message.strip():
        themes.set_colored_result(result_text, "you kinda forgot the message...", "Red")
        return

    if not password:
        themes.set_colored_result(result_text, "you kinda forgot the password...", "Red")
        return

    if not cover.strip():
        themes.set_colored_result(result_text, "you kinda forgot the cover text...", "Red")
        return

    try:
        hidden = StegCloak.StegCloak(True, False).hide(message, password, cover)
    except Exception as error:
        themes.set_colored_result(result_text, str(error), "Red")
        return

    themes.set_colored_result(result_text, hidden, "Mauve")


def stegcloak_reveal():
    result_text = "random.stegcloak_result_text"

    hidden = ui.get_value("random.stegcloak_message_input")
    password = ui.get_value("random.stegcloak_password_input")

    if not hidden.strip():
        themes.set_colored_result(result_text, "you kinda forgot the hidden text...", "Red")
        return

    if not password:
        themes.set_colored_result(result_text, "you kinda forgot the password...", "Red")
        return

    try:
        message = StegCloak.StegCloak(True, False).reveal(hidden, password)
    except Exception as error:
        themes.set_colored_result(result_text, str(error), "Red")
        return

    themes.set_colored_result(result_text, message, "Mauve")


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

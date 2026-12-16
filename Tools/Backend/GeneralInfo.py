import requests

import themes
from Libs.UI import ui
from Libs.Wrappers import Mojang

def minecraft_lookup():
    result_text = "generalInfo.minecraft_lookup_result_text"
    result_image = "generalInfo.minecraft_lookup_skin_image"

    username = ui.get_value("generalInfo.minecraft_lookup_username_input").strip()

    if not username:
        themes.set_image_result(result_image, "")
        themes.set_colored_result(result_text, "you kinda forgot the username...", "Red")
        return

    themes.set_colored_result(result_text, "getting user...", "Mauve")
    themes.set_image_result(result_image, "")
    user_data = Mojang.get_skin_data(username)

    if user_data == "Not Found":
        themes.set_colored_result(result_text, "user no found :(", "Red")
        return

    textures = user_data["textures"]["textures"]
    skin_url = textures.get("SKIN", {}).get("url", "")
    cape_url = textures.get("CAPE", {}).get("url", "not found")

    info_text = "found things :3\n\n"

    info_text += f"username: {user_data['name']}\n"
    info_text += f"id: {user_data['id']}\n"
    info_text += f"skin: {skin_url or 'not found'}\n"
    info_text += f"cape: {cape_url}\n"

    if skin_url:
        themes.set_image_result(result_image, f"https://skinrender.dev/render/{user_data['id']}/body", "Mauve")
    themes.set_colored_result(result_text, info_text, "Mauve")
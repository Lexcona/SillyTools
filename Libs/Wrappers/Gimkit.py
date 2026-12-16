import requests

from bs4 import BeautifulSoup

from Libs import Networking
from Libs.Wrappers import StegCloak

GIMKIT_CLIENT_PASSWORD = "BSKA"
GIMKIT_CLIENT_COVER = "Gimkit Web Client V3.1"


def get_jid():
    res = requests.get("https://www.gimkit.com/join", headers={"User-Agent": Networking.get_user_agent()})
    res.raise_for_status()

    soup = BeautifulSoup(res.content, "html.parser")
    jid_tag = soup.find("meta", {"property": "int:jid"})

    if jid_tag:
        return jid_tag.attrs["content"]

    return None


def get_client_type():
    jid = get_jid()
    if not jid:
        raise ValueError("Could not get Gimkit jid")

    jid = jid[::-1]
    return StegCloak.StegCloak(True, False).hide(
        jid,
        GIMKIT_CLIENT_PASSWORD,
        GIMKIT_CLIENT_COVER,
    )


def check_game(code:int):
    headers = {
        'User-Agent': Networking.get_user_agent(),
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Content-Type': 'application/json',
        'Origin': 'https://www.gimkit.com',
        'Connection': 'keep-alive',
        'Referer': 'https://www.gimkit.com/join',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'Priority': 'u=0',
        'Pragma': 'no-cache',
        'Cache-Control': 'no-cache',
    }

    data = {
        'code': code,
    }

    res = requests.post('https://www.gimkit.com/api/matchmaker/find-info-from-code', headers=headers, json=data)
    res.raise_for_status()

    if res.json()["code"] == 404:
        return False

    return res.json()

def get_server_data(room_id:str, name:str):
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:160.0) Gecko/20100101 Firefox/160.0',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Content-Type': 'application/json',
        'Origin': 'https://www.gimkit.com',
        'Connection': 'keep-alive',
        'Referer': 'https://www.gimkit.com/join',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'Priority': 'u=0',
        'Pragma': 'no-cache',
        'Cache-Control': 'no-cache',
    }

    json_data = {
        'roomId': room_id,
        'name': name,
        'clientType': get_client_type(),
    }

    res = requests.post('https://www.gimkit.com/api/matchmaker/join', headers=headers, json=json_data)
    res.raise_for_status()


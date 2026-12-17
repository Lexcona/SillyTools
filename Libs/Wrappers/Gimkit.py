from __future__ import annotations

import email.utils
import random
import ssl
import struct
import threading
import time
import urllib.parse
from datetime import datetime, timezone

import requests
import socks
import websocket
from bs4 import BeautifulSoup

from Libs import Networking
from Libs.Wrappers import StegCloak

GIMKIT_CLIENT_PASSWORD = "BSKA"
GIMKIT_CLIENT_COVER = "Gimkit Web Client V3.1"

GIMKIT_JOIN_URL = "https://www.gimkit.com/join"
GIMKIT_INFO_URL = "https://www.gimkit.com/api/matchmaker/find-info-from-code"
GIMKIT_MATCHMAKER_JOIN_URL = "https://www.gimkit.com/api/matchmaker/join"

DEFAULT_HEADERS = {
    "User-Agent": Networking.get_user_agent(),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Content-Type": "application/json",
    "Origin": "https://www.gimkit.com",
    "Connection": "keep-alive",
    "Referer": "https://www.gimkit.com/join",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "Priority": "u=0",
    "Pragma": "no-cache",
    "Cache-Control": "no-cache",
}


class GimkitRateLimitError(RuntimeError):
    """Raised when Gimkit responds with HTTP 429 Too Many Requests."""

    def __init__(
        self,
        message: str = "Gimkit rate limit reached",
        retry_after: float | None = None,
        status_code: int = 429,
    ):
        super().__init__(message)
        self.retry_after = retry_after
        self.status_code = status_code


def _parse_retry_after(value):
    if value is None:
        return None

    value = str(value).strip()
    if not value:
        return None

    try:
        return max(0.0, float(value))
    except ValueError:
        pass

    try:
        retry_at = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        return None

    if retry_at is None:
        return None
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=timezone.utc)
    return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())


def _retry_after_from_headers(headers):
    if not headers:
        return None

    try:
        for key, value in headers.items():
            if str(key).lower() == "retry-after":
                return _parse_retry_after(value)
    except Exception:
        pass

    try:
        return _parse_retry_after(headers.get("Retry-After"))
    except Exception:
        return None


def _raise_if_rate_limited(response, context: str = "Gimkit request"):
    if getattr(response, "status_code", None) == 429:
        retry_after = _retry_after_from_headers(
            getattr(response, "headers", None)
        )
        raise GimkitRateLimitError(
            f"{context} is rate limited",
            retry_after=retry_after,
        )


def _resolve_proxies(proxies: dict | None = None):
    if proxies is None:
        return Networking.get_proxies()
    return proxies


def _default_proxy_port(scheme: str) -> int:
    if scheme.startswith("socks"):
        return 1080
    if scheme == "https":
        return 443
    return 80


def _parse_proxy_url(proxy_url):
    if not proxy_url:
        return None

    proxy_url = str(proxy_url).strip()
    if not proxy_url:
        return None

    if "://" not in proxy_url:
        proxy_url = "http://" + proxy_url

    parsed = urllib.parse.urlparse(proxy_url)
    host = parsed.hostname
    if not host:
        return None

    scheme = (parsed.scheme or "http").lower()
    try:
        port = parsed.port or _default_proxy_port(scheme)
    except ValueError:
        return None

    username = (
        urllib.parse.unquote(parsed.username)
        if parsed.username is not None
        else None
    )
    password = (
        urllib.parse.unquote(parsed.password)
        if parsed.password is not None
        else None
    )

    return {
        "scheme": scheme,
        "host": host,
        "port": port,
        "username": username,
        "password": password,
    }


def _proxy_for_url(proxies, url: str):
    if not proxies:
        return None

    scheme = urllib.parse.urlparse(url).scheme.lower()
    if scheme in ("https", "wss"):
        keys = ("https", "wss", "http", "ws", "socks5h", "socks5")
    else:
        keys = ("http", "ws", "https", "wss", "socks5h", "socks5")

    for key in keys:
        proxy = proxies.get(key)
        if proxy:
            return proxy

    for proxy in proxies.values():
        if proxy:
            return proxy

    return None


def _create_socks_socket(ws_url: str, proxy: dict, timeout: float = 15):
    parsed = urllib.parse.urlparse(ws_url)
    host = parsed.hostname
    if not host:
        raise ValueError(f"Invalid websocket url: {ws_url}")

    secure = parsed.scheme.lower() == "wss"
    port = parsed.port or (443 if secure else 80)

    scheme = proxy["scheme"]
    proxy_type = socks.SOCKS4 if scheme.startswith("socks4") else socks.SOCKS5
    rdns = scheme in ("socks4a", "socks5h")

    sock = socks.socksocket()
    sock.settimeout(timeout)
    sock.set_proxy(
        proxy_type=proxy_type,
        addr=proxy["host"],
        port=proxy["port"],
        rdns=rdns,
        username=proxy["username"],
        password=proxy["password"],
    )

    try:
        sock.connect((host, port))
        if secure:
            context = ssl.create_default_context()
            sock = context.wrap_socket(sock, server_hostname=host)
            sock.settimeout(timeout)
    except Exception:
        sock.close()
        raise

    return sock


def _create_websocket(ws_url: str, proxies: dict | None = None):
    options = {
        "timeout": 15,
        "enable_multithread": True,
        "origin": "https://www.gimkit.com",
    }

    proxy = _parse_proxy_url(_proxy_for_url(proxies, ws_url))
    if proxy:
        if proxy["scheme"].startswith("socks"):
            options["socket"] = _create_socks_socket(
                ws_url, proxy, timeout=options["timeout"]
            )
        else:
            options["http_proxy_host"] = proxy["host"]
            options["http_proxy_port"] = proxy["port"]
            options["proxy_type"] = "http"
            if proxy["username"] is not None:
                options["http_proxy_auth"] = (
                    proxy["username"],
                    proxy["password"] or "",
                )

    try:
        return websocket.create_connection(ws_url, **options)
    except websocket.WebSocketBadStatusException as error:
        if getattr(error, "status_code", None) == 429:
            retry_after = _retry_after_from_headers(
                getattr(error, "resp_headers", None)
            )
            raise GimkitRateLimitError(
                "Gimkit websocket connection is rate limited",
                retry_after=retry_after,
            ) from error
        raise


def get_jid_from_html(html: str):
    soup = BeautifulSoup(html, "html.parser")
    jid_tag = soup.find("meta", {"property": "int:jid"})
    return jid_tag.attrs["content"] if jid_tag else None


def get_jid(
    session: requests.Session | None = None,
    proxies: dict | None = None,
):
    client = session or requests
    proxies = _resolve_proxies(proxies)
    res = client.get(
        GIMKIT_JOIN_URL,
        headers={"User-Agent": Networking.get_user_agent()},
        proxies=proxies,
    )
    _raise_if_rate_limited(res, "Gimkit join page")
    res.raise_for_status()
    return get_jid_from_html(res.text)


def get_client_type(
    jid: str | None = None,
    session: requests.Session | None = None,
    proxies: dict | None = None,
):
    if jid is None:
        jid = get_jid(session=session, proxies=proxies)
    if not jid:
        raise ValueError("Could not get Gimkit jid")

    jid = jid[::-1]
    return StegCloak.StegCloak(True, False).hide(
        jid,
        GIMKIT_CLIENT_PASSWORD,
        GIMKIT_CLIENT_COVER,
    )


def check_game(
    code: int | str,
    session: requests.Session | None = None,
    proxies: dict | None = None,
):
    client = session or requests
    proxies = _resolve_proxies(proxies)
    res = client.post(
        GIMKIT_INFO_URL,
        headers=DEFAULT_HEADERS,
        json={"code": code},
        proxies=proxies,
    )
    _raise_if_rate_limited(res, "Gimkit game lookup")

    data = res.json()
    if isinstance(data, dict) and data.get("code") == 404:
        return False
    if isinstance(data, dict) and data.get("code") == 429:
        retry_after = _retry_after_from_headers(getattr(res, "headers", None))
        raise GimkitRateLimitError(
            "Gimkit game lookup is rate limited",
            retry_after=retry_after,
        )

    res.raise_for_status()
    return data


def get_server_data(
    room_id: str,
    name: str,
    session: requests.Session | None = None,
    client_type: str | None = None,
    proxies: dict | None = None,
):
    client = session or requests
    proxies = _resolve_proxies(proxies)
    if client_type is None:
        client_type = get_client_type(session=session, proxies=proxies)

    res = client.post(
        GIMKIT_MATCHMAKER_JOIN_URL,
        headers=DEFAULT_HEADERS,
        json={
            "roomId": room_id,
            "name": name,
            "clientType": client_type,
        },
        proxies=proxies,
    )
    _raise_if_rate_limited(res, "Gimkit matchmaker join")
    res.raise_for_status()
    return res.json()


def _write_msgpack(value, output: bytearray):
    if isinstance(value, str):
        data = value.encode("utf-8")
        length = len(data)
        if length < 32:
            output.append(0xA0 | length)
        elif length < 256:
            output.extend((0xD9, length))
        elif length < 65536:
            output.extend((0xDA, (length >> 8) & 0xFF, length & 0xFF))
        elif length < 4294967296:
            output.extend(
                (
                    0xDB,
                    (length >> 24) & 0xFF,
                    (length >> 16) & 0xFF,
                    (length >> 8) & 0xFF,
                    length & 0xFF,
                )
            )
        else:
            raise ValueError("String too long")
        output.extend(data)
        return

    if value is None:
        output.append(0xC0)
        return

    if isinstance(value, bool):
        output.append(0xC3 if value else 0xC2)
        return

    if isinstance(value, int):
        if value >= 0:
            if value < 128:
                output.append(value)
            elif value < 256:
                output.extend((0xCC, value))
            elif value < 65536:
                output.extend((0xCD, value >> 8, value & 0xFF))
            elif value < 4294967296:
                output.extend(
                    (
                        0xCE,
                        (value >> 24) & 0xFF,
                        (value >> 16) & 0xFF,
                        (value >> 8) & 0xFF,
                        value & 0xFF,
                    )
                )
            else:
                output.append(0xCF)
                output.extend(value.to_bytes(8, "big"))
        else:
            if value >= -32:
                output.append(value & 0xFF)
            elif value >= -128:
                output.extend((0xD0, value & 0xFF))
            elif value >= -32768:
                output.extend((0xD1, (value >> 8) & 0xFF, value & 0xFF))
            elif value >= -2147483648:
                output.extend(
                    (
                        0xD2,
                        (value >> 24) & 0xFF,
                        (value >> 16) & 0xFF,
                        (value >> 8) & 0xFF,
                        value & 0xFF,
                    )
                )
            else:
                output.append(0xD3)
                output.extend(value.to_bytes(8, "big", signed=True))
        return

    if isinstance(value, float):
        if value.is_integer():
            _write_msgpack(int(value), output)
        else:
            output.append(0xCB)
            output.extend(struct.pack(">d", value))
        return

    if isinstance(value, (list, tuple)):
        length = len(value)
        if length < 16:
            output.append(0x90 | length)
        elif length < 65536:
            output.extend((0xDC, length >> 8, length & 0xFF))
        elif length < 4294967296:
            output.extend(
                (
                    0xDD,
                    (length >> 24) & 0xFF,
                    (length >> 16) & 0xFF,
                    (length >> 8) & 0xFF,
                    length & 0xFF,
                )
            )
        else:
            raise ValueError("Array too large")

        for item in value:
            _write_msgpack(item, output)
        return

    if isinstance(value, dict):
        length = len(value)
        if length < 16:
            output.append(0x80 | length)
        elif length < 65536:
            output.extend((0xDE, length >> 8, length & 0xFF))
        elif length < 4294967296:
            output.extend(
                (
                    0xDF,
                    (length >> 24) & 0xFF,
                    (length >> 16) & 0xFF,
                    (length >> 8) & 0xFF,
                    length & 0xFF,
                )
            )
        else:
            raise ValueError("Object too large")

        for key, item in value.items():
            _write_msgpack(key, output)
            _write_msgpack(item, output)
        return

    raise TypeError(f"Could not encode {type(value)!r}")


def encode_blueboat(payload) -> bytes:
    output = bytearray((4,))
    _write_msgpack(payload, output)
    return bytes(output)


def encode_blueboat_join(room_id: str, intent: str | int) -> bytes:
    return encode_blueboat(
        {
            "type": 2,
            "data": [
                "blueboat_JOIN_ROOM",
                {
                    "roomId": room_id,
                    "options": {"intent": intent},
                },
            ],
            "options": {"compress": True},
            "nsp": "/",
        }
    )


def _websocket_url(server_url: str) -> str:
    if server_url.startswith("wss://") or server_url.startswith("ws://"):
        return server_url
    if server_url.startswith("https://"):
        return "wss://" + server_url[len("https://") :]
    if server_url.startswith("http://"):
        return "ws://" + server_url[len("http://") :]
    return server_url


def _random_bot_name() -> str:
    # Similar length to Math.random().toString(36).substring(7)
    alphabet = "abcdefghijklmnopqrstuvwxyz0123456789"
    return "".join(random.choice(alphabet) for _ in range(6))


class GimkitBot:
    def __init__(
        self,
        ws: websocket.WebSocket,
        name: str,
        room_code: str,
        source: str = "",
    ):
        self.ws = ws
        self.name = name
        self.room_code = room_code
        self.source = source
        self.first_message = None
        self.error = None
        self._stop_event = threading.Event()
        self._heartbeat_thread = None
        self._message_thread = None

    def send(self, data):
        if isinstance(data, (bytes, bytearray)):
            return self.ws.send(
                bytes(data),
                opcode=websocket.ABNF.OPCODE_BINARY,
            )
        return self.ws.send(data)

    def recv(self, *args, **kwargs):
        return self.ws.recv(*args, **kwargs)

    def start_heartbeat(self, interval: float = 25):
        if self._heartbeat_thread is not None:
            return

        def heartbeat():
            while not self._stop_event.wait(interval):
                try:
                    self.ws.send("2")
                except Exception as error:
                    self.error = str(error)
                    self._stop_event.set()
                    break

        self._heartbeat_thread = threading.Thread(
            target=heartbeat,
            daemon=True,
            name=f"gimkit-heartbeat-{self.name}",
        )
        self._heartbeat_thread.start()

    def watch_first_message(self):
        """Consume the first server message and detect a full room."""
        if self._message_thread is not None:
            return

        def watch():
            try:
                data = self.ws.recv()
                self.first_message = data
                text = (
                    data.decode("utf-8", errors="replace")
                    if isinstance(data, (bytes, bytearray))
                    else str(data)
                )
                if '{"type":"FULL"' in text:
                    self.error = "Room is full"
                    self.close()
            except Exception as error:
                if not self._stop_event.is_set():
                    self.error = str(error)

        self._message_thread = threading.Thread(
            target=watch,
            daemon=True,
            name=f"gimkit-first-message-{self.name}",
        )
        self._message_thread.start()

    def wait_first_message(self, timeout: float | None = None):
        if self._message_thread is not None:
            self._message_thread.join(timeout)
        return self.first_message

    def close(self):
        self._stop_event.set()
        try:
            self.ws.close()
        except Exception:
            pass

        current = threading.current_thread()
        if self._heartbeat_thread is not None and self._heartbeat_thread is not current:
            self._heartbeat_thread.join(timeout=1)
        if self._message_thread is not None and self._message_thread is not current:
            self._message_thread.join(timeout=1)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()


class GimkitRoom:
    def __init__(
        self,
        room_code: str,
        session: requests.Session | None = None,
        room_info: dict | None = None,
        heartbeat_interval: float = 25,
        proxies: dict | None = None,
    ):
        self.room_code = str(room_code)
        self.session = session or requests.Session()
        self.room_info = room_info
        self.heartbeat_interval = heartbeat_interval
        self.proxies = proxies
        self.bots: list[GimkitBot] = []
        self._client_type = None
        self._client_type_lock = threading.Lock()

        if self.room_info is None:
            self.get_room_info()

    def _next_proxies(self):
        if self.proxies is not None:
            return self.proxies
        return Networking.get_proxies()

    def _get_cached_client_type(self, proxies: dict | None = None):
        with self._client_type_lock:
            if self._client_type is not None:
                return self._client_type

            page_res = self.session.get(
                GIMKIT_JOIN_URL,
                headers={"User-Agent": Networking.get_user_agent()},
                proxies=proxies,
            )
            _raise_if_rate_limited(page_res, "Gimkit join page")
            page_res.raise_for_status()
            jid = get_jid_from_html(page_res.text)
            self._client_type = get_client_type(jid=jid)
            return self._client_type

    def get_room_info(self, proxies: dict | None = None):
        if proxies is None:
            proxies = self._next_proxies()

        info = check_game(
            self.room_code,
            session=self.session,
            proxies=proxies,
        )
        if info is False:
            raise ValueError("Game not found")

        self.room_info = info
        return info

    def spawn(self, name: str | None = None, proxies: dict | None = None):
        name = name or _random_bot_name()
        if proxies is None:
            proxies = self._next_proxies()

        client_type = self._get_cached_client_type(proxies=proxies)

        join = get_server_data(
            self.room_info["roomId"],
            name,
            session=self.session,
            client_type=client_type,
            proxies=proxies,
        )
        bot = self.connect_to_game(join, name, proxies=proxies)
        self.bots.append(bot)
        return bot

    def connect_to_game(
        self,
        join_response: dict,
        bot_name: str,
        proxies: dict | None = None,
    ):
        if proxies is None:
            proxies = self._next_proxies()

        server_url = join_response["serverUrl"]
        source = join_response.get("source")

        if source == "original":
            ws_url = (
                f"{_websocket_url(server_url)}"
                "/blueboat/?id=&EIO=3&transport=websocket"
            )
            ws = _create_websocket(ws_url, proxies=proxies)
            bot = GimkitBot(ws, bot_name, self.room_code, source="blueboat")
            self.handle_blueboat_connection(bot, join_response)
            return bot

        join_id_url = (
            f"{server_url}/matchmake/joinById/{join_response['roomId']}"
        )
        room_res = self.session.post(
            join_id_url,
            headers={"Content-Type": "application/json"},
            json={"intentId": join_response["intentId"]},
            proxies=proxies,
        )
        _raise_if_rate_limited(room_res, "Gimkit room join")
        room_res.raise_for_status()
        room = room_res.json()

        ws_url = (
            f"{_websocket_url(server_url)}"
            f"/{room['room']['processId']}/{room['room']['roomId']}"
            f"?sessionId={room['sessionId']}"
        )
        ws = _create_websocket(ws_url, proxies=proxies)
        bot = GimkitBot(ws, bot_name, self.room_code, source="matchmaker")
        bot.watch_first_message()
        return bot

    def handle_blueboat_connection(self, bot: GimkitBot, join_response: dict):
        packet = encode_blueboat_join(
            join_response["roomId"],
            join_response["intentId"],
        )
        bot.send(packet)
        bot.start_heartbeat(self.heartbeat_interval)

    def close_all(self):
        for bot in self.bots:
            bot.close()
        self.bots.clear()

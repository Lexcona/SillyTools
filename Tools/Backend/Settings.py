import urllib.parse

from Libs.ConfigManager import config
from Libs.ThemeManager import theme_manager
from Libs.UI import ui


def github_api_key():
    config.write("api_keys/github", ui.get_value("github_api_key").strip())


def ipinfo_api_key():
    config.write("api_keys/ipinfo", ui.get_value("ipinfo_api_key").strip())


def set_theme(value: str):
    theme_manager.setTheme((value or "").strip())


def _with_scheme(value: str, scheme: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""

    if "://" not in value:
        return f"{scheme}://{value}"

    parsed = urllib.parse.urlparse(value)
    return urllib.parse.urlunparse(parsed._replace(scheme=scheme))


def set_http_proxy(value: str):
    config.write("proxies/http", _with_scheme(value, "http"))


def set_https_proxy(value: str):
    config.write("proxies/https", _with_scheme(value, "https"))


def set_socks5_proxy(value: str):
    config.write("proxies/socks5", _with_scheme(value, "socks5"))


def set_http_proxy_list(value: str):
    config.write("proxies/http_list", (value or "").strip())


def set_https_proxy_list(value: str):
    config.write("proxies/https_list", (value or "").strip())


def set_socks5_proxy_list(value: str):
    config.write("proxies/socks5_list", (value or "").strip())

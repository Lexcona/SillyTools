from Libs.ConfigManager import config
from Libs.ThemeManager import theme_manager
from Libs.UI import ui
from Tools.Backend import Settings as backend

from .Schema import Action, Category, Field, Row, Tool

CATEGORY = Category(
    name="Settings",
    icon="Assets/icons/gear.svg",
    tools=[
        Tool(
            id="settings.api_keys",
            name="API Keys",
            description="Manage the API keys used by the tools.",
            rows=[
                Row(
                    label="GitHub API Key",
                    fields=[
                        Field(
                            tag="github_api_key",
                            placeholder="API Key",
                            width=0,
                            initial=config.read("api_keys/github", ""),
                            secret=True,
                        )
                    ],
                    actions=[
                        Action(
                            "set_github",
                            "Set API Key",
                            backend.github_api_key,
                            threaded=False,
                        )
                    ],
                ),
                Row(
                    label="ipinfo.io API Key",
                    fields=[
                        Field(
                            tag="ipinfo_api_key",
                            placeholder="API Key",
                            width=0,
                            initial=config.read("api_keys/ipinfo", ""),
                            secret=True,
                        )
                    ],
                    actions=[
                        Action(
                            "set_ipinfo",
                            "Set API Key",
                            backend.ipinfo_api_key,
                            threaded=False,
                        )
                    ],
                ),
                Row(
                    actions=[
                        Action(
                            "toggle_keys",
                            "Show/Hide Keys",
                            ui.toggleApiKeys,
                            threaded=False,
                        )
                    ]
                ),
            ],
        ),
        Tool(
            id="settings.menu_settings",
            name="Menu Settings",
            description="Change the theme, proxies and proxy list paths.",
            rows=[
                Row(
                    label="Theme",
                    fields=[
                        Field(
                            tag="menu_settings.theme",
                            kind="combo",
                            options=list(theme_manager.themeNames),
                            initial=theme_manager.currentTheme,
                            width=0,
                            on_commit=backend.set_theme,
                        )
                    ],
                ),
                Row(
                    label="Proxies",
                    fields=[
                        Field(
                            tag="menu_settings.http_proxy_input",
                            placeholder="HTTP",
                            width=0,
                            initial=config.read("proxies/http", ""),
                            on_commit=backend.set_http_proxy,
                        )
                    ],
                ),
                Row(
                    fields=[
                        Field(
                            tag="menu_settings.https_proxy_input",
                            placeholder="HTTPS",
                            width=0,
                            initial=config.read("proxies/https", ""),
                            on_commit=backend.set_https_proxy,
                        )
                    ]
                ),
                Row(
                    fields=[
                        Field(
                            tag="menu_settings.socks5_proxy_input",
                            placeholder="SOCKS5",
                            width=0,
                            initial=config.read("proxies/socks5", ""),
                            on_commit=backend.set_socks5_proxy,
                        )
                    ]
                ),
                Row(
                    label="Proxy Lists",
                    fields=[
                        Field(
                            tag="menu_settings.http_proxy_list_input",
                            placeholder="HTTP List Path",
                            width=0,
                            initial=config.read("proxies/http_list", ""),
                            on_commit=backend.set_http_proxy_list,
                        )
                    ],
                ),
                Row(
                    fields=[
                        Field(
                            tag="menu_settings.https_proxy_list_input",
                            placeholder="HTTPS List Path",
                            width=0,
                            initial=config.read("proxies/https_list", ""),
                            on_commit=backend.set_https_proxy_list,
                        )
                    ]
                ),
                Row(
                    fields=[
                        Field(
                            tag="menu_settings.socks5_proxy_list_input",
                            placeholder="SOCKS5 List Path",
                            width=0,
                            initial=config.read("proxies/socks5_list", ""),
                            on_commit=backend.set_socks5_proxy_list,
                        )
                    ]
                ),
            ],
        ),
    ],
)

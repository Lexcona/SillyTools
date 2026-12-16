from Tools.Backend import OSInt as backend

from .Schema import Action, Category, Field, Result, Row, Tool

git_types = ["GitHub", "GitLab"]

CATEGORY = Category(
    name="OSInt",
    icon="Assets/icons/magnifying-glass.svg",
    tools=[
        Tool(
            id="osint.git_email_search",
            name="Git Email Search",
            description="Searches through git commits to grab an email address.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="osint.git_email_search_input",
                            placeholder="Username/URL",
                            width=0,
                        )
                    ],
                    actions=[
                        Action("find", "Find Emails", backend.search_emails),
                    ],
                ),
                Row(
                    fields=[
                        Field(
                            tag="osint.git_email_search_type",
                            kind="combo",
                            options=git_types,
                            initial=git_types[0],
                            width=0,
                        )
                    ]
                ),
            ],
            result=Result(tag="osint.git_email_search_input_result_text", height=0),
        ),
        Tool(
            id="osint.ip_lookup",
            name="IP Lookup",
            description="Gets geolocation and network info for an IP address.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="osint.ip_lookup_ip_input",
                            placeholder="IP Address",
                            width=0,
                        )
                    ],
                    actions=[
                        Action("find", "Lookup IP", backend.ip_lookup),
                    ],
                )
            ],
            result=Result(tag="osint.ip_lookup_result_text", height=0),
        ),
        Tool(
            id="osint.username_search",
            name="Username Search",
            description="Finds where a username is used on some sites.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="osint.username_search_username_input",
                            placeholder="Username",
                            kind="multiline",
                            width=0,
                            height=200,
                        )
                    ]
                ),
                Row(
                    actions=[
                        Action(
                            "find",
                            "Lookup Username",
                            backend.username_search,
                            full_width=True,
                        )
                    ]
                ),
            ],
            result=Result(tag="osint.username_search_result_text", height=0),
        ),
    ],
)

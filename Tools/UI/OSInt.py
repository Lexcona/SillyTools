from Tools.Backend import OSInt as backend

from .Schema import Action, Category, Field, Result, Row, Tool

git_types = ["GitHub", "GitLab"]

CATEGORY = Category(
    name="OSInt",
    tools=[
        Tool(
            id="osint.git_email_search",
            name="Git Email Search",
            description="Find public email addresses linked to a GitHub or GitLab account.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="osint.git_email_search_input",
                            placeholder="Username/URL",
                            width=300,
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
                            width=300,
                        )
                    ]
                ),
            ],
            result=Result(tag="osint.git_email_search_input_result_text"),
        ),
        Tool(
            id="osint.ip_lookup",
            name="IP Lookup",
            description="Get geolocation and network details for an IP address.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="osint.ip_lookup_ip_input",
                            placeholder="IP Address",
                            width=300,
                        )
                    ],
                    actions=[
                        Action("find", "Lookup IP", backend.ip_lookup),
                    ],
                )
            ],
            result=Result(tag="osint.ip_lookup_result_text"),
        ),
        Tool(
            id="osint.username_search",
            name="Username Search",
            description="Check where a username shows up across popular sites.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="osint.username_search_username_input",
                            placeholder="Username",
                            kind="multiline",
                            width=480,
                            height=185,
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
            result=Result(tag="osint.username_search_result_text"),
        ),
    ],
)

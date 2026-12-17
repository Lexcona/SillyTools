from Tools.Backend import Random as backend

from .Schema import Action, Category, Field, Result, Row, Tool

CATEGORY = Category(
    name="Random",
    icon="Assets/icons/dice.svg",
    tools=[
        Tool(
            id="random.json_formater",
            name="JSON Formater",
            description="Pretty print and validate JSON.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="random.json_formater_json_input",
                            placeholder="JSON",
                            kind="multiline",
                            width=0,
                            height=0,
                        )
                    ]
                ),
                Row(
                    actions=[
                        Action(
                            "run",
                            "Format JSON",
                            backend.json_formater,
                            full_width=True,
                        )
                    ]
                ),
            ],
            result=Result(tag="random.json_formater_result_text"),
        ),
        Tool(
            id="random.stegcloak",
            name="StegCloak",
            description="Hide or reveal a message in invisible unicode characters (Gimkit defaults pre filled because of testing).",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="random.stegcloak_message_input",
                            placeholder="Message (or hidden text)",
                            width=0,
                        )
                    ]
                ),
                Row(
                    fields=[
                        Field(
                            tag="random.stegcloak_password_input",
                            placeholder="Password",
                            initial="BSKA",
                            width=0,
                        ),
                        Field(
                            tag="random.stegcloak_cover_input",
                            placeholder="Cover Text",
                            initial="Gimkit Web Client V3.1",
                            width=0,
                        ),
                    ]
                ),
                Row(
                    actions=[
                        Action("hide", "Hide Message", backend.stegcloak_hide),
                        Action("reveal", "Reveal Message", backend.stegcloak_reveal),
                    ]
                ),
            ],
            result=Result(tag="random.stegcloak_result_text", height=0),
        ),
        Tool(
            id="random.all_tools",
            name="All Tools",
            description="List every tool currently in the tool.",
            rows=[
                Row(
                    actions=[
                        Action(
                            "refresh",
                            "Refresh List",
                            backend.all_tools,
                            full_width=True,
                        )
                    ]
                )
            ],
            result=Result(
                tag="random.all_tools",
                initial="getting all the tools...",
                height=240,
            ),
            auto_run=True,
        ),
    ],
)

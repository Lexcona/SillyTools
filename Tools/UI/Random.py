from Tools.Backend import Random as backend

from .Schema import Action, Category, Field, Result, Row, Tool

CATEGORY = Category(
    name="Random",
    tools=[
        Tool(
            id="random.json_formater",
            name="JSON Formater",
            description="Pretty-print and validate JSON.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="random.json_formater_json_input",
                            placeholder="JSON",
                            kind="multiline",
                            width=480,
                            height=185,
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
            id="random.all_tools",
            name="All Tools",
            description="List every tool currently registered in the app.",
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

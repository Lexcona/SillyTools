from Tools.Backend import GeneralInfo as backend

from .Schema import Action, Category, Field, Result, Row, Tool

CATEGORY = Category(
    name="General Info",
    tools=[
        Tool(
            id="generalInfo.minecraft_lookup",
            name="Minecraft Lookup",
            description="Look up a Minecraft account by username.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="generalInfo.minecraft_lookup_username_input",
                            placeholder="Username",
                            width=300,
                        )
                    ],
                    actions=[
                        Action("find", "Lookup Username", backend.minecraft_lookup),
                    ],
                )
            ],
            result=Result(tag="generalInfo.minecraft_lookup_result_text"),
        )
    ],
)

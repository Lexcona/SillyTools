from Tools.Backend import GeneralInfo as backend

from .Schema import Action, Category, Field, Result, Row, Tool

CATEGORY = Category(
    name="General Info",
    icon="Assets/icons/circle-info.svg",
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
                            width=0,
                        )
                    ],
                    actions=[
                        Action("find", "Lookup Username", backend.minecraft_lookup),
                    ],
                )
            ],
            results=[
                Result(tag="generalInfo.minecraft_lookup_result_text", height=0),
                Result(
                    tag="generalInfo.minecraft_lookup_skin_image",
                    kind="image",
                    height=0,
                    width=200,
                    fit="contain",
                ),
            ],
            results_in_row=True,
        )
    ],
)

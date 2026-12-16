from Tools.Backend import Discord as backend

from .Schema import Action, Category, Field, Result, Row, Tool

CATEGORY = Category(
    name="Discord",
    icon="Assets/icons/discord.svg",
    tools=[
        Tool(
            id="discord.discord_webhook_manager",
            name="Discord Webhook Manager",
            description="Get, edit, send to and delete Discord webhooks.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="discord.discord_webhook_manager_url_input",
                            placeholder="URL",
                            width=0,
                        )
                    ]
                ),
                Row(
                    actions=[
                        Action(
                            "get_info",
                            "Get Webhook Info",
                            backend.get_webhook_info,
                            full_width=True,
                        )
                    ]
                ),
                Row(
                    fields=[
                        Field(
                            tag="discord.discord_webhook_manager_message_input",
                            placeholder="Message",
                            width=0,
                        )
                    ],
                    actions=[
                        Action(
                            "send",
                            "Send Message",
                            backend.send_webhook_message,
                        )
                    ],
                ),
                Row(
                    fields=[
                        Field(
                            tag="discord.discord_webhook_manager_name_input",
                            placeholder="Name",
                            width=0,
                        ),
                        Field(
                            tag="discord.discord_webhook_manager_avatar_input",
                            placeholder="URL",
                            width=0,
                        ),
                        Field(
                            tag="discord.discord_webhook_manager_channel_input",
                            placeholder="Channel ID",
                            width=0,
                        ),
                    ],
                    actions=[
                        Action("edit", "Edit Webhook", backend.edit_webhook)
                    ],
                ),
                Row(
                    actions=[
                        Action(
                            "delete",
                            "Delete Webhook",
                            backend.delete_webhook,
                            full_width=True,
                        )
                    ]
                ),
            ],
            result=Result(
                tag="discord.discord_webhook_manager_result_text",
                height=0,
            ),
        )
    ],
)

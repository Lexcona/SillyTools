from Tools.Backend import Trolls as backend

from .Schema import Action, Category, Field, Result, Row, Tool

CATEGORY = Category(
    name="Trolls",
    icon="Assets/icons/face-grin-tongue-wink.svg",
    tools=[
        Tool(
            id="trolls.classdojo_account_locker",
            name="ClassDojo Account Locker (Login Spam)",
            description="Trigger ClassDojo's account lockout with repeated logins.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="trolls.classdojo_account_locker",
                            placeholder="Email",
                            width=0,
                        )
                    ],
                    actions=[
                        Action("run", "Lock Account", backend.classdojo_account_locker),
                    ],
                )
            ],
            result=Result(tag="trolls.classdojo_account_locker_result_text"),
        ),
        Tool(
            id="trolls.classdojo_code_spammer",
            name="ClassDojo Email Spammer (Login Spam)",
            description="Send repeated ClassDojo login emails to an address.",
            rows=[
                Row(
                    fields=[
                        Field(
                            tag="trolls.classdojo_code_spammer",
                            placeholder="Email",
                            width=0,
                        )
                    ],
                    actions=[
                        Action("run", "Spam Account", backend.classdojo_code_spammer),
                        Action("stop", "Stop", backend.classdojo_code_spammer_stop),
                    ],
                )
            ],
            result=Result(tag="trolls.classdojo_code_spammer_result_text"),
        ),
    ],
)

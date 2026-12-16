"""Tool registry: the single source of truth for the QML front-end."""

import Libs.General
from Vars.General import default_result_text

from . import GeneralInfo, Internet, OSInt, Random, Settings, Trolls
from .Schema import Action, Category, Field, Result, Row, Tool

WELCOME_TEXT = f"""Welcome {Libs.General.get_user_full_name()}, this is just a silly little tool to just to let me do silly things :3.
Also to any federal agents looking at this...
THIS TOOL SHOULD NOT BE USED AGAINST ANYTHING WITHOUT THE PERMISSION OF THE PERSON OR OWNER.
I AM NOT RESPONSIBLE IF YOU USE IT ON ANYONE.""".replace("  ", "")

CATEGORIES = [
    Category(name="Home", text=WELCOME_TEXT, icon="Assets/icons/house.svg"),
    OSInt.CATEGORY,
    Internet.CATEGORY,
    GeneralInfo.CATEGORY,
    Trolls.CATEGORY,
    Random.CATEGORY,
    Settings.CATEGORY,
]

# Discord and Dumpers are implemented but disabled, matching the old main.py.
# To enable one, append e.g. Discord.CATEGORY to CATEGORIES.

TOOLS_BY_ID = {tool.id: tool for category in CATEGORIES for tool in category.tools}
ACTIONS_BY_ID = {
    (tool.id, action.id): action
    for tool in TOOLS_BY_ID.values()
    for action in tool.actions()
}
COMMITS_BY_ID = {
    (tool.id, item.tag): item.on_commit
    for tool in TOOLS_BY_ID.values()
    for item in tool.fields()
    if item.on_commit is not None
}


def registry_data() -> list[dict]:
    """Serialisable category/tool description consumed by QML."""
    return [category.to_qml() for category in CATEGORIES]


def get_tool(tool_id: str):
    return TOOLS_BY_ID.get(tool_id)


def get_action(tool_id: str, action_id: str):
    return ACTIONS_BY_ID.get((tool_id, action_id))


def get_commit(tool_id: str, field_tag: str):
    return COMMITS_BY_ID.get((tool_id, field_tag))


__all__ = [
    "Action",
    "CATEGORIES",
    "Category",
    "Field",
    "Result",
    "Row",
    "Tool",
    "default_result_text",
    "get_action",
    "get_commit",
    "get_tool",
    "registry_data",
]

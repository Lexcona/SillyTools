from dataclasses import dataclass, field
from typing import Callable, Optional

from Vars.General import default_result_text


@dataclass
class Action:
    id: str
    label: str
    run: Callable[[], None]
    threaded: bool = True
    full_width: bool = False

    def to_qml(self) -> dict:
        return {
            "id": self.id,
            "label": self.label,
            "fullWidth": self.full_width,
        }


@dataclass
class Field:
    tag: str
    placeholder: str = ""
    kind: str = "text"  # text | multiline | combo | folder
    width: int = 300
    height: int = 0
    initial: str = ""
    options: list[str] = field(default_factory=list)
    secret: bool = False
    on_commit: Optional[Callable[[str], None]] = None

    def to_qml(self) -> dict:
        return {
            "tag": self.tag,
            "placeholder": self.placeholder,
            "kind": self.kind,
            "width": self.width,
            "height": self.height,
            "initial": self.initial if self.initial is not None else "",
            "options": list(self.options),
            "secret": self.secret,
        }


@dataclass
class Row:
    fields: list[Field] = field(default_factory=list)
    actions: list[Action] = field(default_factory=list)
    label: str = ""

    def to_qml(self) -> dict:
        return {
            "label": self.label,
            "fields": [item.to_qml() for item in self.fields],
            "actions": [item.to_qml() for item in self.actions],
        }


@dataclass
class Result:
    tag: str
    initial: str = default_result_text
    height: int = 185
    color: str = "Mauve"

    def to_qml(self) -> dict:
        return {
            "tag": self.tag,
            "initial": self.initial if self.initial is not None else "",
            "height": self.height,
            "color": self.color,
        }


@dataclass
class Tool:
    id: str
    name: str
    rows: list[Row]
    result: Optional[Result] = None
    width: int = 500
    height: int = 300
    auto_run: bool = False
    description: str = ""

    def actions(self) -> list[Action]:
        return [action for row in self.rows for action in row.actions]

    def fields(self) -> list[Field]:
        return [item for row in self.rows for item in row.fields]

    def to_qml(self) -> dict:
        data = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "width": self.width,
            "height": self.height,
            "autoRun": self.auto_run,
            "rows": [row.to_qml() for row in self.rows],
            "actions": [action.to_qml() for action in self.actions()],
        }
        if self.result is not None:
            data["result"] = self.result.to_qml()
        return data


@dataclass
class Category:
    name: str
    text: str = ""
    tools: list[Tool] = field(default_factory=list)

    def to_qml(self) -> dict:
        return {
            "name": self.name,
            "text": self.text,
            "tools": [tool.to_qml() for tool in self.tools],
        }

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
    kind: str = "text"  # text | multiline | combo | folder | image
    width: int = 300  # 0 fills the available width
    height: int = -1  # < 0 auto, 0 fills the available height, > 0 fixed height
    initial: str = ""
    options: list[str] = field(default_factory=list)
    secret: bool = False
    on_commit: Optional[Callable[[str], None]] = None
    picker: bool = True  # show a file picker for image fields
    fit: str = "contain"  # contain | cover | fill (image fields)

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
            "picker": self.picker,
            "fit": self.fit,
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
    height: int = 185  # 0 fills the available height
    color: str = "Mauve"
    kind: str = "text"  # text | image
    fit: str = "contain"  # contain | cover | fill (image results)
    width: int = 0  # 0 fills the available width

    def __post_init__(self):
        if self.kind == "image" and self.initial == default_result_text:
            self.initial = ""

    def to_qml(self) -> dict:
        return {
            "tag": self.tag,
            "initial": self.initial if self.initial is not None else "",
            "width": self.width,
            "height": self.height,
            "color": self.color,
            "kind": self.kind,
            "fit": self.fit,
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
    results: list[Result] = field(default_factory=list)
    results_in_row: bool = False

    def actions(self) -> list[Action]:
        return [action for row in self.rows for action in row.actions]

    def fields(self) -> list[Field]:
        return [item for row in self.rows for item in row.fields]

    def all_results(self) -> list[Result]:
        items = []
        if self.result is not None:
            items.append(self.result)
        items.extend(self.results)
        return items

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
            "resultsInRow": self.results_in_row,
        }
        all_results = self.all_results()
        if all_results:
            data["results"] = [result.to_qml() for result in all_results]
        if self.result is not None:
            data["result"] = self.result.to_qml()
        return data


@dataclass
class Category:
    name: str
    text: str = ""
    tools: list[Tool] = field(default_factory=list)
    icon: str = ""

    def to_qml(self) -> dict:
        return {
            "name": self.name,
            "text": self.text,
            "icon": self.icon,
            "tools": [tool.to_qml() for tool in self.tools],
        }

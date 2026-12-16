import threading

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from Libs.General import resource_path
from Vars.General import console, default_error_result_text


class UIBridge(QObject):
    resultChanged = Signal(str, str, str)
    valueChanged = Signal(str, str)
    apiKeysVisibleChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._lock = threading.RLock()
        self._values = {}
        self._results = {}
        self._api_keys_visible = False

    @Slot(str, str)
    def setValue(self, tag: str, value: str):
        value = "" if value is None else str(value)
        with self._lock:
            self._values[tag] = value
        self.valueChanged.emit(tag, value)

    @Slot("QVariantMap")
    def setValues(self, values):
        values = values or {}
        for tag, value in values.items():
            self.setValue(str(tag), "" if value is None else str(value))

    def get_value(self, tag: str, default: str = "") -> str:
        with self._lock:
            return self._values.get(tag, default)

    def set_result(self, tag: str, text: str, color: str = "Mauve"):
        text = "" if text is None else str(text)
        with self._lock:
            self._results[tag] = (text, color)
        self.resultChanged.emit(tag, text, color)

    def get_result(self, tag: str):
        with self._lock:
            return self._results.get(tag)

    @Property(bool, notify=apiKeysVisibleChanged)
    def apiKeysVisible(self):
        return self._api_keys_visible

    @Slot()
    def toggleApiKeys(self):
        self._api_keys_visible = not self._api_keys_visible
        self.apiKeysVisibleChanged.emit()

    @Slot(str, result=str)
    def urlToPath(self, url: str) -> str:
        qurl = QUrl(url)
        return qurl.toLocalFile() if qurl.isLocalFile() else url

    @Slot(str, result=str)
    def assetUrl(self, path: str) -> str:
        if not path:
            return ""
        return QUrl.fromLocalFile(resource_path(path)).toString()

    @Slot(str, result=str)
    def imageUrl(self, path: str) -> str:
        path = (path or "").strip()
        if not path:
            return ""
        if path.startswith(("http://", "https://", "file://", "qrc:/", "data:")):
            return path
        return QUrl.fromLocalFile(resource_path(path)).toString()


class ToolRunner(QObject):
    def __init__(self, bridge: UIBridge, parent=None):
        super().__init__(parent)
        self._ui = bridge
        self._max_workers = 8
        self._slots = threading.BoundedSemaphore(self._max_workers)

    @Slot(str, str, "QVariantMap")
    def run(self, tool_id: str, action_id: str, values):
        from Tools.UI import get_action, get_tool

        action = get_action(tool_id, action_id)
        if action is None:
            console.print(f"unknown action: {tool_id}/{action_id}", style="red")
            return

        tool = get_tool(tool_id)
        self._ui.setValues(values)
        results = tool.all_results() if tool else []
        result_tag = results[0].tag if results else ""

        if action.threaded:
            thread = threading.Thread(
                target=self._run_action,
                args=(action, result_tag),
                daemon=True,
                name=f"tool-{tool_id}-{action_id}",
            )
            thread.start()
        else:
            self._run_action(action, result_tag)

    @Slot(str, str, str)
    def commit(self, tool_id: str, field_tag: str, value: str):
        from Tools.UI import get_commit

        callback = get_commit(tool_id, field_tag)
        if callback is None:
            return

        try:
            callback("" if value is None else str(value))
        except Exception as error:
            console.print(error, style="red")

    def _run_action(self, action, result_tag: str):
        with self._slots:
            try:
                action.run()
            except Exception as error:
                console.print(error, style="red")
                if result_tag:
                    self._ui.set_result(result_tag, default_error_result_text, "Red")


ui = UIBridge()

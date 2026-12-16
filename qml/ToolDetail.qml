import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: detail

    property var tool: ({})
    property var values: ({})
    property var resultState: ({})
    property string initializedToolId: ""

    readonly property var resultList: resultListForTool()
    readonly property bool resultsInRow: tool && tool.resultsInRow === true
    readonly property bool resultsFillViewport: {
        var results = resultListForTool()
        if (results.length === 0) {
            return false
        }
        if (resultsInRow) {
            for (var i = 0; i < results.length; i++) {
                if (results[i].height > 0) {
                    return false
                }
            }
            return true
        }
        for (var j = 0; j < results.length; j++) {
            if (results[j].height <= 0) {
                return true
            }
        }
        return false
    }

    readonly property bool hasFillRows: {
        if (!tool || !tool.rows) {
            return false
        }
        for (var i = 0; i < tool.rows.length; i++) {
            var fields = tool.rows[i].fields || []
            for (var j = 0; j < fields.length; j++) {
                if (fields[j].height === 0) {
                    return true
                }
            }
        }
        return false
    }

    signal back()

    spacing: 12

    function initValues() {
        var data = {}
        if (!tool || !tool.rows) {
            return data
        }
        for (var i = 0; i < tool.rows.length; i++) {
            var fields = tool.rows[i].fields || []
            for (var j = 0; j < fields.length; j++) {
                data[fields[j].tag] = fields[j].initial !== undefined ? fields[j].initial : ""
            }
        }
        return data
    }

    function setValue(tag, text) {
        var data = {}
        for (var key in values) {
            data[key] = values[key]
        }
        data[tag] = text
        values = data
    }

    function runAction(actionId) {
        toolRunner.run(tool.id, actionId, values)
    }

    function resultListForTool() {
        if (!tool) {
            return []
        }
        if (tool.results) {
            return tool.results
        }
        return tool.result ? [tool.result] : []
    }

    function initResultState() {
        var state = {}
        var results = resultListForTool()
        for (var i = 0; i < results.length; i++) {
            var result = results[i]
            state[result.tag] = {
                text: result.initial !== undefined ? result.initial : "",
                color: result.color || "Mauve"
            }
        }
        resultState = state
    }

    function updateResult(tag, text, color) {
        var results = resultListForTool()
        var known = false
        for (var i = 0; i < results.length; i++) {
            if (results[i].tag === tag) {
                known = true
                break
            }
        }
        if (!known) {
            return
        }
        var state = {}
        for (var key in resultState) {
            state[key] = resultState[key]
        }
        state[tag] = { text: text, color: color }
        resultState = state
    }

    function initialize() {
        if (!tool || !tool.id || initializedToolId === tool.id) {
            return
        }
        initializedToolId = tool.id
        values = initValues()
        initResultState()
        if (tool.autoRun && tool.actions && tool.actions.length > 0) {
            runAction(tool.actions[0].id)
        }
    }

    Component.onCompleted: Qt.callLater(initialize)
    onToolChanged: initialize()

    Connections {
        target: ui

        function onResultChanged(tag, text, color) {
            detail.updateResult(tag, text, color)
        }
    }

    AppButton {
        text: "BACK"
        Layout.preferredWidth: 90
        onClicked: detail.back()
    }

    Text {
        text: detail.tool && detail.tool.name ? detail.tool.name : ""
        color: ThemeColors.palette.text
        font.family: bodyFont
        font.pixelSize: 24
        wrapMode: Text.Wrap
        Layout.fillWidth: true
    }

    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: detail.hasFillRows
        spacing: 12

        Repeater {
            model: detail.tool && detail.tool.rows ? detail.tool.rows : []

            delegate: ColumnLayout {
                id: rowLayout

                property var rowData: modelData
                readonly property bool fillsHeight: {
                    var fields = rowData && rowData.fields ? rowData.fields : []
                    for (var i = 0; i < fields.length; i++) {
                        if (fields[i].height === 0) {
                            return true
                        }
                    }
                    return false
                }

                Layout.fillWidth: true
                Layout.fillHeight: fillsHeight
                spacing: 6

                Text {
                    visible: rowLayout.rowData.label && rowLayout.rowData.label !== ""
                    text: rowLayout.rowData.label || ""
                    color: ThemeColors.palette.mauve
                    font.family: bodyFont
                    font.pixelSize: 16
                    Layout.fillWidth: true
                }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: rowLayout.fillsHeight
                    spacing: 8

                    Repeater {
                        model: rowLayout.rowData.fields || []

                        delegate: ToolField {
                            field: modelData
                            onEdited: function(tag, text) { detail.setValue(tag, text) }
                            onCommitted: function(tag, text) {
                                toolRunner.commit(detail.tool.id, tag, text)
                            }
                        }
                    }

                    Repeater {
                        model: rowLayout.rowData.actions || []

                        delegate: ActionButton {
                            actionData: modelData
                            onClicked: detail.runAction(modelData.id)
                        }
                    }
                }
            }
        }
    }

    GridLayout {
        visible: detail.resultList.length > 0
        Layout.fillWidth: true
        Layout.fillHeight: detail.resultsFillViewport
        columns: detail.resultsInRow ? Math.max(1, detail.resultList.length) : 1
        columnSpacing: 12
        rowSpacing: 12

        Repeater {
            model: detail.resultList

            delegate: ResultView {
                readonly property var resultData: modelData
                readonly property var state: detail.resultState[resultData.tag] || ({})

                Layout.topMargin: 4
                resultText: state.text !== undefined ? state.text : ""
                resultColor: state.color !== undefined ? state.color : "Mauve"
                resultWidth: resultData.width !== undefined ? resultData.width : 0
                resultHeight: resultData.height
                resultKind: resultData.kind ? resultData.kind : "text"
                resultFit: resultData.fit ? resultData.fit : "contain"
            }
        }
    }
}

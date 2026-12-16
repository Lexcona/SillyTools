import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: detail

    property var tool: ({})
    property var values: ({})
    property string resultText: tool && tool.result ? tool.result.initial : ""
    property string resultColor: tool && tool.result ? tool.result.color : "Mauve"
    property string initializedToolId: ""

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

    function initialize() {
        if (!tool || !tool.id || initializedToolId === tool.id) {
            return
        }
        initializedToolId = tool.id
        values = initValues()
        resultText = tool.result ? tool.result.initial : ""
        resultColor = tool.result ? tool.result.color : "Mauve"
        if (tool.autoRun && tool.actions && tool.actions.length > 0) {
            runAction(tool.actions[0].id)
        }
    }

    Component.onCompleted: Qt.callLater(initialize)
    onToolChanged: initialize()

    Connections {
        target: ui

        function onResultChanged(tag, text, color) {
            if (detail.tool && detail.tool.result && tag === detail.tool.result.tag) {
                detail.resultText = text
                detail.resultColor = color
            }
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
        spacing: 12

        Repeater {
            model: detail.tool && detail.tool.rows ? detail.tool.rows : []

            delegate: ColumnLayout {
                id: rowLayout

                property var rowData: modelData

                Layout.fillWidth: true
                spacing: 6

                Text {
                    visible: rowLayout.rowData.label && rowLayout.rowData.label !== ""
                    text: rowLayout.rowData.label || ""
                    color: ThemeColors.palette.mauve
                    font.family: bodyFont
                    font.pixelSize: 15
                    Layout.fillWidth: true
                }

                RowLayout {
                    Layout.fillWidth: true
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

    ResultView {
        visible: detail.tool && detail.tool.result !== undefined && detail.tool.result !== null
        Layout.fillWidth: true
        Layout.topMargin: 4
        resultText: detail.resultText
        resultColor: detail.resultColor
        resultHeight: detail.tool && detail.tool.result ? detail.tool.result.height : 185
    }
}

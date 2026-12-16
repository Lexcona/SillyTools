import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts

Item {
    id: fieldItem

    property var field: ({})
    property string value: field && field.initial !== undefined ? field.initial : ""

    readonly property bool isMultiline: field && field.kind === "multiline"
    readonly property bool isCombo: field && field.kind === "combo"
    readonly property bool isFolder: field && field.kind === "folder"
    readonly property bool isSecret: field && field.secret === true
    readonly property bool apiKeysVisible: typeof ui !== "undefined" && ui ? ui.apiKeysVisible : false

    signal edited(string tag, string text)
    signal committed(string tag, string text)

    Layout.preferredWidth: isMultiline ? 100 : (field && field.width ? field.width : 300)
    Layout.fillWidth: isMultiline || isFolder
    Layout.preferredHeight: implicitHeight
    implicitWidth: field && field.width ? field.width : 300
    implicitHeight: isMultiline ? (field && field.height ? field.height : 120) : 30

    function pushValue(text) {
        value = text
        if (field && field.tag) {
            edited(field.tag, text)
        }
    }

    function commitValue(text) {
        if (field && field.tag) {
            committed(field.tag, text)
        }
    }

    TextField {
        id: textField
        anchors.fill: parent
        visible: !fieldItem.isMultiline && !fieldItem.isCombo && !fieldItem.isFolder
        placeholderText: fieldItem.field.placeholder || ""
        echoMode: fieldItem.isSecret && !fieldItem.apiKeysVisible ? TextInput.Password : TextInput.Normal
        color: ThemeColors.palette.text
        placeholderTextColor: ThemeColors.palette.overlay0
        selectionColor: ThemeColors.palette.mauve
        selectedTextColor: ThemeColors.palette.base
        font.family: bodyFont
        font.pixelSize: 15
        leftPadding: 8
        rightPadding: 8
        background: Rectangle {
            radius: 6
            color: ThemeColors.palette.surface0
            border.width: 1
            border.color: textField.activeFocus
                ? ThemeColors.palette.mauve
                : ThemeColors.palette.surface1
        }
        Component.onCompleted: text = fieldItem.value
        onTextEdited: fieldItem.pushValue(text)
        onEditingFinished: fieldItem.commitValue(text)
    }

    Rectangle {
        anchors.fill: parent
        visible: fieldItem.isMultiline
        radius: 6
        color: ThemeColors.palette.surface0
        border.width: 1
        border.color: area.activeFocus
            ? ThemeColors.palette.mauve
            : ThemeColors.palette.surface1
        clip: true

        AppScrollView {
            id: inputScroll
            anchors.fill: parent
            anchors.margins: 4

            TextArea {
                id: area
                width: Math.max(0, fieldItem.width - 12)
                placeholderText: fieldItem.field.placeholder || ""
                wrapMode: TextArea.Wrap
                color: ThemeColors.palette.text
                placeholderTextColor: ThemeColors.palette.overlay0
                selectionColor: ThemeColors.palette.mauve
                selectedTextColor: ThemeColors.palette.base
                font.family: bodyFont
                font.pixelSize: 15
                background: null
                Component.onCompleted: text = fieldItem.value
                onTextChanged: fieldItem.pushValue(text)

                WheelHandler {
                    enabled: inputScroll.wheelEnabled

                    onWheel: function(event) {
                        var target = inputScroll.contentItem
                        if (!target) {
                            return
                        }

                        var delta = event.pixelDelta.y !== 0
                            ? event.pixelDelta.y
                            : event.angleDelta.y * 0.6
                        var maxY = Math.max(0, target.contentHeight - target.height)
                        target.contentY = Math.max(0, Math.min(maxY, target.contentY - delta))
                        event.accepted = true
                    }
                }
            }
        }
    }

    ComboBox {
        id: combo
        anchors.fill: parent
        visible: fieldItem.isCombo
        model: fieldItem.field.options || []
        font.family: bodyFont
        font.pixelSize: 15
        padding: 0

        background: Rectangle {
            radius: 6
            color: ThemeColors.palette.surface0
            border.width: 1
            border.color: combo.activeFocus
                ? ThemeColors.palette.mauve
                : ThemeColors.palette.surface1
        }

        contentItem: Text {
            leftPadding: 8
            rightPadding: 28
            text: combo.displayText
            color: ThemeColors.palette.text
            font: combo.font
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }

        indicator: Text {
            x: combo.width - width - 10
            y: (combo.height - height) / 2
            text: "v"
            color: ThemeColors.palette.overlay1
            font.family: bodyFont
            font.pixelSize: 12
        }

        delegate: ItemDelegate {
            id: comboItem

            width: combo.width
            height: 30
            padding: 0
            highlighted: combo.highlightedIndex === index

            contentItem: Text {
                leftPadding: 8
                rightPadding: 8
                text: modelData
                color: comboItem.highlighted
                    ? ThemeColors.palette.mauve
                    : ThemeColors.palette.text
                font.family: bodyFont
                font.pixelSize: 15
                verticalAlignment: Text.AlignVCenter
                elide: Text.ElideRight
            }

            background: Rectangle {
                color: comboItem.highlighted
                    ? ThemeColors.palette.surface2
                    : (comboItem.hovered ? ThemeColors.palette.surface1 : "transparent")
            }
        }

        popup: Popup {
            y: combo.height
            width: combo.width
            implicitHeight: Math.min(contentItem.implicitHeight + 2, 240)
            padding: 1

            contentItem: ListView {
                clip: true
                implicitHeight: contentHeight
                model: combo.popup.visible ? combo.delegateModel : null
                currentIndex: combo.highlightedIndex
                boundsBehavior: Flickable.StopAtBounds
            }

            background: Rectangle {
                radius: 6
                color: ThemeColors.palette.surface0
                border.width: 1
                border.color: ThemeColors.palette.surface1
            }
        }

        Component.onCompleted: {
            var options = fieldItem.field.options || []
            var index = options.indexOf(fieldItem.value)
            currentIndex = index >= 0 ? index : 0
            if (fieldItem.value === "" && currentText !== "") {
                fieldItem.pushValue(currentText)
            }
        }

        onActivated: {
            fieldItem.pushValue(currentText)
            fieldItem.commitValue(currentText)
        }
    }

    RowLayout {
        anchors.fill: parent
        visible: fieldItem.isFolder
        spacing: 8

        TextField {
            id: folderField
            Layout.fillWidth: true
            Layout.preferredHeight: 30
            placeholderText: fieldItem.field.placeholder || ""
            color: ThemeColors.palette.text
            placeholderTextColor: ThemeColors.palette.overlay0
            selectionColor: ThemeColors.palette.mauve
            selectedTextColor: ThemeColors.palette.base
            font.family: bodyFont
            font.pixelSize: 15
            leftPadding: 8
            rightPadding: 8
            background: Rectangle {
                radius: 6
                color: ThemeColors.palette.surface0
                border.width: 1
                border.color: folderField.activeFocus
                    ? ThemeColors.palette.mauve
                    : ThemeColors.palette.surface1
            }
            Component.onCompleted: text = fieldItem.value
            onTextEdited: fieldItem.pushValue(text)
            onEditingFinished: fieldItem.commitValue(text)
        }

        AppButton {
            text: "Select Folder"
            Layout.preferredWidth: 110
            onClicked: folderDialog.open()
        }
    }

    FolderDialog {
        id: folderDialog
        title: "Select Folder"
        onAccepted: {
            var path = ui.urlToPath(selectedFolder.toString())
            folderField.text = path
            fieldItem.pushValue(path)
            fieldItem.commitValue(path)
        }
    }
}

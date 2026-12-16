import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root

    property string resultText: ""
    property string resultColor: "Mauve"
    property int resultWidth: 0
    property int resultHeight: 185
    property string resultKind: "text"
    property string resultFit: "contain"

    readonly property bool widthFills: resultWidth <= 0
    readonly property bool fillsHeight: resultHeight <= 0
    readonly property bool imageMode: resultKind === "image"

    implicitWidth: widthFills ? 0 : resultWidth
    Layout.preferredWidth: widthFills ? 0 : resultWidth
    Layout.fillWidth: widthFills
    implicitHeight: fillsHeight ? 120 : resultHeight
    Layout.preferredHeight: implicitHeight
    Layout.fillHeight: fillsHeight
    radius: 6
    color: ThemeColors.palette.surface0
    border.width: 1
    border.color: ThemeColors.palette.surface1
    clip: true

    ToolImage {
        anchors.fill: parent
        anchors.margins: 4
        visible: root.imageMode
        showFrame: false
        source: root.imageMode ? root.resultText : ""
        placeholder: root.resultText && root.resultText !== "" ? "Loading image..." : "No image"
        fit: root.resultFit || "contain"
    }

    AppScrollView {
        visible: !root.imageMode
        anchors.fill: parent
        anchors.margins: 4

        TextArea {
            text: root.resultText
            readOnly: true
            wrapMode: TextArea.Wrap
            color: ThemeColors.palette[(root.resultColor || "mauve").toLowerCase()]
                || ThemeColors.palette.text
            font.family: bodyFont
            font.pixelSize: 16
            selectByMouse: true
            background: null
            width: Math.max(0, root.width - 16)
        }
    }
}

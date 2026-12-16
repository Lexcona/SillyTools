import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root

    property string resultText: ""
    property string resultColor: "Mauve"
    property int resultHeight: 185

    implicitHeight: resultHeight
    Layout.preferredHeight: resultHeight
    radius: 6
    color: ThemeColors.palette.surface0
    border.width: 1
    border.color: ThemeColors.palette.surface1
    clip: true

    AppScrollView {
        anchors.fill: parent
        anchors.margins: 4

        TextArea {
            text: root.resultText
            readOnly: true
            wrapMode: TextArea.Wrap
            color: ThemeColors.palette[(root.resultColor || "mauve").toLowerCase()]
                || ThemeColors.palette.text
            font.family: bodyFont
            font.pixelSize: 15
            selectByMouse: true
            background: null
            width: Math.max(0, root.width - 16)
        }
    }
}

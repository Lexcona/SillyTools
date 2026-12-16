import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Button {
    id: control

    property bool fillWidth: false

    Layout.fillWidth: fillWidth
    implicitHeight: 30
    implicitWidth: fillWidth ? 120 : Math.max(90, labelText.implicitWidth + 24)
    font.family: bodyFont
    font.pixelSize: 16
    padding: 0
    leftPadding: 8
    rightPadding: 8

    background: Rectangle {
        radius: 6
        color: control.down
            ? ThemeColors.palette.overlay0
            : (control.hovered ? ThemeColors.palette.surface2 : ThemeColors.palette.surface1)
        border.width: 1
        border.color: ThemeColors.palette.surface2
    }

    contentItem: Text {
        id: labelText
        text: control.text
        color: ThemeColors.palette.text
        font: control.font
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
}

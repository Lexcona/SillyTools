import QtQuick
import QtQuick.Layouts

Rectangle {
    id: card

    property var tool: ({})

    signal activated()

    implicitHeight: Math.max(110, contentColumn.implicitHeight + 32)
    height: implicitHeight
    radius: 16
    color: cardMouse.containsMouse
        ? ThemeColors.palette.surface1
        : ThemeColors.palette.surface0
    border.width: 2
    border.color: ThemeColors.palette.mauve
    clip: true

    Behavior on color {
        ColorAnimation { duration: 100 }
    }

    ColumnLayout {
        id: contentColumn

        anchors.fill: parent
        anchors.margins: 16
        spacing: 6

        Text {
            text: card.tool.name || ""
            color: cardMouse.containsMouse
                ? ThemeColors.palette.mauve
                : ThemeColors.palette.text
            font.family: bodyFont
            font.pixelSize: 18
            wrapMode: Text.Wrap
            Layout.fillWidth: true
        }

        Text {
            visible: text !== ""
            text: card.tool.description || ""
            color: ThemeColors.palette.subtext0
            font.family: bodyFont
            font.pixelSize: 15
            wrapMode: Text.Wrap
            maximumLineCount: 3
            elide: Text.ElideRight
            Layout.fillWidth: true
        }
    }

    MouseArea {
        id: cardMouse

        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: card.activated()
    }
}

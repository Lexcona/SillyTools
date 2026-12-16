import QtQuick
import QtQuick.Controls

ScrollBar {
    id: control

    implicitWidth: 8
    implicitHeight: 8
    minimumSize: 0.08
    padding: 2
    enabled: control.size < 1.0
    visible: control.size < 1.0

    contentItem: Rectangle {
        implicitWidth: 5
        implicitHeight: 5
        radius: width / 2
        color: control.pressed
            ? ThemeColors.palette.mauve
            : (control.hovered ? ThemeColors.palette.overlay1 : ThemeColors.palette.surface2)
        opacity: control.size < 1.0 || control.active || control.hovered ? 1.0 : 0.0

        Behavior on opacity {
            NumberAnimation { duration: 100 }
        }
    }

    background: Rectangle {
        implicitWidth: 8
        color: ThemeColors.palette.surface0
        radius: 4
        opacity: control.size < 1.0 || control.active || control.hovered ? 0.7 : 0.0

        Behavior on opacity {
            NumberAnimation { duration: 100 }
        }
    }
}

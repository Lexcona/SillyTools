import QtQuick
import QtQuick.Effects

Item {
    id: root

    property string source: ""
    property color color: ThemeColors.palette.text
    property int size: 16
    property alias status: image.status

    implicitWidth: size
    implicitHeight: size

    Image {
        id: image

        anchors.fill: parent
        source: root.source
        sourceSize: Qt.size(root.size, root.size)
        fillMode: Image.PreserveAspectFit
        smooth: true
        visible: root.source !== ""
        layer.enabled: root.source !== ""
        layer.effect: MultiEffect {
            colorization: 1.0
            colorizationColor: root.color
        }
    }
}

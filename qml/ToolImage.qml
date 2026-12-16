import QtQuick

Rectangle {
    id: root

    property string source: ""
    property string placeholder: ""
    property string fit: "contain"  // contain | cover | fill
    property bool showFrame: true
    property color frameColor: ThemeColors.palette.surface0
    property color frameBorderColor: ThemeColors.palette.surface1

    readonly property bool ready: image.status === Image.Ready
    readonly property string statusText: {
        if (!root.source || root.source === "") {
            return root.placeholder !== "" ? root.placeholder : "No image"
        }
        if (image.status === Image.Loading) {
            return "Loading image..."
        }
        if (image.status === Image.Error) {
            return "Could not load image"
        }
        return root.placeholder !== "" ? root.placeholder : "No image"
    }

    radius: 6
    color: showFrame ? frameColor : "transparent"
    border.width: showFrame ? 1 : 0
    border.color: frameBorderColor
    clip: true

    Image {
        id: image

        anchors.fill: parent
        anchors.margins: root.showFrame ? 4 : 0
        source: root.visible && root.source && root.source !== "" ? ui.imageUrl(root.source) : ""
        asynchronous: true
        cache: false
        fillMode: root.fit === "cover"
            ? Image.PreserveAspectCrop
            : (root.fit === "fill" ? Image.Stretch : Image.PreserveAspectFit)
        horizontalAlignment: Image.AlignHCenter
        verticalAlignment: Image.AlignVCenter
        visible: root.ready
    }

    Text {
        anchors.fill: parent
        anchors.margins: 12
        visible: !root.ready
        text: root.statusText
        color: ThemeColors.palette.overlay1
        font.family: bodyFont
        font.pixelSize: 16
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        wrapMode: Text.Wrap
        elide: Text.ElideRight
    }
}

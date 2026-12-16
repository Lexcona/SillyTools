import QtQuick
import QtQuick.Controls

ScrollView {
    id: control

    clip: true
    contentWidth: availableWidth
    wheelEnabled: contentHeight < 0 || contentHeight > availableHeight
    ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
    ScrollBar.vertical: AppScrollBar {
        parent: control
        x: control.mirrored ? 0 : control.width - width
        y: control.topPadding
        height: control.availableHeight
    }
}

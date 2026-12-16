import QtQuick

AppButton {
    id: control

    property var actionData: ({})

    text: actionData && actionData.label ? actionData.label : ""
    fillWidth: actionData ? actionData.fullWidth === true : false
}

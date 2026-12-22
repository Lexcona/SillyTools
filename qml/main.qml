import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Window {
    id: root

    width: 1335
    height: 720
    minimumWidth: 900
    minimumHeight: 600
    visible: true
    title: "Silly Tools :3"
    color: ThemeColors.palette.base

    readonly property var categories: registry
    property int currentCategory: 0
    property string currentToolId: ""

    readonly property var currentCategoryData:
        currentCategory >= 0 && currentCategory < categories.length
            ? categories[currentCategory]
            : null
    readonly property string currentText:
        currentCategoryData && currentCategoryData.text ? currentCategoryData.text : ""
    readonly property var currentTools:
        currentCategoryData ? currentCategoryData.tools : []
    readonly property var currentToolData: {
        if (currentToolId === "" || !currentCategoryData) {
            return null
        }
        var tools = currentCategoryData.tools || []
        for (var i = 0; i < tools.length; i++) {
            if (tools[i].id === currentToolId) {
                return tools[i]
            }
        }
        return null
    }
    readonly property bool detailFillsHeight: {
        var tool = currentToolData
        if (!tool) {
            return false
        }
        var results = tool.results || (tool.result ? [tool.result] : [])
        if (results.length > 0) {
            var inRow = tool.resultsInRow === true
            var anyFill = false
            var allFill = true
            for (var r = 0; r < results.length; r++) {
                if (results[r].height <= 0) {
                    anyFill = true
                } else {
                    allFill = false
                }
            }
            if (inRow ? allFill : anyFill) {
                return true
            }
        }
        var rows = tool.rows || []
        for (var i = 0; i < rows.length; i++) {
            var fields = rows[i].fields || []
            for (var j = 0; j < fields.length; j++) {
                if (fields[j].height === 0) {
                    return true
                }
            }
        }
        return false
    }

    function selectCategory(index) {
        currentCategory = index
        currentToolId = ""
        contentScroll.contentItem.contentY = 0
    }

    function openTool(toolId) {
        currentToolId = toolId
        contentScroll.contentItem.contentY = 0
    }

    function closeTool() {
        currentToolId = ""
        contentScroll.contentItem.contentY = 0
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            Layout.preferredWidth: Math.round(root.width / 4)
            Layout.fillHeight: true
            color: ThemeColors.palette.mantle
            radius: 12
            topLeftRadius: 0
            bottomLeftRadius: 0

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 12
                spacing: 4

                Text {
                    text: "Silly Tools :3"
                    color: ThemeColors.palette.text
                    font.family: titleFont
                    font.pixelSize: 17
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.Wrap
                    Layout.fillWidth: true
                    Layout.topMargin: 8
                    Layout.bottomMargin: 12
                }

                Repeater {
                    model: root.categories

                    delegate: Button {
                        id: categoryButton

                        readonly property bool selected: root.currentCategory === index
                        readonly property color foreground: categoryButton.hovered
                            ? ThemeColors.palette.base
                            : (categoryButton.selected
                                ? ThemeColors.palette.mauve
                                : ThemeColors.palette.text)

                        Layout.fillWidth: true
                        Layout.preferredHeight: 34
                        text: modelData.name
                        font.family: bodyFont
                        font.pixelSize: 16
                        padding: 0
                        leftPadding: 10
                        rightPadding: 10
                        hoverEnabled: true

                        background: Rectangle {
                            radius: 12
                            color: categoryButton.hovered
                                ? ThemeColors.palette.mauve
                                : "transparent"

                            Behavior on color {
                                ColorAnimation { duration: 100 }
                            }
                        }

                        contentItem: Row {
                            spacing: 8

                            AppIcon {
                                anchors.verticalCenter: parent.verticalCenter
                                size: 16
                                color: categoryButton.foreground
                                source: modelData.icon && modelData.icon !== ""
                                    ? ui.assetUrl(modelData.icon)
                                    : ""
                            }

                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: categoryButton.text
                                color: categoryButton.foreground
                                font: categoryButton.font
                                verticalAlignment: Text.AlignVCenter
                                elide: Text.ElideRight
                            }
                        }

                        onClicked: root.selectCategory(index)
                    }
                }

                Item {
                    Layout.fillHeight: true
                }
            }
        }

        AppScrollView {
            id: contentScroll

            Layout.fillWidth: true
            Layout.fillHeight: true
            contentHeight: contentColumn.implicitHeight + 24

            Item {
                width: contentScroll.availableWidth
                height: root.detailFillsHeight
                    ? Math.max(contentColumn.implicitHeight + 24, contentScroll.height)
                    : contentColumn.implicitHeight + 24

                ColumnLayout {
                    id: contentColumn

                    x: 12
                    y: 12
                    width: parent.width - 24
                    height: root.detailFillsHeight
                        ? parent.height - 24
                        : contentColumn.implicitHeight
                    spacing: 12

                    ColumnLayout {
                        id: categoryView

                        visible: root.currentToolId === ""
                        Layout.fillWidth: true
                        spacing: 12

                        Text {
                            visible: root.currentText !== ""
                            text: root.currentText
                            color: ThemeColors.palette.text
                            font.family: bodyFont
                            font.pixelSize: 20
                            wrapMode: Text.Wrap
                            lineHeight: 1.2
                            Layout.fillWidth: true
                        }

                        Flow {
                            id: toolFlow

                            visible: root.currentTools.length > 0
                            Layout.fillWidth: true
                            Layout.preferredHeight: implicitHeight
                            spacing: 12

                            Repeater {
                                model: root.currentTools

                                delegate: ToolCard {
                                    width: modelData.width === 0 || toolFlow.width < 700
                                        ? toolFlow.width
                                        : Math.floor((toolFlow.width - toolFlow.spacing) / 2)
                                    tool: modelData
                                    onActivated: root.openTool(modelData.id)
                                }
                            }
                        }
                    }

                    Loader {
                        id: toolLoader

                        visible: active
                        active: root.currentToolId !== ""
                        sourceComponent: toolDetailComponent
                        Layout.fillWidth: true
                        Layout.fillHeight: active && root.detailFillsHeight
                        Layout.preferredHeight: active && item ? item.implicitHeight : 0
                    }
                }
            }
        }
    }

    Component {
        id: toolDetailComponent

        ToolDetail {
            tool: root.currentToolData
            onBack: root.closeTool()
        }
    }

    StartupSplash {
        id: startupSplash
        gifSource: startupConfig && startupConfig.gif ? ui.imageUrl(startupConfig.gif) : ""
        soundSource: startupConfig && startupConfig.sound ? ui.assetUrl(startupConfig.sound) : ""
        soundDelayMs: startupConfig && startupConfig.soundDelayMs !== undefined ? startupConfig.soundDelayMs : 0
        introDuration: startupConfig && startupConfig.introMs !== undefined ? startupConfig.introMs : 600
        holdDuration: startupConfig && startupConfig.holdMs !== undefined ? startupConfig.holdMs : 1200
        outroDuration: startupConfig && startupConfig.outroMs !== undefined ? startupConfig.outroMs : 600
        animationMode: startupConfig && startupConfig.animation ? startupConfig.animation : "fade"
        spinDegrees: startupConfig && startupConfig.spinDegrees !== undefined ? startupConfig.spinDegrees : 360
        closeOnClick: startupConfig && startupConfig.closeOnClick !== undefined ? startupConfig.closeOnClick : false
        autoStart: startupConfig ? startupConfig.enabled !== false : false
    }
}

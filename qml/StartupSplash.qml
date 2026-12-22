import QtQuick
import QtMultimedia

Item {
    id: splash

    // Configuration
    property string gifSource: ""
    property string soundSource: ""
    property int soundDelayMs: 0
    property int introDuration: 600
    property int holdDuration: 1200
    property int outroDuration: 600
    // "fade" = fade in/out, "spinFade" = spin + fade in/out
    property string animationMode: "fade"
    property real spinDegrees: 360
    property color backdropColor: ThemeColors.palette.base
    property real backdropOpacity: 1.0
    property bool autoStart: true
    property bool closeOnClick: false

    signal finished()

    anchors.fill: parent
    visible: internal.active
    opacity: 0
    z: 9999

    QtObject {
        id: internal
        property bool active: false
        property bool soundPlayed: false
    }

    function start() {
        outroAnim.stop()
        introAnim.stop()
        holdTimer.stop()
        soundTimer.stop()
        player.stop()

        if (splash.gifSource === "" && splash.soundSource === "") {
            internal.active = false
            splash.opacity = 0
            splash.finished()
            return
        }

        internal.active = true
        internal.soundPlayed = false
        splash.opacity = 0
        content.rotation = splash.animationMode === "spinFade" ? -splash.spinDegrees : 0
        content.scale = splash.animationMode === "spinFade" ? 0.65 : 0.92
        content.opacity = 0
        introAnim.start()
    }

    function skip() {
        if (!internal.active)
            return
        outroAnim.stop()
        introAnim.stop()
        holdTimer.stop()
        soundTimer.stop()
        player.stop()
        outroAnim.start()
    }

    function playSound() {
        if (internal.soundPlayed || splash.soundSource === "")
            return
        internal.soundPlayed = true
        player.stop()
        player.position = 0
        player.play()
    }

    // Blocks interaction with the app underneath while the splash is visible.
    MouseArea {
        anchors.fill: parent
        enabled: splash.visible
        onClicked: {
            if (splash.closeOnClick)
                splash.skip()
        }
    }

    Rectangle {
        id: backdrop
        anchors.fill: parent
        color: splash.backdropColor
        opacity: splash.backdropOpacity
    }

    Item {
        id: content
        anchors.centerIn: parent
        width: gif.width
        height: gif.height
        opacity: 0
        scale: 1.0
        rotation: 0

        AnimatedImage {
            id: gif
            anchors.centerIn: parent
            source: splash.gifSource
            fillMode: Image.PreserveAspectFit
            playing: splash.visible
            asynchronous: true
            width: implicitWidth > 0 ? Math.min(implicitWidth, splash.width * 0.55) : Math.min(320, splash.width * 0.55)
            height: implicitHeight > 0 ? Math.min(implicitHeight, splash.height * 0.55) : Math.min(320, splash.height * 0.55)
        }
    }

    MediaPlayer {
        id: player
        source: splash.soundSource
        audioOutput: AudioOutput {
            volume: 1.0
        }
    }

    Timer {
        id: soundTimer
        interval: Math.max(0, splash.soundDelayMs)
        repeat: false
        onTriggered: splash.playSound()
    }

    Timer {
        id: holdTimer
        interval: Math.max(0, splash.holdDuration)
        repeat: false
        onTriggered: outroAnim.start()
    }

    SequentialAnimation {
        id: introAnim

        ParallelAnimation {
            NumberAnimation {
                target: splash
                property: "opacity"
                from: 0
                to: 1
                duration: splash.introDuration
                easing.type: Easing.OutCubic
            }
            NumberAnimation {
                target: content
                property: "opacity"
                from: 0
                to: 1
                duration: splash.introDuration
                easing.type: Easing.OutCubic
            }
            NumberAnimation {
                target: content
                property: "rotation"
                from: splash.animationMode === "spinFade" ? -splash.spinDegrees : 0
                to: 0
                duration: splash.introDuration
                easing.type: Easing.OutCubic
            }
            NumberAnimation {
                target: content
                property: "scale"
                from: splash.animationMode === "spinFade" ? 0.65 : 0.92
                to: 1.0
                duration: splash.introDuration
                easing.type: Easing.OutCubic
            }
        }

        ScriptAction {
            script: {
                if (splash.soundDelayMs <= 0)
                    splash.playSound()
                else
                    soundTimer.restart()
                holdTimer.restart()
            }
        }
    }

    SequentialAnimation {
        id: outroAnim

        ParallelAnimation {
            NumberAnimation {
                target: splash
                property: "opacity"
                to: 0
                duration: splash.outroDuration
                easing.type: Easing.InCubic
            }
            NumberAnimation {
                target: content
                property: "opacity"
                to: 0
                duration: splash.outroDuration
                easing.type: Easing.InCubic
            }
            NumberAnimation {
                target: content
                property: "rotation"
                to: splash.animationMode === "spinFade" ? splash.spinDegrees : 0
                duration: splash.outroDuration
                easing.type: Easing.InCubic
            }
            NumberAnimation {
                target: content
                property: "scale"
                to: splash.animationMode === "spinFade" ? 0.65 : 0.92
                duration: splash.outroDuration
                easing.type: Easing.InCubic
            }
        }

        ScriptAction {
            script: {
                internal.active = false
                splash.finished()
            }
        }
    }

    Component.onCompleted: {
        if (splash.autoStart)
            splash.start()
    }
}

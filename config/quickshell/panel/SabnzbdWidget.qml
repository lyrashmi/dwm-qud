import QtQuick
import Quickshell
import Quickshell.Io
import qs.core

Item {
    id: root
    required property var panel
    required property real available
    property var job: ({})
    readonly property int gap: Math.max(2, Math.min(4, Theme.barCompactSpacing))
    readonly property int fixedWidth: Math.ceil(icon.implicitWidth + rate.implicitWidth + percent.implicitWidth + gap * 2)
    implicitWidth: Math.max(0, Math.min(Math.floor(available), Math.max(120, Math.min(150, Theme.panelScaledSize(140)))))
    implicitHeight: Theme.barPillHeight
    visible: enabled && !!job.name && implicitWidth >= fixedWidth
    clip: true

    Timer {
        running: root.enabled
        triggeredOnStart: true
        repeat: true
        interval: root.job.name ? 2000 : 10000
        onTriggered: if (!query.running) query.running = true
    }

    Process {
        id: query
        command: ["python3", decodeURIComponent(Qt.resolvedUrl("sabnzbd.py").toString().slice(7))]
        stdout: StdioCollector {
            onStreamFinished: {
                try { root.job = JSON.parse(this.text); }
                catch (error) { root.job = ({}); }
            }
        }
    }

    UiText {
        id: icon
        anchors.verticalCenter: parent.verticalCenter
        text: "󰇚"
        font.pixelSize: Theme.panelScaledFontSize(14, 8)
    }
    UiText {
        id: rate
        anchors.left: icon.right
        anchors.leftMargin: root.gap
        anchors.verticalCenter: parent.verticalCenter
        text: root.job.speed || ""
    }
    UiText {
        anchors.left: rate.right
        anchors.leftMargin: root.gap
        anchors.verticalCenter: parent.verticalCenter
        width: Math.max(0, Math.min(root.width - root.fixedWidth - root.gap, metrics.advanceWidth("Ubuntu-22.04")))
        text: root.job.name || ""
        textFormat: Text.PlainText
        maximumLineCount: 1
        elide: Text.ElideRight
        FontMetrics { id: metrics; font: rate.font }
    }
    UiText {
        id: percent
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        text: root.job.progress || ""
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: Qt.openUrlExternally(root.job.url)
        hoverEnabled: true
    }
    PopupWindow {
        visible: root.visible && mouse.containsMouse
        anchor.window: root.panel
        anchor.rect.x: Math.max(0, Math.min(root.panel.width - width,
            root.mapToItem(root.panel.contentItem, root.width, 0).x - width))
        anchor.rect.y: Theme.barPanelHeight
        implicitWidth: Math.min(360, root.panel.width)
        implicitHeight: details.implicitHeight + 16
        color: Theme.transparent
        mask: Region {}
        PanelPill {
            anchors.fill: parent
            UiText {
                id: details
                anchors.centerIn: parent
                width: parent.width - 24
                text: root.job.details || ""
                textFormat: Text.PlainText
                wrapMode: Text.Wrap
                color: Theme.textStrong
                font.pixelSize: Theme.smallFontSize
            }
        }
    }
}

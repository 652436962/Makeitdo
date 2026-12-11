#!/usr/bin/env python3
"""
把 layout.confirmed.json 转成 Qt 6 (Qt Quick / QML) 项目骨架。

用法：
    python3 layout_to_qml.py <layout.json> <输出目录> [--name 项目名] [--check]

示例：
    python3 layout_to_qml.py layouts/main.json ./build_out --name DeviceMonitor

输出：
    <输出目录>/
        CMakeLists.txt
        main.cpp
        Main.qml
        README.txt

说明：
    - 生成的是可编译的骨架，表格、列表、图表用可运行的占位实现，
      在 QML 里以 TODO 注释标注替换点。
    - 坐标忠实还原 layout.json 的绝对定位，窗口固定为设计尺寸。
    - 需要本机安装 Qt 6.2+（建议 6.5+，含 Core / Quick / QuickControls2）。
"""

import argparse
import json
import os
import sys

from layout_spec import (
    VALID_CHART_KINDS, geom, num, props_of, style_of, validate_layout,
)

ALIGN = {
    "left": "Text.AlignLeft",
    "center": "Text.AlignHCenter",
    "right": "Text.AlignRight",
}


def q(value):
    """QML 字符串字面量；JSON 字符串同时是合法的 QML 双引号字符串。"""
    text = "" if value is None else str(value)
    return json.dumps(text, ensure_ascii=False)


def pos_props(widget):
    """只输出几何属性，适用于所有 QML 可视项。"""
    x, y, width, height = geom(widget)
    return "        x: %d; y: %d\n        width: %d; height: %d" % (x, y, width, height)


def rect_props(widget):
    """几何 + 背景色 + 圆角 + 边框，仅适用于 Rectangle 系组件。"""
    style = style_of(widget)
    lines = [pos_props(widget)]
    lines.append("        color: %s" % q(style["bg"]))
    if style["radius"]:
        lines.append("        radius: %d" % style["radius"])
    if style["border"] != "transparent":
        lines.append("        border.color: %s" % q(style["border"]))
        lines.append("        border.width: 1")
    return "\n".join(lines)


def field_bg(widget):
    """Controls 组件的 background Rectangle，避免给非 Rectangle 赋 color/radius。"""
    style = style_of(widget)
    return "\n".join([
        "        background: Rectangle {",
        "            color: %s" % q(style["bg"]),
        "            radius: %d" % style["radius"],
        "            border.color: %s" % q(style["border"]),
        "            border.width: %s" % (1 if style["border"] != "transparent" else 0),
        "        }",
    ])


def render_chart(widget, note):
    style = style_of(widget)
    props = props_of(widget)
    kind = props.get("kind", "line")
    if kind not in VALID_CHART_KINDS:
        kind = "line"
    series = max(1, min(8, num(props.get("series"), 2)))
    title = widget.get("text") or "趋势图"
    colors = [style["color"], "#16a34a", "#dc2626", "#d97706"]
    color_list = ", ".join(q(color) for color in colors)
    lines = [
        note + "  TODO: 用真实数据替换 Canvas 中的示例图形",
        "    Rectangle {",
        "        objectName: %s" % q(widget["id"]),
        rect_props(widget),
        "        clip: true",
        "        Label {",
        "            x: 10; y: 6",
        "            width: parent.width - 20; height: 18",
        "            text: %s" % q(title + "  (" + kind + " 占位)"),
        "            color: %s" % q(style["color"]),
        "            font.pixelSize: %d" % max(10, style["fontSize"] - 2),
        "            elide: Text.ElideRight",
        "        }",
        "        Canvas {",
        "            anchors.fill: parent",
        "            anchors.topMargin: 26",
        "            onPaint: {",
        "                var ctx = getContext('2d');",
        "                ctx.clearRect(0, 0, width, height);",
        "                var padL = 10, padR = 10, padT = 8, padB = 14;",
        "                var plotW = width - padL - padR;",
        "                var plotH = height - padT - padB;",
        "                if (plotW <= 0 || plotH <= 0) return;",
        "                ctx.strokeStyle = '#e5e7eb';",
        "                ctx.lineWidth = 1;",
        "                for (var g = 0; g <= 4; g++) {",
        "                    var gy = padT + plotH * g / 4;",
        "                    ctx.beginPath();",
        "                    ctx.moveTo(padL, gy);",
        "                    ctx.lineTo(width - padR, gy);",
        "                    ctx.stroke();",
        "                }",
        "                var colors = [" + color_list + "];",
    ]

    if kind == "gauge":
        lines += [
            "                var cx = width / 2, cy = height / 2 + 6;",
            "                var rr = Math.min(width, height) / 2 - 22;",
            "                ctx.lineWidth = 12;",
            "                ctx.strokeStyle = '#e5e7eb';",
            "                ctx.beginPath();",
            "                ctx.arc(cx, cy, rr, Math.PI * 0.75, Math.PI * 2.25);",
            "                ctx.stroke();",
            "                ctx.strokeStyle = colors[0];",
            "                ctx.beginPath();",
            "                ctx.arc(cx, cy, rr, Math.PI * 0.75, Math.PI * 1.55);",
            "                ctx.stroke();",
        ]
    else:
        lines += [
            "                for (var si = 0; si < %d; si++) {" % series,
            "                    var color = colors[si < colors.length ? si : 0];",
            "                    var n = 96;",
            "                    var pts = [];",
            "                    for (var i = 0; i <= n; i++) {",
            "                        var px = padL + plotW * i / n;",
            "                        var py = padT + plotH * (0.5 + 0.32 * Math.sin(i / 9 + si * 1.7));",
            "                        pts.push([px, py]);",
            "                    }",
        ]
        if kind == "area":
            lines += [
                "                    ctx.beginPath();",
                "                    ctx.moveTo(pts[0][0], padT + plotH);",
                "                    for (var j = 0; j < pts.length; j++) ctx.lineTo(pts[j][0], pts[j][1]);",
                "                    ctx.lineTo(pts[pts.length - 1][0], padT + plotH);",
                "                    ctx.closePath();",
                "                    ctx.fillStyle = color;",
                "                    ctx.globalAlpha = 0.14;",
                "                    ctx.fill();",
                "                    ctx.globalAlpha = 1;",
            ]
        lines += [
            "                    ctx.beginPath();",
            "                    ctx.moveTo(pts[0][0], pts[0][1]);",
            "                    for (var k = 1; k < pts.length; k++) ctx.lineTo(pts[k][0], pts[k][1]);",
            "                    ctx.strokeStyle = color;",
            "                    ctx.lineWidth = 2;",
            "                    ctx.stroke();",
            "                }",
        ]

    lines += [
        "            }",
        "            onWidthChanged: requestPaint()",
        "            onHeightChanged: requestPaint()",
        "        }",
        "    }", "",
    ]
    return "\n".join(lines)


def render_widget(widget):
    wtype = widget["type"]
    wid = widget["id"]
    text = q(widget.get("text", ""))
    style = style_of(widget)
    note = "    // %s  (%s)" % (wid, wtype)

    if wtype in ("panel", "divider"):
        return "\n".join([note, "    Rectangle {",
                          "        objectName: %s" % q(wid),
                          rect_props(widget), "    }", ""])

    if wtype == "label":
        return "\n".join([note, "    Label {",
                          "        objectName: %s" % q(wid),
                          pos_props(widget),
                          "        text: %s" % text,
                          "        color: %s" % q(style["color"]),
                          "        font.pixelSize: %d" % style["fontSize"],
                          "        horizontalAlignment: %s" % ALIGN.get(style["align"], ALIGN["left"]),
                          "        verticalAlignment: Text.AlignVCenter",
                          "    }", ""])

    if wtype == "button":
        return "\n".join([
            note, "    Button {",
            "        objectName: %s" % q(wid), pos_props(widget),
            "        text: %s" % text,
            "        padding: 0",
            "        background: Rectangle {",
            "            color: parent.down ? Qt.darker(%s, 1.15) : (parent.hovered ? Qt.lighter(%s, 1.08) : %s)"
            % (q(style["bg"]), q(style["bg"]), q(style["bg"])),
            "            radius: %d" % style["radius"],
            "            border.color: %s" % q(style["border"]),
            "            border.width: %s" % (1 if style["border"] != "transparent" else 0),
            "        }",
            "        contentItem: Text {",
            "            text: parent.text",
            "            color: %s" % q(style["color"]),
            "            font.pixelSize: %d" % style["fontSize"],
            "            horizontalAlignment: %s" % ALIGN.get(style["align"], ALIGN["center"]),
            "            verticalAlignment: Text.AlignVCenter",
            "        }",
            "        onClicked: console.log(%s)" % q("clicked: " + wid),
            "    }", ""])

    if wtype in ("input", "textarea"):
        component = "TextField" if wtype == "input" else "TextArea"
        extra = ("        wrapMode: Text.Wrap" if wtype == "textarea"
                 else "        maximumLength: 256")
        return "\n".join([
            note, "    %s {" % component,
            "        objectName: %s" % q(wid), pos_props(widget),
            "        text: %s" % text,
            "        placeholderText: %s" % q(props_of(widget).get("placeholder", "")),
            extra,
            "        color: %s" % q(style["color"]),
            "        font.pixelSize: %d" % style["fontSize"],
            field_bg(widget),
            "    }", ""])

    if wtype == "checkbox":
        return "\n".join([note, "    CheckBox {",
                          "        objectName: %s" % q(wid), pos_props(widget),
                          "        text: %s" % text,
                          "        checked: %s" % ("true" if props_of(widget).get("checked") else "false"),
                          "    }", ""])

    if wtype == "combobox":
        options = props_of(widget).get("options")
        if not isinstance(options, list) or not all(isinstance(item, str) for item in options):
            options = [widget.get("text", "")]
        model = ", ".join(q(item) for item in options) if options else q("")
        return "\n".join([note + "  TODO: 用实际选项与业务数据替换 model",
                           "    ComboBox {",
                           "        objectName: %s" % q(wid), pos_props(widget),
                           "        model: [ %s ]" % model,
                           "        currentIndex: 0",
                           "    }", ""])

    if wtype == "image":
        return "\n".join([note + "  TODO: 设置 source 为实际图片路径",
                           "    Rectangle {",
                           "        objectName: %s" % q(wid),
                           rect_props(widget),
                           "        Text {",
                           "            anchors.centerIn: parent",
                           "            text: %s" % text,
                           "            color: %s" % q(style["color"]),
                           "            font.pixelSize: %d" % style["fontSize"],
                           "        }",
                           "    }", ""])

    if wtype == "table":
        columns = props_of(widget).get("columns")
        if not isinstance(columns, list) or not all(isinstance(item, str) for item in columns):
            columns = ["列 A", "列 B", "列 C"]
        header = "    ".join(columns) if columns else "列 A    列 B    列 C"
        return "\n".join([
            note + "  TODO: 换成 TableView + 真实 model",
            "    Rectangle {",
            "        objectName: %s" % q(wid), rect_props(widget),
            "        clip: true",
            "        Column {",
            "            anchors.fill: parent",
            "            Repeater {",
            "                model: 4",
            "                Rectangle {",
            "                    width: parent.width; height: 28",
            "                    color: index === 0 ? \"#e5e7eb\" : \"transparent\"",
            "                    Text {",
            "                        anchors.left: parent.left",
            "                        anchors.leftMargin: 8",
            "                        anchors.verticalCenter: parent.verticalCenter",
            "                        text: index === 0 ? %s : (%s + \" \" + index)" % (q(header), text),
            "                        color: %s" % q(style["color"]),
            "                        font.pixelSize: %d" % style["fontSize"],
            "                    }",
            "                }",
            "            }",
            "        }",
            "    }", ""])

    if wtype == "list":
        return "\n".join([
            note + "  TODO: 换成 ListView + 真实 model",
            "    Rectangle {",
            "        objectName: %s" % q(wid), rect_props(widget),
            "        clip: true",
            "        Column {",
            "            anchors.fill: parent",
            "            Repeater {",
            "                model: 4",
            "                Rectangle {",
            "                    width: parent.width; height: 28",
            "                    color: \"transparent\"",
            "                    Text {",
            "                        anchors.left: parent.left",
            "                        anchors.leftMargin: 8",
            "                        anchors.verticalCenter: parent.verticalCenter",
            "                        text: %s + \" \" + (index + 1)" % text,
            "                        color: %s" % q(style["color"]),
            "                        font.pixelSize: %d" % style["fontSize"],
            "                    }",
            "                }",
            "            }",
            "        }",
            "    }", ""])

    if wtype == "progress":
        value = props_of(widget).get("value", 0.38)
        try:
            value = min(1.0, max(0.0, float(value)))
        except (TypeError, ValueError):
            value = 0.38
        return "\n".join([
            note, "    Rectangle {",
            "        objectName: %s" % q(wid), rect_props(widget),
            "        property real value: %.4f" % value,
            "        Rectangle {",
            "            anchors.left: parent.left",
            "            anchors.top: parent.top",
            "            anchors.bottom: parent.bottom",
            "            width: parent.width * parent.value",
            "            color: %s" % q(style["color"]),
            "            radius: %d" % style["radius"],
            "        }",
            "    }", ""])

    if wtype == "chart":
        return render_chart(widget, note)

    return ""


def build_qml(data, title):
    meta = data.get("meta") or {}
    screen = meta.get("screen") or {}
    screen_width = num(screen.get("width"), 1440)
    screen_height = num(screen.get("height"), 900)
    widgets = data["widgets"]

    head = [
        "import QtQuick",
        "import QtQuick.Controls",
        "",
        "// 需要 Qt 6.2+（建议 6.5+）。布局由 layout.confirmed.json 生成。",
        "",
        "ApplicationWindow {",
        "    id: root",
        "    visible: true",
        "    width: %d" % screen_width,
        "    height: %d" % screen_height,
        "    minimumWidth: %d" % screen_width,
        "    minimumHeight: %d" % screen_height,
        "    title: %s" % q(meta.get("name") or title),
        "    color: \"#ffffff\"",
        "",
        "    // 复杂控件见 TODO 注释；业务对象在 main.cpp 中注册后接入。",
        "",
    ]
    body = [render_widget(widget) for widget in widgets]
    tail = ["}", ""]
    return "\n".join(head + body + tail)


def build_cmake(project):
    return """cmake_minimum_required(VERSION 3.16)

project(%s LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS Core Quick QuickControls2)

# Qt 6 的 QML 模块资源前缀策略（消除 QTP0001 警告）
if(POLICY QTP0001)
    qt_policy(SET QTP0001 NEW)
endif()

qt_add_executable(%s
    main.cpp
)

qt_add_qml_module(%s
    URI App
    VERSION 1.0
    QML_FILES Main.qml
)

target_link_libraries(%s PRIVATE
    Qt6::Core
    Qt6::Quick
    Qt6::QuickControls2
)
""" % (project, project, project, project)


def build_main():
    return """#include <QGuiApplication>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QUrl>

int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    QQmlApplicationEngine engine;

    // TODO: 在此注册 C++ 业务对象，例如
    // engine.rootContext()->setContextProperty("backend", &backend);

    const QUrl url(QStringLiteral("qrc:/App/Main.qml"));
    QObject::connect(
        &engine, &QQmlApplicationEngine::objectCreationFailed,
        &app, []() { QCoreApplication::exit(-1); },
        Qt::QueuedConnection);

    engine.load(url);
    return app.exec();
}
"""


def build_readme(project, title, count):
    return """项目：%s
可执行文件：%s
控件数：%d

由 ui-layout-builder 从 layout.confirmed.json 生成。

编译运行（需要 Qt 6.2+，建议 6.5+，含 Core / Quick / QuickControls2）：
    cmake -S . -B build
    cmake --build build
    ./build/%s        # Windows 下为 build\\Debug\\%s.exe

注意：
- 界面坐标忠实还原原型，窗口固定为设计尺寸；需要自适应时按 anchors 规则改写。
- 表格、列表、图表等控件带 TODO 注释，需替换为真实 model / 数据 / 资源。
- 事件目前只打印日志，业务逻辑在 C++ 侧实现后通过信号槽或 contextProperty 接入。
""" % (title, project, count, project, project)


def sanitize_project(name):
    project = "".join(ch if ch.isalnum() else "_" for ch in (name or "")).strip("_")
    return project or "App"


def main():
    parser = argparse.ArgumentParser(description="layout.json → Qt 6 QML 项目骨架")
    parser.add_argument("layout", help="布局 JSON 文件路径")
    parser.add_argument("outdir", nargs="?", help="输出目录（--check 时可省略）")
    parser.add_argument("--name", default=None, help="项目/可执行文件名称（默认取 layout meta.name）")
    parser.add_argument("--check", action="store_true", help="只校验 JSON，不生成文件")
    args = parser.parse_args()

    if not args.check and not args.outdir:
        parser.error("未指定输出目录（或使用 --check 只校验）")

    try:
        with open(args.layout, "r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as error:
        print("读取 JSON 失败：%s" % error, file=sys.stderr)
        return 1

    errors = validate_layout(data)
    if errors:
        print("布局 JSON 校验失败：", file=sys.stderr)
        for error in errors:
            print("  - " + error, file=sys.stderr)
        return 1

    if args.check:
        print("校验通过：%d 个控件，画布 %d×%d。" % (
            len(data["widgets"]),
            num((data.get("meta") or {}).get("screen", {}).get("width"), 1440),
            num((data.get("meta") or {}).get("screen", {}).get("height"), 900),
        ))
        return 0

    title = (data.get("meta") or {}).get("name") or "App"
    project = sanitize_project(args.name or title)

    try:
        os.makedirs(args.outdir, exist_ok=True)
        files = {
            "CMakeLists.txt": build_cmake(project),
            "main.cpp": build_main(),
            "Main.qml": build_qml(data, title),
            "README.txt": build_readme(project, title, len(data["widgets"])),
        }
        for name, content in files.items():
            path = os.path.join(args.outdir, name)
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
            print("生成：" + path)
    except OSError as error:
        print("写文件失败：%s" % error, file=sys.stderr)
        return 1

    print("完成：%d 个控件，Qt 6 项目骨架已生成。" % len(data["widgets"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

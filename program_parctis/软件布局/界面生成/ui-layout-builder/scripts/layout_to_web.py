#!/usr/bin/env python3
"""
把 layout.confirmed.json 转成干净的 Web 页面（HTML + CSS + 原生 JS）。

用法：
    python3 layout_to_web.py <layout.json> <输出目录> [--check]

输出：
    <输出目录>/index.html

适用：
    - 纯 Web 原型/内部工具
    - Electron / Tauri 等桌面壳的渲染层
    - 需要把布局 JSON 变成可交付的静态页面，而不是编辑器副本

说明：
    表格、列表、图表使用可运行的占位实现，并在 HTML 中用 TODO 注释标注。
    页面固定 1440 × 900，控件使用绝对坐标，与 layout.json 像素级一致。
"""

import argparse
import html
import json
import os
import sys

from layout_spec import (
    VALID_CHART_KINDS, geom, num, props_of, style_of, validate_layout,
)

JUSTIFY = {"left": "flex-start", "center": "center", "right": "flex-end"}


def esc(value):
    return html.escape("" if value is None else str(value), quote=True)


def base_style(widget, z_index, extra=""):
    style = style_of(widget)
    x, y, width, height = geom(widget)
    border = "1px solid %s" % style["border"] if style["border"] != "transparent" else "none"
    return (
        "position:absolute;box-sizing:border-box;"
        "left:%dpx;top:%dpx;width:%dpx;height:%dpx;"
        "background:%s;color:%s;font-size:%dpx;border-radius:%dpx;"
        "border:%s;z-index:%d;%s"
    ) % (x, y, width, height, style["bg"], style["color"],
         style["fontSize"], style["radius"], border, z_index, extra)


def placeholder_svg():
    return (
        '<svg width="28" height="28" viewBox="0 0 28 28" fill="none" '
        'stroke="currentColor" stroke-width="1.4" aria-hidden="true">'
        '<rect x="3" y="5" width="22" height="18" rx="2"/>'
        '<path d="M5 18l5-5 4 4 3-3 6 6"/>'
        '<circle cx="18" cy="10" r="1.6" fill="currentColor" stroke="none"/>'
        '</svg>'
    )


def render_widget(widget, z_index):
    wtype = widget["type"]
    wid = widget["id"]
    style = style_of(widget)
    props = props_of(widget)
    text = widget.get("text", "")
    justify = JUSTIFY.get(style["align"], "flex-start")
    common = 'class="el %s" data-id="%s" style="%s"' % (wtype, esc(wid), base_style(widget, z_index))

    if wtype in ("panel", "divider"):
        return '<div %s></div>' % common

    if wtype == "label":
        inner = base_style(
            widget, z_index,
            "display:flex;align-items:center;justify-content:%s;overflow:hidden;white-space:nowrap;" % justify,
        )
        return '<div class="el label" data-id="%s" style="%s">%s</div>' % (esc(wid), inner, esc(text))

    if wtype == "button":
        inner = base_style(
            widget, z_index,
            "display:flex;align-items:center;justify-content:%s;padding:0;font-family:inherit;cursor:pointer;" % justify,
        )
        return '<button type="button" class="el button" data-id="%s" style="%s">%s</button>' % (
            esc(wid), inner, esc(text))

    if wtype == "input":
        inner = base_style(widget, z_index, "padding:0 8px;font-family:inherit;")
        return '<input class="el input" data-id="%s" type="text" value="%s" placeholder="%s" style="%s">' % (
            esc(wid), esc(text), esc(props.get("placeholder", "")), inner)

    if wtype == "textarea":
        inner = base_style(widget, z_index, "padding:6px 8px;font-family:inherit;resize:none;")
        return '<textarea class="el textarea" data-id="%s" placeholder="%s" style="%s">%s</textarea>' % (
            esc(wid), esc(props.get("placeholder", "")), inner, esc(text))

    if wtype == "checkbox":
        checked = " checked" if props.get("checked") else ""
        inner = base_style(
            widget, z_index,
            "display:flex;align-items:center;gap:6px;overflow:hidden;white-space:nowrap;cursor:pointer;",
        )
        return ('<label class="el checkbox" data-id="%s" style="%s">'
                '<input type="checkbox"%s><span>%s</span></label>') % (
                    esc(wid), inner, checked, esc(text))

    if wtype == "combobox":
        options = props.get("options")
        if not isinstance(options, list) or not all(isinstance(item, str) for item in options):
            options = [text or "选项"]
        option_html = "".join('<option>%s</option>' % esc(item) for item in options)
        inner = base_style(widget, z_index, "padding:0 8px;font-family:inherit;")
        return '<select class="el combobox" data-id="%s" style="%s">%s</select>' % (
            esc(wid), inner, option_html)

    if wtype == "image":
        inner = base_style(
            widget, z_index,
            "display:flex;align-items:center;justify-content:center;gap:8px;overflow:hidden;",
        )
        return '<div class="el image" data-id="%s" style="%s">%s<span>%s</span></div>' % (
            esc(wid), inner, placeholder_svg(), esc(text or "图片占位"))

    if wtype == "table":
        columns = props.get("columns")
        if not isinstance(columns, list) or not all(isinstance(item, str) for item in columns):
            columns = ["列 A", "列 B", "列 C"]
        header = "".join("<th>%s</th>" % esc(column) for column in columns)
        rows = []
        for index in range(3):
            cells = "".join(
                "<td>%s</td>" % esc((text or "数据") + " " + str(index + 1) if cell == 0 else "—")
                for cell in range(len(columns))
            )
            rows.append("<tr>%s</tr>" % cells)
        inner = base_style(widget, z_index, "overflow:auto;")
        return ('<div class="el table" data-id="%s" style="%s">'
                '<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>') % (
                    esc(wid), inner, header, "".join(rows))

    if wtype == "list":
        items = props.get("items")
        if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
            items = [(text or "列表项") + " " + str(index + 1) for index in range(4)]
        inner = base_style(widget, z_index, "overflow:auto;")
        rows = "".join(
            '<div class="li" style="height:28px;display:flex;align-items:center;'
            'padding:0 8px;border-bottom:1px solid rgba(148,163,184,.35);'
            'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">%s</div>' % esc(item)
            for item in items
        )
        return '<div class="el list" data-id="%s" style="%s">%s</div>' % (esc(wid), inner, rows)

    if wtype == "progress":
        try:
            value = min(1.0, max(0.0, float(props.get("value", 0.38))))
        except (TypeError, ValueError):
            value = 0.38
        inner = base_style(widget, z_index, "overflow:hidden;")
        return ('<div class="el progress" data-id="%s" style="%s">'
                '<div style="height:100%%;width:%.2f%%;background:%s;border-radius:inherit;"></div>'
                '</div>') % (esc(wid), inner, value * 100, style["color"])

    if wtype == "chart":
        kind = props.get("kind", "line")
        if kind not in VALID_CHART_KINDS:
            kind = "line"
        series = max(1, min(8, num(props.get("series"), 2)))
        title = text or "趋势图"
        line_color = style["color"] if style["color"] != "transparent" else "#2563eb"
        inner = base_style(widget, z_index, "overflow:hidden;")
        chart_title = (
            '<div style="position:absolute;left:10px;top:6px;right:10px;height:18px;'
            'overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:%dpx;'
            'z-index:1;">%s · %s 占位</div>'
        ) % (max(10, style["fontSize"] - 2), esc(title), esc(kind))
        canvas = (
            '<canvas width="%d" height="%d" data-chart-kind="%s" data-chart-series="%d" '
            'data-chart-color="%s" style="position:absolute;left:0;top:0;width:100%%;height:100%%;"></canvas>'
        ) % (geom(widget)[2], geom(widget)[3], esc(kind), series, esc(line_color))
        return '<div class="el chart" data-id="%s" style="%s">%s%s</div>' % (
            esc(wid), inner, chart_title, canvas)

    return '<div %s></div>' % common


def build_html(data):
    meta = data.get("meta") or {}
    screen = meta.get("screen") or {}
    width = num(screen.get("width"), 1440)
    height = num(screen.get("height"), 900)
    title = meta.get("name") or "界面"
    widgets = data["widgets"]

    body = "\n".join(
        "      " + render_widget(widget, index + 1)
        for index, widget in enumerate(widgets)
    )

    return """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<style>
  html,body{margin:0;padding:0;background:#eef2f7;font-family:"Segoe UI","Noto Sans SC","Microsoft YaHei",sans-serif;}
  #stage{position:relative;width:%(width)dpx;height:%(height)dpx;overflow:hidden;background:#ffffff;margin:0 auto;}
  .el{position:absolute;box-sizing:border-box;margin:0;}
  button.el{text-align:inherit;}
  input.el,select.el,textarea.el{outline:none;}
  .table table{width:100%%;border-collapse:collapse;table-layout:fixed;color:inherit;font-size:inherit;}
  .table th,.table td{padding:4px 8px;border-bottom:1px solid rgba(148,163,184,.35);text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
  .table th{font-weight:600;background:rgba(148,163,184,.12);}
  .table tbody tr:last-child td{border-bottom:none;}
  .chart{background:inherit;}
  canvas{display:block;}
  @media (max-width: %(width)dpx){ body{overflow:auto;} }
</style>
</head>
<body>
  <div id="stage">
%(body)s
  </div>
<script>
(function () {
  "use strict";

  document.querySelectorAll("button.el").forEach(function (button) {
    button.addEventListener("click", function () {
      console.log("clicked: " + button.dataset.id);
    });
  });

  function drawCharts() {
    document.querySelectorAll("canvas[data-chart-kind]").forEach(function (canvas) {
      var ctx = canvas.getContext("2d");
      if (!ctx) return;
      var width = canvas.width;
      var height = canvas.height;
      var kind = canvas.dataset.chartKind || "line";
      var series = Math.max(1, Math.min(8, Number(canvas.dataset.chartSeries) || 2));
      var color = canvas.dataset.chartColor || "#2563eb";
      var padL = 12, padR = 12, padT = 28, padB = 16;
      var plotW = width - padL - padR;
      var plotH = height - padT - padB;
      if (plotW <= 0 || plotH <= 0) return;

      ctx.clearRect(0, 0, width, height);
      ctx.lineWidth = 1;
      ctx.strokeStyle = "rgba(148,163,184,.35)";
      for (var grid = 0; grid <= 4; grid++) {
        var gy = padT + plotH * grid / 4;
        ctx.beginPath();
        ctx.moveTo(padL, gy);
        ctx.lineTo(width - padR, gy);
        ctx.stroke();
      }

      var colors = [color, "#16a34a", "#dc2626", "#d97706"];
      if (kind === "gauge") {
        var cx = width / 2;
        var cy = height / 2 + 6;
        var radius = Math.min(width, height) / 2 - 22;
        ctx.lineWidth = 12;
        ctx.strokeStyle = "#e5e7eb";
        ctx.beginPath();
        ctx.arc(cx, cy, radius, Math.PI * 0.75, Math.PI * 2.25);
        ctx.stroke();
        ctx.strokeStyle = colors[0];
        ctx.beginPath();
        ctx.arc(cx, cy, radius, Math.PI * 0.75, Math.PI * 1.55);
        ctx.stroke();
        return;
      }

      for (var si = 0; si < series; si++) {
        var lineColor = colors[si < colors.length ? si : 0];
        var points = [];
        var count = 96;
        for (var i = 0; i <= count; i++) {
          var px = padL + plotW * i / count;
          var py = padT + plotH * (0.5 + 0.32 * Math.sin(i / 9 + si * 1.7));
          points.push([px, py]);
        }
        if (kind === "area") {
          ctx.beginPath();
          ctx.moveTo(points[0][0], padT + plotH);
          points.forEach(function (point) { ctx.lineTo(point[0], point[1]); });
          ctx.lineTo(points[points.length - 1][0], padT + plotH);
          ctx.closePath();
          ctx.fillStyle = lineColor;
          ctx.globalAlpha = 0.14;
          ctx.fill();
          ctx.globalAlpha = 1;
        }
        ctx.beginPath();
        ctx.moveTo(points[0][0], points[0][1]);
        points.slice(1).forEach(function (point) { ctx.lineTo(point[0], point[1]); });
        ctx.strokeStyle = lineColor;
        ctx.lineWidth = 2;
        ctx.stroke();
      }
    });
  }

  drawCharts();
  window.addEventListener("resize", drawCharts);
})();
</script>
</body>
</html>
""" % {
        "title": esc(title),
        "width": width,
        "height": height,
        "body": body,
    }


def sanitize_project(name):
    project = "".join(ch if ch.isalnum() else "_" for ch in (name or "")).strip("_")
    return project or "App"


def main():
    parser = argparse.ArgumentParser(description="layout.json → 干净的 Web 页面")
    parser.add_argument("layout", help="布局 JSON 文件路径")
    parser.add_argument("outdir", nargs="?", help="输出目录（--check 时可省略）")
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

    try:
        os.makedirs(args.outdir, exist_ok=True)
        output = os.path.join(args.outdir, "index.html")
        with open(output, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(build_html(data))
        print("生成：" + output)
    except OSError as error:
        print("写文件失败：%s" % error, file=sys.stderr)
        return 1

    print("完成：%d 个控件，Web 页面已生成。" % len(data["widgets"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

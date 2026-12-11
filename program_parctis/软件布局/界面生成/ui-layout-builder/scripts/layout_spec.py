#!/usr/bin/env python3
"""布局 JSON 的共享 schema、校验和几何/样式辅助函数。

layout_to_qml.py、layout_to_web.py、inject_layout.py 都从这里读取同一套规则，
避免“规范说一套、脚本做另一套”。
"""

import math
import re

SCREEN_W = 1440
SCREEN_H = 900
MIN_SIZE = 16

VALID_TYPES = (
    "panel", "label", "button", "input", "textarea", "checkbox",
    "combobox", "image", "table", "list", "progress", "divider", "chart",
)

VALID_ALIGN = ("left", "center", "right")
VALID_CHART_KINDS = ("line", "area", "bode", "gauge")
# 支持 #rgb / #rrggbb / #rrggbbaa；transparent 是唯一允许的关键字。
COLOR_RE = re.compile(r"^(?:#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}|#[0-9a-fA-F]{8}|transparent)$")


def as_number(value):
    """返回有限浮点数；布尔、空串、NaN、inf 都视为非法。"""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def num(value, default=0):
    number = as_number(value)
    return int(round(number)) if number is not None else default


def style_of(widget):
    style = widget.get("style") or {}
    return {
        "bg": style.get("bg", "#ffffff"),
        "color": style.get("color", "#000000"),
        "fontSize": num(style.get("fontSize"), 14),
        "radius": num(style.get("radius"), 0),
        "border": style.get("border", "transparent"),
        "align": style.get("align", "left"),
    }


def geom(widget):
    return (
        num(widget.get("x")), num(widget.get("y")),
        num(widget.get("w")), num(widget.get("h")),
    )


def props_of(widget):
    props = widget.get("props") or {}
    return props if isinstance(props, dict) else {}


def _check_color(errors, label, style, key):
    if key not in style:
        return
    value = style.get(key)
    if not isinstance(value, str) or not COLOR_RE.match(value.strip()):
        errors.append("%s.style.%s 必须是 #rgb/#rrggbb/#rrggbbaa 或 transparent" % (label, key))


def validate_layout(data):
    """返回错误字符串列表；空列表表示通过。消息带控件 id，方便直接修正。"""
    errors = []

    if not isinstance(data, dict):
        return ["顶层必须是对象"]

    meta = data.get("meta")
    if not isinstance(meta, dict):
        errors.append("缺少 meta 对象")
    else:
        name = meta.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append("meta.name 必须是非空字符串")
        screen = meta.get("screen")
        if not isinstance(screen, dict):
            errors.append("meta.screen 缺失")
        else:
            sw = as_number(screen.get("width"))
            sh = as_number(screen.get("height"))
            if sw is None or sh is None:
                errors.append("meta.screen.width / height 必须是数字")
            elif abs(sw - SCREEN_W) > 1e-6 or abs(sh - SCREEN_H) > 1e-6:
                errors.append("meta.screen 必须为 %d×%d（当前 %g×%g）" % (SCREEN_W, SCREEN_H, sw, sh))

    widgets = data.get("widgets")
    if not isinstance(widgets, list) or not widgets:
        errors.append("widgets 必须是非空数组")
        return errors

    seen = set()
    for index, widget in enumerate(widgets):
        fallback_label = "第 %d 个控件" % (index + 1)
        if not isinstance(widget, dict):
            errors.append("%s 必须是对象" % fallback_label)
            continue

        wid = widget.get("id")
        if not isinstance(wid, str) or not wid.strip():
            label = fallback_label
            errors.append("%s 缺少非空 id" % label)
        else:
            label = "控件 %s" % wid
            if wid in seen:
                errors.append("%s 的 id 重复" % label)
            seen.add(wid)

        wtype = widget.get("type")
        if wtype not in VALID_TYPES:
            errors.append("%s 的 type 非法：%s（合法值：%s）" % (label, wtype, ", ".join(VALID_TYPES)))

        text = widget.get("text", "")
        if not isinstance(text, str):
            errors.append("%s 的 text 必须是字符串" % label)

        geometry = {}
        for key in ("x", "y", "w", "h"):
            value = as_number(widget.get(key))
            if value is None:
                errors.append("%s 缺少数字 %s" % (label, key))
            else:
                geometry[key] = value
        if len(geometry) == 4:
            min_size = 1 if wtype == "divider" else MIN_SIZE
            if geometry["w"] < min_size or geometry["h"] < min_size:
                errors.append("%s 的 w/h 不能小于 %d" % (label, min_size))
            if geometry["x"] < 0 or geometry["y"] < 0:
                errors.append("%s 的 x/y 不能为负" % label)
            if geometry["x"] + geometry["w"] > SCREEN_W + 1e-6:
                errors.append("%s 超出画布右边界（x+w 必须 ≤ %d）" % (label, SCREEN_W))
            if geometry["y"] + geometry["h"] > SCREEN_H + 1e-6:
                errors.append("%s 超出画布下边界（y+h 必须 ≤ %d）" % (label, SCREEN_H))

        style = widget.get("style", {})
        if not isinstance(style, dict):
            errors.append("%s 的 style 必须是对象" % label)
        else:
            for key in ("bg", "color", "border"):
                _check_color(errors, label, style, key)
            if "fontSize" in style:
                font_size = as_number(style.get("fontSize"))
                if font_size is None or font_size <= 0:
                    errors.append("%s 的 style.fontSize 必须是正数" % label)
            if "radius" in style:
                radius = as_number(style.get("radius"))
                if radius is None or radius < 0:
                    errors.append("%s 的 style.radius 必须是非负数" % label)
            if "align" in style and style.get("align") not in VALID_ALIGN:
                errors.append("%s 的 style.align 必须是 left/center/right" % label)

        props = widget.get("props", {})
        if props is None:
            props = {}
        if not isinstance(props, dict):
            errors.append("%s 的 props 必须是对象" % label)
        else:
            if "placeholder" in props and not isinstance(props.get("placeholder"), str):
                errors.append("%s 的 props.placeholder 必须是字符串" % label)
            if wtype == "chart":
                kind = props.get("kind", "line")
                if kind not in VALID_CHART_KINDS:
                    errors.append("%s 的 props.kind 必须是 %s" % (label, "/".join(VALID_CHART_KINDS)))
                if "series" in props:
                    series = as_number(props.get("series"))
                    if series is None or series < 1 or series > 8 or series != int(series):
                        errors.append("%s 的 props.series 必须是 1–8 的整数" % label)
            elif wtype == "progress" and "value" in props:
                value = as_number(props.get("value"))
                if value is None or value < 0 or value > 1:
                    errors.append("%s 的 props.value 必须是 0–1 的数字" % label)
            elif wtype == "table" and "columns" in props:
                columns = props.get("columns")
                if not isinstance(columns, list) or not all(isinstance(c, str) for c in columns):
                    errors.append("%s 的 props.columns 必须是字符串数组" % label)
            elif wtype == "combobox" and "options" in props:
                options = props.get("options")
                if not isinstance(options, list) or not all(isinstance(o, str) for o in options):
                    errors.append("%s 的 props.options 必须是字符串数组" % label)

    return errors

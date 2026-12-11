#!/usr/bin/env python3
"""
把布局 JSON 安全地注入 layout-editor.html 的 INITIAL_LAYOUT 标记区。

用法：
    python3 inject_layout.py <layout.json> <输出.html> [--template 模板.html]

默认模板是同目录的 ../assets/layout-editor.html。

这样不需要在编辑器源码里手写正则，也能避免 JSON 里的 </script> 破坏脚本。
"""

import argparse
import json
import os
import sys

from layout_spec import validate_layout

START_MARKER = "/* INITIAL_LAYOUT_START */"
END_MARKER = "/* INITIAL_LAYOUT_END */"
DEFAULT_TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "assets", "layout-editor.html")


def script_json(data):
    """JSON 放入 HTML <script> 时，把 < 转成 \u003c，防止提前结束脚本。"""
    return json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")


def inject(template_html, data):
    start = template_html.find(START_MARKER)
    if start < 0:
        raise ValueError("模板缺少 %s 标记" % START_MARKER)
    end = template_html.find(END_MARKER, start + len(START_MARKER))
    if end < 0:
        raise ValueError("模板缺少 %s 标记" % END_MARKER)
    block = "%s\nconst INITIAL_LAYOUT = %s;\n%s" % (
        START_MARKER, script_json(data), END_MARKER,
    )
    return template_html[:start] + block + template_html[end + len(END_MARKER):]


def main():
    parser = argparse.ArgumentParser(description="把布局 JSON 注入可编辑 HTML 模板")
    parser.add_argument("layout", help="布局 JSON 文件路径")
    parser.add_argument("out", help="输出 HTML 路径")
    parser.add_argument("--template", default=DEFAULT_TEMPLATE, help="编辑器模板路径")
    args = parser.parse_args()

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

    try:
        with open(args.template, "r", encoding="utf-8") as handle:
            template_html = handle.read()
        output = inject(template_html, data)
        out_dir = os.path.dirname(os.path.abspath(args.out))
        os.makedirs(out_dir, exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(output)
    except (OSError, ValueError) as error:
        print("注入失败：%s" % error, file=sys.stderr)
        return 1

    print("生成：" + args.out)
    print("完成：%d 个控件已写入 INITIAL_LAYOUT。" % len(data["widgets"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

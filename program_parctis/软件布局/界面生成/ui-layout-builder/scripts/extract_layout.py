#!/usr/bin/env python3
"""
从「保存可编辑副本」得到的 HTML 中提取 INITIAL_LAYOUT，写出布局 JSON。

用法：
    python3 extract_layout.py <editor.html> <输出.json>

优先读取 INITIAL_LAYOUT_START / END 标记；旧版编辑器没有标记时回退到
const INITIAL_LAYOUT = ...; 形式。提取后会按同一套规则校验。
"""

import argparse
import json
import re
import sys

from layout_spec import validate_layout

MARKED_RE = re.compile(
    r"/\*\s*INITIAL_LAYOUT_START\s*\*/\s*"
    r"const\s+INITIAL_LAYOUT\s*=\s*(.*?);\s*"
    r"/\*\s*INITIAL_LAYOUT_END\s*\*/",
    re.S,
)
LEGACY_RE = re.compile(r"const\s+INITIAL_LAYOUT\s*=\s*(.*?);\s*\n", re.S)


def extract(html_text):
    match = MARKED_RE.search(html_text)
    if not match:
        match = LEGACY_RE.search(html_text)
    if not match:
        raise ValueError("没有找到 INITIAL_LAYOUT，请确认这是本 skill 的编辑器文件")
    return json.loads(match.group(1))


def main():
    parser = argparse.ArgumentParser(description="从编辑器 HTML 提取布局 JSON")
    parser.add_argument("html", help="编辑器 HTML 文件路径")
    parser.add_argument("out", help="输出 JSON 路径")
    args = parser.parse_args()

    try:
        with open(args.html, "r", encoding="utf-8") as handle:
            html_text = handle.read()
        data = extract(html_text)
    except (OSError, ValueError) as error:
        print("提取失败：%s" % error, file=sys.stderr)
        return 1

    errors = validate_layout(data)
    if errors:
        print("提取到的布局没有通过校验：", file=sys.stderr)
        for error in errors:
            print("  - " + error, file=sys.stderr)
        return 1

    try:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
    except OSError as error:
        print("写文件失败：%s" % error, file=sys.stderr)
        return 1

    print("生成：" + args.out)
    print("完成：%d 个控件。" % len(data["widgets"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

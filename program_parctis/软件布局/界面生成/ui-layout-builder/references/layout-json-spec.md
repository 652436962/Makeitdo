# 布局 JSON 数据结构

这是 HTML 编辑器与代码生成器之间的唯一契约。用户点「导出布局 JSON」得到的就是下面这个结构。

## 顶层结构

```json
{
  "meta": {
    "name": "主界面",
    "screen": { "width": 1440, "height": 900 },
    "version": 1,
    "generator": "ui-layout-builder"
  },
  "widgets": [
    {
      "id": "btn_start",
      "type": "button",
      "text": "开始采集",
      "x": 160, "y": 200, "w": 140, "h": 42,
      "style": {
        "bg": "#2563eb",
        "color": "#ffffff",
        "fontSize": 14,
        "radius": 6,
        "border": "#2563eb",
        "align": "center"
      },
      "props": { "placeholder": "" }
    }
  ]
}
```

## 字段说明

### meta

| 字段 | 类型 | 说明 |
|---|---|---|
| name | string | 页面名称，用于窗口标题、默认项目名和导出文件名；必填 |
| screen.width / height | number | 设计画布尺寸，固定 1440 × 900 |
| version | number | 固定 1 |
| generator | string | 固定 `ui-layout-builder` |

### widget

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| id | string | 是 | 语义化英文下划线命名，如 `btn_start`、`tbl_devices`、`chart_trend`；同一页面内唯一；会变成 QML 的 `objectName` 和 Web 的 `data-id` |
| type | string | 是 | 见下方合法类型表 |
| text | string | 是 | 控件显示文字；容器/进度条/分隔线可为空串；图表用作标题 |
| x / y | number | 是 | 左上角坐标，画布像素，按 8px 网格对齐 |
| w / h | number | 是 | 宽高，普通控件最小 16，`divider` 最小 1；`x+w ≤ 1440`、`y+h ≤ 900` |
| style | object | 是 | 样式对象，见下表；缺省字段使用类型默认值 |
| props | object | 否 | 附加属性，见下表 |

### style

| 字段 | 类型 | 说明 |
|---|---|---|
| bg | string | 背景色，`#rgb` / `#rrggbb` / `#rrggbbaa` 或 `transparent` |
| color | string | 前景/文字色，合法十六进制或 `transparent`；图表用作主曲线色 |
| fontSize | number | 字号像素值，必须为正数 |
| radius | number | 圆角像素值，必须为非负数 |
| border | string | 边框色，合法十六进制或 `transparent`；渲染为 1px 实线 |
| align | string | 内容对齐：`left` / `center` / `right` |

### props

| 字段 | 适用类型 | 说明 |
|---|---|---|
| placeholder | input / textarea | 占位提示 |
| value | progress | 进度值，0–1，默认 0.38 |
| checked | checkbox | 默认是否勾选 |
| options | combobox | 字符串数组；缺省时将 `text` 作为唯一选项 |
| columns | table | 表头列名数组；缺省为“列 A / 列 B / 列 C” |
| items | list | 列表项字符串数组；缺省时用 `text` 生成 4 项 |
| kind | chart | `line` / `area` / `bode` / `gauge`，默认 `line` |
| series | chart | 示例曲线数量，1–8，默认 2 |

## 合法控件类型

| type | 名称 | QML 默认映射 | Web 默认映射 | 典型用途 |
|---|---|---|---|---|
| `panel` | 面板 | `Rectangle` | `div` | 分组容器、卡片、背景分区 |
| `label` | 文本 | `Label` | `div` | 标题、字段说明、状态文字 |
| `button` | 按钮 | `Button` | `button` | 操作入口 |
| `input` | 输入框 | `TextField` | `input` | 单行参数输入 |
| `textarea` | 多行文本 | `TextArea` | `textarea` | 命令编辑、日志输入、备注 |
| `checkbox` | 复选框 | `CheckBox` | `input[type=checkbox]` | 开关选项 |
| `combobox` | 下拉框 | `ComboBox` | `select` | 枚举选择 |
| `image` | 图片 | `Image` / 占位 `Rectangle` | 占位 `div` | 图标、示意图占位 |
| `table` | 表格 | `Rectangle` + 占位行 | `table` | 数据列表、日志表 |
| `list` | 列表 | `Rectangle` + `Repeater` | `div` 列表 | 设备列表、菜单 |
| `progress` | 进度条 | 自绘 `Rectangle` | 自绘 `div` | 任务进度、完成度 |
| `chart` | 图表/波形 | `Rectangle` + `Canvas` 占位 | `canvas` 占位 | 趋势、波形、伯德图、仪表盘 |
| `divider` | 分隔线 | `Rectangle` | `div` | 视觉分组 |

**生成器只接受这 13 种类型。** 遇到未知类型会校验失败并提示具体控件 id；编辑器导入未知类型时会按 `panel` 处理并弹窗提示，不会静默丢弃。

## 校验清单

接收用户发回的 JSON 时逐项检查：

1. 能被 `JSON.parse` 解析。
2. 有 `meta`，`meta.name` 非空，`screen` 的 width=1440、height=900。
3. `widgets` 是数组，且非空。
4. 每个 widget 是对象；`id` 非空且唯一。
5. `type` 在合法类型表内。
6. `x/y/w/h` 是有限数字；普通控件 `w/h >= 16`，`divider` 允许最小 1；`x/y >= 0`，`x+w <= 1440`，`y+h <= 900`。
7. `style` 是对象；颜色字段是合法十六进制或 `transparent`；`fontSize > 0`、`radius >= 0`、`align` 合法。
8. `props` 是对象；`chart.kind`、`chart.series`、`progress.value`、`table.columns`、`combobox.options` 符合上表。

不通过时把具体哪一条错了告诉用户，请其在编辑器里修正后重新导出。

脚本内置同一套校验：

```bash
python3 scripts/layout_to_qml.py layout.json --check
python3 scripts/layout_to_web.py layout.json --check
```

## 坐标换算

- QML：直接使用 `x / y / width / height`（画布即窗口内容区）。
- Web：脚本 `scripts/layout_to_web.py` 已按绝对坐标生成；如手工换算，`left: x/1440*100%`、`top: y/900*100%`、`width: w/1440*100%`、`height: h/900*100%`。
- 若目标窗口尺寸与 1440×900 不同，等比缩放所有坐标，不要只缩放某一维。

## 多页约定

- 每页一个 JSON，建议命名为 `layouts/<page>.json`，例如 `layouts/main.json`、`layouts/settings.json`。
- 每页单独注入编辑器、单独导出、单独生成代码；不要让后一页覆盖前一页的 `layout.confirmed.json`。
- 生成到同一项目时：
  - Qt：每页生成一个页面 QML（例如 `pages/MainPage.qml`），再用 `StackLayout` / `TabBar` 组合。
  - Web / Electron：每页生成一个 `index.html` 到独立目录，或由路由/标签页加载。

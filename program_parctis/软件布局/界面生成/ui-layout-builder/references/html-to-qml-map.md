# HTML / CSS → Qt Quick QML 映射表

阶段 5 使用。目标是把 `layout.confirmed.json` 忠实转成 QML，同时按 Qt 的习惯组织代码。

本 skill 已提供两个生成器：`scripts/layout_to_qml.py`（Qt 6 QML）和 `scripts/layout_to_web.py`（干净的 HTML/CSS/JS，可用于 Web、Electron、Tauri）。两者共用 `scripts/layout_spec.py` 的校验规则；生成前先运行 `--check`。

## 控件映射

| 布局 JSON type | QML 组件 | 关键属性设置 |
|---|---|---|
| `panel` | `Rectangle` | `color: style.bg`、`radius: style.radius`、`border.color / border.width`（border 非 transparent 时 1px） |
| `label` | `Label`（Qt Quick Controls） | `text`、`color`、`font.pixelSize`、`horizontalAlignment` |
| `button` | `Button` | `text`、`onClicked`；配色用 `background: Rectangle {...}` + `contentItem: Text {...}` 覆盖默认样式 |
| `input` | `TextField` | `text`、`placeholderText`、`font.pixelSize`；背景用 `background: Rectangle {...}` |
| `textarea` | `TextArea` | `text`、`placeholderText`、`wrapMode: Text.Wrap` |
| `checkbox` | `CheckBox` | `text`、`checked` |
| `combobox` | `ComboBox` | `model: ListModel {...}`、`currentIndex` |
| `image` | `Image` | `source` 先用占位（`Qt.resolvedUrl`）或 `Rectangle` + `Text` 标注 |
| `table` | `Rectangle` + `Repeater` 占位 | 先生成表头与 3 行示例；标注 `// TODO: 换 TableView + 真实 model` |
| `list` | `Rectangle` + `Repeater` 占位 | 用 `ListModel` 填示例数据；标注 `// TODO: 换 ListView` |
| `progress` | `ProgressBar` 或 `Rectangle` | 需要精确控制填充色时用 `Rectangle` 自绘，`width: parent.width * value`；`value` 来自 `props.value` |
| `chart` | `Rectangle` + `Canvas` 占位 | 绘制网格 + 示例曲线；`props.kind` 为 line/area/bode/gauge，`props.series` 为曲线数；标注 `// TODO: 用真实数据替换` |
| `divider` | `Rectangle` | `height: 2`、`color: style.bg` |

## 样式映射

| CSS / JSON 字段 | QML 写法 |
|---|---|
| `x` / `y` | `x: <值>` / `y: <值>` |
| `w` / `h` | `width: <值>` / `height: <值>` |
| `style.bg` | `color: "#rrggbb"`（`transparent` → `"transparent"`） |
| `style.color` | `color` 或 `contentItem.color` |
| `style.fontSize` | `font.pixelSize: <值>` |
| `style.radius` | `radius: <值>` |
| `style.border` | `border.color: "#rrggbb"` + `border.width: 1` |
| `style.align: left/center/right` | `horizontalAlignment: Text.AlignLeft / AlignHCenter / AlignRight` |
| `props.placeholder` | `placeholderText` |
| `props.value` | 自绘进度条的 `property real value`（0–1） |
| `props.kind` / `props.series` | 图表占位的类型与曲线数；生成器先画示例曲线，真实数据替换 `Canvas` |
| `props.columns` | 表格表头文本；真实项目建议换 `TableView` 的 `columnNames` |
| `props.options` | `ComboBox` 的 `model` 数组 |
| `props.items` | 列表示例条目 |
| `props.checked` | `CheckBox.checked` |
| `:hover` | `Button:hovered { ... }` 或 `states` + `transitions` |
| `transition: all .2s` | `Behavior on x { NumberAnimation { duration: 200 } }` |

## 布局：绝对坐标 vs anchors（重要）

`layout.json` 里的绝对坐标是用户亲手摆出来的，生成 QML 时**默认忠实还原**：

```qml
Rectangle {
    x: 160; y: 200; width: 140; height: 42
    // ...
}
```

这样生成出来的界面与原型像素级一致，用户容易验收。

但要知道 QML 的惯用法是 anchors / layout，绝对坐标在窗口缩放时不会自适应。因此：

1. **第一版交付**：用绝对坐标，窗口内容区固定 1440 × 900，`minimumWidth/minimumHeight` 设为该尺寸，保证验收一致。
2. **用户提出要自适应时**：再按语义改成 `anchors` / `RowLayout` / `ColumnLayout` / `GridLayout`。转换规则：
   - 顶部通栏 → `anchors.top: parent.top` + `anchors.left/right`
   - 左侧栏 → `anchors.left` + `anchors.top/bottom`
   - 右侧栏 → `anchors.right` + `anchors.top/bottom`
   - 底部栏 → `anchors.bottom` + `anchors.left/right`
   - 居中块 → `anchors.centerIn: parent`
   - 卡片网格 → `GridLayout` 或 `Flow`
3. **不要一上来就全改 anchors**：用户还没确认外观就谈自适应，会引入难以对照的偏差。

## 事件与业务逻辑

| HTML/JS | QML |
|---|---|
| `onclick` | `onClicked: { ... }` |
| `textContent = "x"` | `text: qsTr("x")` 或绑定属性 |
| `fetch(...)` | C++ 侧网络请求，通过信号槽回传；或 QML 侧 `XMLHttpRequest`（简单场景） |
| `setInterval(fn, ms)` | `Timer { interval: ms; repeat: true; onTriggered: ...; running: true }` |
| `classList.add("active")` | `state = "active"` + `states`/`transitions` |

C++ 对接约定（写 `main.cpp` 时遵循）：

```cpp
// 业务对象暴露给 QML
engine.rootContext()->setContextProperty("backend", &backend);
// 或注册类型
qmlRegisterType<DeviceModel>("App", 1, 0, "DeviceModel");
```

QML 侧用 `property` 绑定 backend 数据，不要在 QML 里写重业务逻辑。

## 生成代码时的优先级

1. **先让它跑起来**：所有控件生成可运行的 QML 文件，复杂控件用占位，不留空白。
2. **再对齐外观**：颜色、字号、坐标与 JSON 一致。
3. **最后接业务**：模拟数据 → 真实数据，逐页验收。

每一轮交付都要能编译运行，不要一次性堆完所有功能再验证。

---
name: ui-layout-builder
description: 把自然语言需求变成用户可拖拽编辑的 HTML 布局原型，用户确认后导出布局 JSON，据此推荐实现框架并生成最终软件代码骨架。当用户描述软件界面需求、要求"生成界面/布局/原型"、要求"控件可以拖动编辑位置"、或要求"HTML 确认后再转成 Qt QML / Electron / Web 实现"时使用本 skill。
agent_created: true
---

# 界面生成（需求 → 可编辑原型 → 框架推荐 → 软件）

## 概述

本 skill 固化了一条可被用户验收的界面开发流水线。核心不是"一次性生成代码"，而是先交付一个**用户能亲手拖动、改文字、改颜色、导出位置的 HTML 原型**，把界面的"长相和位置"用可视方式确认下来；确认后的布局 JSON 成为后续所有代码的精确输入，避免返工。

流水线分五阶段：需求澄清 → 生成可编辑 HTML 原型 → 用户编辑并导出布局 JSON → 推荐实现框架 → 按 JSON 生成代码并完成软件。

**关键原则：未经用户确认布局，不写正式业务代码。** 布局 JSON 是阶段之间的唯一契约。

## 何时使用

- 用户描述一个软件/工具的界面需求，希望先看到效果。
- 用户明确说"我要能移动/编辑控件位置""拖一拖再定稿"。
- 用户要求"先做 HTML 原型，确认后转 Qt QML / C++ / Web / Electron"。
- 用户拿来一份本 skill 导出的 `layout.json`，要求生成实现代码。

## 工作流（严格按顺序执行）

### 阶段 1：需求澄清

收集并确认以下信息，缺失就问用户，不要凭空假设：

1. **软件类型与用途**：上位机 / 工具软件 / 仪表盘 / 管理后台 / 其他。
2. **目标平台**：Windows / Linux / macOS / 浏览器 / 手机；决定阶段 4 的框架推荐。
3. **页面清单**：几个窗口/页面，每页做什么。
4. **每页控件**：按钮、表格、图表、波形区、输入框、状态灯等。
5. **关键交互**：点击后发生什么、数据从哪来、有无实时刷新/危险操作。
6. **视觉倾向**：深色 / 浅色、行业风格（工业 HMI、办公、媒体等）。

输出一份简短的页面清单让用户确认。参考 `references/layout-patterns.md` 为每页选一个合适的布局模式。

### 阶段 2：生成可编辑 HTML 原型

1. 按阶段 1 写一份布局对象，字段见 `references/layout-json-spec.md`。每页一个对象，先写面板/背景，再写按钮、表格、图表等；坐标按 8px 网格。
2. 用脚本把布局注入编辑器模板（推荐，避免手工正则出错）：
   ```bash
   python3 scripts/inject_layout.py layouts/主界面.json 主界面.html
   ```
   脚本会把 JSON 写入 `INITIAL_LAYOUT_START / END` 标记区；模板默认是 `assets/layout-editor.html`。如果环境里不能运行脚本，可以复制模板后手工替换标记区，但不要改动标记本身。
3. **布局生成规则**：
   - 画布固定 1440 × 900；所有控件用绝对坐标 `x/y/w/h`，坐标按 8px 网格对齐。
   - 一个页面一个 HTML 文件，不合并多页；每页的 localStorage 已按“页面名 + 初始布局指纹”隔离。
   - 面板/容器类控件放在数组靠前位置（底层），按钮、输入等放后面（顶层）。
   - id 用语义化英文下划线命名，如 `btn_start`、`tbl_devices`、`chart_trend`，后续代码生成会用到。
   - 配色集中写在每个控件的 `style` 里；深色主题用深色背景 + 浅色文字，反之亦然。
   - 类型只能取 `references/layout-json-spec.md` 中列出的合法值；上位机的趋势/波形用 `chart`，不要用 `image` 硬凑。
   - 普通控件宽高最小 16px，分隔线（divider）允许 1–2px；所有控件必须完整落在画布内。
4. 打开 HTML 让用户查看。优先使用当前环境可用的文件预览能力（如 `present_files`）；没有就用系统浏览器/`python3 -m http.server`，不要假设某个工具一定存在。
5. 告知用户操作方式：左侧点击/拖入控件、画布拖动移动、八向手柄拉伸；选中控件后右侧可改文字、字号、颜色、对齐、坐标尺寸，以及图表类型/曲线数、进度值、复选勾选、下拉选项、表格列标题、列表项；顶部「导出布局 JSON」发回来。Ctrl+Z / Ctrl+Shift+Z 撤销重做，误改后可「恢复初始」。
6. **阶段 2 到此为止，不要继续生成代码。** 等用户确认。

### 阶段 3：接收用户编辑后的布局

1. 优先让用户点「导出布局 JSON」并粘贴/发回 JSON。若用户发回的是「保存可编辑副本」得到的 HTML，用脚本提取：
   ```bash
   python3 scripts/extract_layout.py 主界面.html layouts/主界面.json
   ```
   不要从 HTML 里找 localStorage：localStorage 在浏览器里，不在文件里。
2. 用同一套规则校验：
   ```bash
   python3 scripts/layout_to_qml.py layouts/主界面.json --check
   ```
   错误逐条告诉用户，请其在编辑器里修正后重新导出；不要擅自改坐标或静默降级控件类型。
3. 保存确认后的 JSON。单页可存为 `layout.confirmed.json`；多页存到 `layouts/<page>.json`，不要让后一页覆盖前一页。
4. 简短复述确认结果（多少控件、什么布局模式、有哪些图表/表格），请用户最终点头。

### 阶段 4：推荐实现框架

读取 `references/framework-selection.md`，结合阶段 1 的目标平台、性能要求、团队技术栈，给出**推荐方案 + 理由 + 备选方案**，不要只丢一个框架名。

默认倾向（用户未明确时）：桌面原生工具 → Qt 6 + QML（界面）+ C++（业务）；纯浏览器 → Web 前端；快速内部工具 → Electron。

框架确认后再进入阶段 5。若用户不认可推荐，重新评估，不要强行推进。

### 阶段 5：按布局生成代码，完成软件

1. 重新读取并校验 `layout.confirmed.json`，确保没有越界控件、非法颜色和未知类型。
2. 生成项目骨架：
   - Qt QML：
     ```bash
     python3 scripts/layout_to_qml.py layouts/主界面.json ./build_out --name DeviceMonitor
     ```
     生成 `CMakeLists.txt`、`main.cpp`、`Main.qml`（页面级）和 `README.txt`；图表用 `Canvas` 占位。
   - Web / Electron / Tauri：
     ```bash
     python3 scripts/layout_to_web.py layouts/主界面.json ./web_out
     ```
     生成干净的 `index.html`（不是编辑器副本），可直接用浏览器打开或作为 Electron/Tauri 渲染层。
3. 多页项目：每页单独生成，再组合。Qt 可用 `StackLayout` / `TabBar` / `Loader`；Web 可用多份 HTML 或路由。首版建议先完成一页并验收，再批量生成其余页面。
4. 按 `references/html-to-qml-map.md` 把控件类型映射到目标框架的原生组件；表格、图表等复杂控件给可运行的占位实现，并标注后续替换点。
5. 接入业务：模拟数据先跑通交互，再替换为真实接口/设备数据；上位机类软件保留「危险操作确认 + 状态回显 + 日志」三件套。
6. 分阶段交付可运行版本让用户验收，每轮只改用户指出的问题，并把通用问题一次性排查完（用户偏好一次处理同类问题，不要逐条修补）。

## 资源

### assets/

- `layout-editor.html`：核心资产。单文件、无外部依赖、离线可用的可拖拽布局编辑器。支持 13 种控件（含图表）、拖入、移动、八向缩放、属性编辑、网格吸附、撤销/重做、恢复初始、localStorage 自动保存（按页面隔离）、导入/导出布局 JSON、「保存可编辑副本」。生成原型时用 `inject_layout.py` 注入，不要直接修改 `INITIAL_LAYOUT_START / END` 标记之外的结构。

### references/

- `layout-json-spec.md`：布局 JSON 的完整数据结构、13 种合法控件、`props` 字段和校验清单。生成原型和校验时必读。
- `layout-patterns.md`：12 种常见界面布局模式及选型建议，需求澄清时用来给每页定布局骨架。
- `framework-selection.md`：框架选型决策树（Qt QML / Web / Electron / 移动），含各自适用边界和转换注意事项。
- `html-to-qml-map.md`：HTML/CSS 与 Qt Quick QML 的控件、布局、样式、事件对照表，并说明绝对坐标与 anchors 的取舍。

### scripts/

- `layout_spec.py`：共享 schema、校验、几何/样式辅助；三个生成/注入脚本都依赖它。
- `layout_to_qml.py`：把布局 JSON 转成 Qt 6 QML 项目骨架（CMakeLists.txt、main.cpp、Main.qml、README.txt），支持 `--check`。
- `layout_to_web.py`：把布局 JSON 转成干净的 HTML/CSS/JS 单页，支持 `--check`。
- `inject_layout.py`：把布局 JSON 安全注入编辑器模板的 `INITIAL_LAYOUT` 标记区。
- `extract_layout.py`：从保存的编辑器 HTML 中提取布局 JSON。

## 常见误区

- **不要用"HTML 一键转 QML"的转换器**：不存在可靠的生产级自动转换，本 skill 的做法是 JSON 作为契约 + 映射表/生成器。
- **不要在用户确认布局前写业务代码**：返工成本极高。
- **不要把多个页面塞进一个 HTML**：一页一文件，便于逐页确认和后续逐个实现。
- **不要把编辑器副本当成品页面**：`保存可编辑副本` 得到的是可继续编辑的编辑器；Web 成品请用 `layout_to_web.py`。
- **不要用 CDN、外部字体、第三方库**：原型必须离线双击可用。
- **QML 不要机械照搬 CSS**：见 `html-to-qml-map.md` 中关于绝对坐标与 anchors 的说明。
- **不要忽略校验**：越界、非法颜色、未知类型由 `layout_spec.py` 统一拦截；遇到错误请用户修正，不要静默改成 `panel`。

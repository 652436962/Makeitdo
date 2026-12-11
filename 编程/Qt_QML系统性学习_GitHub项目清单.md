# Qt QML 系统性学习：GitHub 项目清单

整理日期：2026-12-11

用途：按“教材 → 组件与完整应用 → 工程化 → 项目实战 → 源码阅读”组织一条可执行的 Qt/QML 学习路径。

> 星数为 2026-12-11 查询值，只作参考。QML 入门快，但真正难点在属性绑定、模型/视图、C++ 与 QML 的边界，以及部署和性能。

---

## 0. 快速选择

| 你的情况 | 建议 |
|---|---|
| 零基础，系统学 QML | **qmlbook/qt6book** |
| 想看经典 Qt5 QML 教材 | **qmlbook/qmlbook** |
| 偏好中文 | **cwc1987/QmlBook-In-Chinese** + 中文组件库 |
| 想找现成例子 | **zhengtianzuo/QtQuickExamples** |
| 想做现代 UI | **FluentUI / TaoQuick / lirios/fluid** |
| 想学完整应用结构 | **mitchcurtis/slate / sddm/sddm** |
| 想学桌面 Shell | **quickshell-mirror/quickshell / KDE/latte-dock** |
| 工程化与 CI | **219-design/qt-qml-project-template-with-ci** |
| 调试与性能 | **KDAB/GammaRay** |
| 查生态和库 | **mikalv/awesome-qt-qml** |

如果只选一条主线：

```text
Qt6 Book
   ↓
QML 语法 / 属性绑定 / 信号 / 布局
   ↓
Model-View / ListView / Delegate
   ↓
C++ 与 QML 集成
   ↓
组件库 + 完整应用
   ↓
测试 / CI / 部署 / 性能
```

---

## 1. 入门教材与示例

| 仓库 | 星数 | 许可 | 特点 | 怎么用 |
|---|---:|---|---|---|
| [qmlbook/qt6book](https://github.com/qmlbook/qt6book) | 437 | 见仓库 | Qt 6 版 QML Book，基于原 QmlBook 更新 | Qt6 主线教材；官方阅读地址：[qt.io/product/qt6/qml-book](https://www.qt.io/product/qt6/qml-book) |
| [qmlbook/qmlbook](https://github.com/qmlbook/qmlbook) | 2.6k | 书 CC BY-NC-SA / 代码 BSD | 经典 QML Book，系统讲 Qt5 QML、Qt Quick、C++ 集成 | 基础章节仍然好用；注意是 Qt5 时代，API 要对照 Qt6 文档 |
| [cwc1987/QmlBook-In-Chinese](https://github.com/cwc1987/QmlBook-In-Chinese) | 1.6k | 未标许可证 | 经典 QML Book 的中文翻译 | 中文辅助阅读；最后更新在 2021 年，部分内容偏旧 |
| [mikalv/awesome-qt-qml](https://github.com/mikalv/awesome-qt-qml) | 2.6k | 见仓库 | Qt/QML 库、工具、项目、资源索引 | 当字典查，不要从头读 |
| [zhengtianzuo/QtQuickExamples](https://github.com/zhengtianzuo/QtQuickExamples) | 1.2k | MIT | 中文 QtQuick 示例合集，覆盖控件、动画、图表等 | 跟着做小例子；最后更新在 2021 年，注意 Qt 版本 |
| [KDABLabs/kdabtv](https://github.com/KDABLabs/kdabtv) | 324 | MIT | KDAB TV 视频示例代码，Qt/QML 实战技巧多 | 看视频时对照代码，适合进阶 |

### 阶段验收标准

学完这一层，应该能独立解释和使用：

- [ ] QML 基本语法、`Item`、`Rectangle`、`Text`、`Image`
- [ ] `anchors`、`Row` / `Column` / `Grid` / `Layout`
- [ ] 属性绑定（binding）与普通赋值的区别
- [ ] 信号与信号处理器：`onClicked`、自定义 `signal`
- [ ] 自定义组件、`Component`、`Loader`
- [ ] `ListModel`、`ListView`、`GridView`、delegate
- [ ] 状态、过渡、动画：`states`、`transitions`、`Behavior`
- [ ] `Qt Quick Controls 2` 的基本控件和样式
- [ ] 资源文件、图片、字体、翻译 `qsTr`

---

## 2. 组件库与完整应用

| 项目 | 星数 | 许可 | 类型 | 能学到什么 |
|---|---:|---|---|---|
| [zhuzichu520/FluentUI](https://github.com/zhuzichu520/FluentUI) | 4.6k | MIT | QML 组件库 | Fluent Design 风格控件、主题、复杂组件组织方式 |
| [jaredtao/TaoQuick](https://github.com/jaredtao/TaoQuick) | 1.5k | MIT | QML 组件库 | 中文 QtQuick 基础库、控件封装、项目结构 |
| [lirios/fluid](https://github.com/lirios/fluid) | 893 | 见仓库 | QML 组件库 | Material Design 风格组件、移动/桌面适配 |
| [papyros/qml-material](https://github.com/papyros/qml-material) | 2.6k | LGPL-2.1 | QML 组件库 | 经典 Material Design 实现；最后更新 2018，主要看设计思路 |
| [mitchcurtis/slate](https://github.com/mitchcurtis/slate) | 1.2k | GPL-3.0 | 完整应用 | 像素画编辑器，QML + C++ 的完整项目结构、画布交互、文件处理 |
| [sddm/sddm](https://github.com/sddm/sddm) | 2.4k | GPL-2.0 | 完整应用 | QML 登录界面 + C++ 后端，学 QML 与系统服务集成 |
| [quickshell-mirror/quickshell](https://github.com/quickshell-mirror/quickshell) | 3.3k | LGPL-3.0 | 桌面 Shell 工具包 | QtQuick 做 Wayland/X11 桌面 Shell，高级 QML 架构 |
| [KDE/kirigami](https://github.com/KDE/kirigami) | 330 | 见仓库 | QML 框架 | 自适应桌面/移动 UI 组件，KDE 生态的 QML 写法 |
| [KDE/latte-dock](https://github.com/KDE/latte-dock) | 2.0k | 见仓库 | 完整应用 | 大型 QML Dock，布局、拖拽、插件、配置系统 |
| [KDE/plasma-desktop](https://github.com/KDE/plasma-desktop) | 1.4k | 见仓库 | 大型桌面 | 大规模 QML 桌面壳、面板、配置模块 |
| [KDE/kdeconnect-kde](https://github.com/KDE/kdeconnect-kde) | 4.2k | 见仓库 | 完整应用 | QML 前端 + C++ 后端 + 插件，学真实项目分层 |

### 推荐阅读顺序

```text
FluentUI / TaoQuick（组件怎么写）
        ↓
slate（一个完整应用怎么组织）
        ↓
sddm（QML 如何接 C++ 和系统服务）
        ↓
quickshell / latte-dock / plasma-desktop（大型 QML 架构）
```

不要一开始读 `plasma-desktop`。先从组件库和一个中等规模应用开始。

---

## 3. 工程化：从“能跑”到“能交付”

| 仓库 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [219-design/qt-qml-project-template-with-ci](https://github.com/219-design/qt-qml-project-template-with-ci) | 68 | 见仓库 | Qt/QML 项目模板：CMake、clang-format、qmlfmt、QML 运行时告警检查、单元测试、覆盖率、GitHub Actions、Xvfb GUI 测试、AppImage |
| [jesperhh/qmlfmt](https://github.com/jesperhh/qmlfmt) | 105 | 见仓库 | QML 代码格式化工具 |
| [cushycush/qml-language-server](https://github.com/cushycush/qml-language-server) | 116 | MIT | QML 语言服务器，给编辑器提供补全、跳转、诊断 |
| [KDAB/GammaRay](https://github.com/KDAB/GammaRay) | 1.9k | 见仓库 | Qt 应用 introspection 和调试工具，查对象树、属性、信号、布局问题 |
| [qt/qtdeclarative](https://github.com/qt/qtdeclarative) | 301 | 见仓库 | Qt QML/Qt Quick 官方源码和 examples/tests；星数低是因为官方镜像，权威性高 |

### 必学工程技能

- [ ] CMake 构建 Qt/QML 项目，资源用 `qt_add_qml_module`
- [ ] C++ 后端与 QML 前端分层
- [ ] `Q_PROPERTY`、`Q_INVOKABLE`、信号槽、`QAbstractListModel`
- [ ] Qt Quick Test / `qmltestrunner`
- [ ] `qmllint`、`qmlformat`、`qmlscene`
- [ ] GitHub Actions + `xvfb-run` 跑 GUI 测试
- [ ] Linux AppImage、Windows `windeployqt`、macOS `macdeployqt`
- [ ] 翻译：`qsTr`、`.ts`、`lrelease`
- [ ] 性能：避免过多绑定、合理使用 `Loader`、减少深层 Item

### 推荐项目结构

```text
myapp/
├── CMakeLists.txt
├── src/
│   ├── main.cpp
│   ├── backend/
│   │   ├── appcontroller.h/.cpp
│   │   └── notemodel.h/.cpp
│   └── ...
├── qml/
│   ├── Main.qml
│   ├── pages/
│   ├── components/
│   └── dialogs/
├── tests/
│   ├── cpp/
│   └── qml/
└── resources/
```

---

## 4. 项目实战：按难度递进

| 项目 | 难度 | 练什么 |
|---|---|---|
| QML 待办/笔记应用 | 入门 | 布局、控件、ListModel、增删改查、持久化 |
| 图片查看器 | 入门到中 | 文件对话框、图片加载、缩放、拖拽、快捷键 |
| 音乐/视频播放器前端 | 中 | 媒体控件、播放列表、状态管理、C++ 后端 |
| 自定义组件库 | 中 | 控件封装、主题、属性设计、文档 |
| 串口/网络调试工具 | 中高 | QML UI + C++/Qt SerialPort/QtNetwork，和你之前的工具方向接近 |
| 像素画编辑器（参考 slate） | 高 | 画布、工具、撤销重做、文件格式、性能 |
| 桌面 Shell / Dock（参考 quickshell、latte-dock） | 很高 | 窗口管理、Wayland/X11、插件、配置系统 |

### 推荐实战顺序

1. **纯 QML**：待办/笔记应用，先不写 C++
2. **C++ 后端 + QML**：把数据模型放到 C++，用 `Q_PROPERTY` / `Q_INVOKABLE` 暴露
3. **Model-View**：用 `QAbstractListModel` 替代 `ListModel`，处理大量数据
4. **组件库**：参考 FluentUI/TaoQuick，封装自己的按钮、输入框、对话框
5. **完整应用**：参考 slate/sddm，做文件、设置、状态持久化
6. **大型项目**：再读 quickshell/latte-dock/plasma-desktop

每做完一个项目，补上：

- README、截图、构建步骤
- Qt Quick Test
- GitHub Actions
- 至少一个打包产物

---

## 5. 源码阅读：进阶阶段

| 仓库 | 看什么 | 建议 |
|---|---|---|
| [qt/qtdeclarative](https://github.com/qt/qtdeclarative) | QML 引擎、Qt Quick、Controls、examples、tests | 先看 examples 和 tests，不要直接啃引擎 |
| [zhuzichu520/FluentUI](https://github.com/zhuzichu520/FluentUI) | 组件封装、主题、属性设计 | 选几个控件，照着实现一遍 |
| [jaredtao/TaoQuick](https://github.com/jaredtao/TaoQuick) | 中文组件库结构、控件复用 | 对比 FluentUI 的写法 |
| [mitchcurtis/slate](https://github.com/mitchcurtis/slate) | 完整应用分层、画布、命令模式 | 看 `main.cpp`、模型、QML 入口如何连接 |
| [sddm/sddm](https://github.com/sddm/sddm) | QML 主题 + C++ 后端 + 系统集成 | 看一个 QML 界面如何接真实服务 |
| [KDE/kdeconnect-kde](https://github.com/KDE/kdeconnect-kde) | QML + C++ + 插件 | 看大型项目如何分模块 |
| [quickshell-mirror/quickshell](https://github.com/quickshell-mirror/quickshell) | QtQuick 桌面 Shell、Wayland/X11 | 高级 QML 架构参考 |
| [KDE/latte-dock](https://github.com/KDE/latte-dock) | 大型 QML Dock、拖拽、插件 | 看布局和配置系统 |

读源码不要从头读到尾。选一个功能，例如：

- FluentUI 的一个按钮如何暴露属性
- slate 的撤销/重做如何实现
- sddm 的 QML 主题如何加载
- kdeconnect 的一个插件如何注册

读完写笔记，最好再提一个 issue 或 PR。

---

## 6. 一条 12 周路线

| 周次 | 任务 | 产出 |
|---|---|---|
| 第 1–2 周 | Qt6 Book：QML 语法、Item、布局、属性绑定 | 几个纯 QML 小页面 |
| 第 3 周 | 信号、动画、状态、`Loader`、自定义组件 | 一个带动画的小应用 |
| 第 4 周 | `ListModel` / `ListView` / delegate | 待办或笔记应用 |
| 第 5 周 | Qt Quick Controls 2、样式、主题 | 统一风格的 UI |
| 第 6 周 | C++ 与 QML：`Q_PROPERTY`、`Q_INVOKABLE`、信号槽 | QML 调用 C++ 后端 |
| 第 7 周 | `QAbstractListModel` + 持久化 | 数据驱动的应用 |
| 第 8 周 | Qt Quick Test + qmlfmt + CI | 带测试和 CI 的项目 |
| 第 9–10 周 | 参考 FluentUI/TaoQuick 做自己的组件库 | 3–5 个可复用组件 |
| 第 11 周 | 读 slate 或 sddm 的完整项目结构 | 源码笔记 |
| 第 12 周 | 打包部署 + GammaRay 检查性能/对象树 | 可交付安装包 |

---

## 7. 学习原则与避坑

- 先确认 Qt 版本。Qt5 的 QML 教材和例子很多，Qt6 的模块、CMake API、Controls 样式都有变化。
- QML 里不要写大量业务逻辑。复杂逻辑放 C++，QML 负责界面和绑定。
- 属性绑定不是普通赋值。`width: parent.width` 是绑定，`width = 100` 会断开绑定。
- 小心绑定循环。两个属性互相绑定会导致运行时警告或死循环。
- 不要把所有页面塞进一个 `Main.qml`。用 `Loader`、组件、页面目录拆分。
- 大量列表用 `QAbstractListModel`，不要用巨大的 `ListModel` 或 `Repeater` 硬撑。
- 旧项目注意年代：`qml-material` 最后更新 2018，`QtQuickExamples` 2021，中文 QmlBook 2021；看思路，不要直接照搬 API。
- GPL 项目（如 slate、sddm）不能直接复制进闭源商业项目；Qt 本身也有 LGPL/GPL/商业许可，发布前确认合规。
- 部署不是“编译通过”就结束。Linux 的 Qt 库、QML 模块、插件路径、AppImage 都要验证。

---

## 8. 最后验收

学完这条路线，目标不是“看过多少 QML 例子”，而是拥有一个自己的 Qt/QML 应用：

- [ ] 能用 CMake 从零构建
- [ ] QML 与 C++ 分层清晰
- [ ] 有自定义组件和统一主题
- [ ] 有 `QAbstractListModel` 或真实数据源
- [ ] 有 Qt Quick Test 和 CI
- [ ] 有 README、截图、构建步骤
- [ ] 能打包成 Linux AppImage / Windows 安装包
- [ ] 能用 GammaRay 或 Qt Creator 分析对象树和性能问题

这比收藏一堆 QML 组件库更接近真正的系统学习。

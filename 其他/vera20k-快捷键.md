# VERA20K 快捷键整理

> 适用版本：VERA20K v0.4.4（2026-12）
> 整理日期：2026-12-07
> 说明：VERA20K 是《红警2：尤里的复仇》的 Rust 重写版，快捷键由两部分组成——原版尤复的默认键（读取游戏目录的 `KeyboardMD.INI`）和 VERA 自己新增的默认键。

## 一、在哪里看、在哪里改

- 入口：**选项 → 键盘**。主菜单的“选项”里有，对局内按 **Esc** 打开的菜单里也有，两处是同一个页面。
- 页面内容：按分类列出全部命令、当前绑定的按键，可以捕获新键、分配、以及“全部重置”。
- 保存位置：`VERA.INI` 的 `[Hotkey]` 节（原版风格，命令名 = 键码）。
- 默认来源：原版 `KeyboardMD.INI`（游戏目录）。VERA 额外注册的命令使用自己的默认键。
- VERA 注册的命令分类：`INTERFACE`（界面）、`CONTROL`（控制）、`SELECTION`（选择）、`VERA`（VERA 自有）、`Debug`、`DEVELOPMENT`。开启 Ares/Phobos 时还会多出对应命令。

## 二、VERA 自有命令的默认键

| 按键 | 命令 | 功能 |
|---|---|---|
| Ctrl+Alt+F | PerformanceStats | 性能统计 |
| Ctrl+Alt+G | ThreadStats | 线程统计 |
| Ctrl+Alt+L | LockCursor | 锁定鼠标到窗口 |
| Ctrl+Alt+K | StringKeys | 显示字符串键 |
| Ctrl+Alt+E | LayoutEdit | 编辑界面布局 |
| Ctrl+Alt+H | ConvenienceHelp | 便利提示（快捷状态行） |
| Ctrl+Alt+T | SuperweaponTimers | 超级武器建筑计时器 |
| Alt+Enter | FullScreen | 全屏 |
| F | FormationLine | 编队线（按住拖拽划线） |
| O | FormationLock | 编队锁定 |
| J | Ferry | 渡运（运输单位装载） |
| Ctrl+G | GuardZone | 守卫区域 |
| I | RotatePrimary | 旋转主炮 |
| Page Up | ToggleHdArt | 切换高清素材 |
| Alt+A | RelationColors | 关系配色 |
| Alt+T | TeamColours | 队伍配色 |
| Ctrl+D | AutoLoad | 智能指令（AutoLoad 自动装填及扩展动作） |

启动时还会固定安装三个键，不受 `[Hotkey]` 是否写有它们影响：

| 按键 | 命令 | 功能 |
|---|---|---|
| Esc | Options | 选项 / 菜单 |
| 空格 | CenterOnRadarEvent | 跳到雷达最近事件 |
| Delete | Delete | 删除 |

## 三、原版默认键（从 `KeyboardMD.INI` 解出）

### 1. 编队与视角书签

| 按键 | 功能 |
|---|---|
| 1–9、0 | 选择编队 1–10（0 为第 10 队） |
| Ctrl+1–9、0 | 创建编队 |
| Shift+1–9、0 | 把选中单位加入编队 |
| Alt+1–9、0 | 视角跳到该编队 |
| F1–F4 | 跳到视角书签 1–4 |
| Ctrl+F1–F4 | 设置视角书签 1–4 |
| F5–F12 | 嘲笑语音 1–8 |

### 2. 单位命令

| 按键 | 功能 |
|---|---|
| D | 部署（展开基地车、盟军步兵等） |
| G | 警戒 |
| S | 停止 |
| X | 散开 |
| A | 结盟切换 |
| B | 放置心灵信标 |
| C | 全体欢呼 |
| K | 修理模式 |
| L | 贩卖模式 |
| Z | 规划模式（路径点） |

### 3. 选择与导航

| 按键 | 功能 |
|---|---|
| H | 基地居中 |
| 小键盘 5 | 视野居中（VK_CLEAR） |
| 空格 | 跳到雷达最近事件 |
| M / N | 上一个 / 下一个部队 |
| P | 选择战斗部队 |
| T | 选择同类部队 |
| Y | 按等级选择 |
| 小键盘 8 / 小键盘 2 | 侧边栏上翻 / 下翻 |

### 4. 界面与其他

| 按键 | 功能 |
|---|---|
| Q / W / E / R | 建筑 / 防御 / 步兵 / 车辆页签 |
| Shift+S | 截图（原版 `ScreenCapture=339`） |
| 小键盘 .（Del） | 删除（VERA 同时把主键盘 Delete 也装上） |
| Esc | 选项 |

## 四、VERA 相对原版的改动

1. **跟随（Follow）默认从 F 移到 V**。原版 F 是 Follow，VERA 把 F 给了编队线；如果玩家把 Follow 改回 F，编队线会自动解绑（保存为 `FormationLine=0`）。
2. **不再收录好友呼叫 `PageUser`**（原版默认 U=85）。这是联机大厅的功能，对局里不开放；因此默认 U 无功能。
3. **`HealthNav`（按生命值选择）在原版 INI 里本来就没有绑键**，VERA 注册了该命令但默认同样不绑，需要自己在键盘页分配。
4. 摄像机命令 `CameraUp/Down/Left/Right` 是可选的额外绑定，默认不占键；方向键仍用于滚屏。
5. Esc、空格、Delete 三个键由程序在启动时安装，不用写进 `VERA.INI`。

## 五、开启 Ares / Phobos 后多出的命令（默认不绑键）

- Ares：`FPSCounter`（FPS 显示）、`TogglePower`（电力开关）。
- Phobos：`FireTacticalSW1`–`FireTacticalSW10`（战术超级武器）、`Toggle Super Weapon Sidebar`（超级武器侧边栏开关）。

这些命令只会在对应特性启用时出现在键盘页。

## 六、常用文件位置

| 文件 | 位置 | 说明 |
|---|---|---|
| `VERA.INI` | 游戏配置目录 | `[Hotkey]` 保存自定义按键 |
| `KeyboardMD.INI` | 游戏目录（原版文件） | 原版默认键表，VERA 从中读取初始绑定 |
| `veraui.ini` | 游戏配置目录 | 界面布局（Ctrl+Alt+E 编辑后保存） |

## 七、参考

- `src/app/input/hotkeys.rs`：VERA 默认键 `VERA_DEFAULT_KEYS`、INI 读取与冲突处理
- `src/app/input/hotkeys/catalog.rs`：全部已注册命令及分类
- `docs/zh-CN/menu-reference.md`：菜单与快捷键入口、各按键说明
- 原版 `KeyboardMD.INI` 键码：`0x100` = Shift，`0x200` = Ctrl，`0x400` = Alt，低字节为虚拟键码

> 以上为默认值；游戏内“键盘”页显示和 `VERA.INI` 实际内容才是最终生效的绑定。

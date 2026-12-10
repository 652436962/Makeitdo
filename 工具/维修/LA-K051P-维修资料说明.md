# LA-K051P 主板维修资料说明

> 板号：LA-K051P（Compal 仁宝代工，代号 FLV34 / GLV3Y）
> 适用机型：联想 ThinkBook 14s / 15s Gen2 ITL（Type 20WE）、ThinkBook 14s Yoga ITL、昭阳 K4E-ITL 等
> 平台：Intel Tiger Lake-U，DDR4-3200
> 资料目录：`~/Desktop/工具/维修/`
> 整理日期：2026-11-18

---

## 1. 资料清单

| 文件 | 大小 | 说明 |
| --- | --- | --- |
| `LA-K051P_Rev1A_schematic_alisaler.pdf` | 5.3 MB | 原理图，119 页，标注 `Compal LA-K051P / FLV34 GLV3Y MB Schematic Document, Rev 1.A, 2020.07.21` |
| `LA-K051P_schematic_alifixit.pdf` | 4.3 MB | 同版原理图，另一来源，仅水印不同，作备份 |
| `LA-K051P_Rev1B_BoardView.cad` | 835 KB | 点位文件（GenCAD 格式），两个来源的 `.cad` 经 MD5 比对内容完全一致，只留一份 |
| `LA-K051P_Rev1B_BoardView_preview.jpg` | 46 KB | 600×600 板图预览 |
| `LA-K051P_Rev1A_BoardView.rar` | 121 KB | 原始下载压缩包 |
| `LA-K051P_Rev1B_BoardView.zip` | 169 KB | 原始下载压缩包（含 `.cad` + 预览图） |
| `OpenBoardView-10.0.0_amd64.deb` | 1.6 MB | 点位图查看器安装包（见第 4 节） |

> 网上流传的该板号 BoardView 只有 `.cad` 一种格式，各维修论坛（vinafix / pkbiosfix / badcaps / chinafix / alisaler）均为同一份约 834 KB 的文件，无 `.brd` / `.bv` 版本。

---

## 2. 原理图与 BoardView 的分工

- **原理图（PDF）**：告诉你信号"怎么连"——电源时序、信号走向、IC 引脚定义、元件连接关系。
- **BoardView（点位文件）**：告诉你元件"在哪"——每个元件的物理坐标、所在面（TOP/BOTTOM）、每个引脚属于哪条网络。

维修时两者配合：先用原理图定位故障网络，再用 BoardView 在实物板上找到对应元件去测量。BoardView 本身不含真实元件外观，也不含电压、工作原理等电气信息，必须对着原理图和实物照片交叉验证。

---

## 3. `.cad` 文件是什么

这里的 `.cad` **不是 AutoCAD 图纸**，而是 BoardView（点位图）文件。你这份的文件头是 `GENCAD 1.4`，属于 **Teradyne GenCAD 格式**——一种文本形式的 PCB 板图交换格式。

### 3.1 内部结构

```
$HEADER      格式版本、单位、板信息（GENCAD 1.4 / UNITS USER 1000 / REVISION ...）
$BOARD       板框（本文件为空）
$SHAPES      元件封装与引脚坐标，含所在面
$SIGNALS     网络表，标明哪些引脚属于同一条信号
```

片段示例：

```
SHAPE R71
PIN 1  XXX 382.12 -3638.47 BOTTOM
PIN 2  XXX 405.12 -3638.47 BOTTOM
...
SIGNAL FB_A_D62
NODE UG12 U3
NODE UV1 W27
```

### 3.2 扩展名的歧义

`.cad` 在不同软件里含义不同——AutoCAD 用户偶尔拿它当图纸扩展名，三星板的点位文件也叫 `.cad`。判断依据是**文件头**，不能只看后缀。本份开头是 `GENCAD 1.4`，确定为 GenCAD 板图。

---

## 4. 查看器安装

### 4.1 OpenBoardView（推荐，开源免费，Linux 可用）

关键点：**OpenBoardView 10.0.0（2026-05 发布）起才支持 GenCAD 格式**，旧版本打不开这份 `.cad`。网上"OBV 不读 .cad"的说法针对旧版，已过时。

官方发布页：<https://github.com/OpenBoardView/OpenBoardView/releases/tag/10.0.0>

校验安装包（SHA256 应与官方一致）：

```bash
sha256sum ~/Desktop/工具/维修/OpenBoardView-10.0.0_amd64.deb
# c00f7baa777a3953010bbff950479a837eb39629c5222d03e607567c76eef08b
```

deepin 25 是不可变系统，`/usr` 只读，需用 `pkexec` 弹密码授权框安装：

```bash
pkexec apt-get install -y ~/Desktop/工具/维修/OpenBoardView-10.0.0_amd64.deb
```

依赖（zlib1g、libgtk-3-0、sqlite3、libsdl2-2.0-0、libfontconfig1）deepin 25 已全部具备，无需额外安装。

备选：**BoardViewer**（<http://boardviewer.net/>），老牌点位图查看器，也支持这类 `.cad`，但主要是 Windows 软件。

---

## 5. 使用与核对

打开点位文件：

```bash
openboardview ~/Desktop/工具/维修/LA-K051P_Rev1B_BoardView.cad
```

常用快捷键：

| 按键 | 功能 |
| --- | --- |
| `Ctrl+O` | 打开文件 |
| `w/a/s/d` | 平移视野 |
| 鼠标滚轮 / `-` `=` | 缩放 |
| `x` / 小键盘 `5` | 复位缩放并居中 |
| `空格` / 鼠标中键 | 翻面（TOP ↔ BOTTOM） |
| `R` / `,` | 顺时针 / 逆时针旋转 |
| `/` / `Ctrl+F` | 搜索位号或网络 |
| `p` | 显示/隐藏引脚 |
| `L` / `K` | 显示网络表 / 元件表 |

> **版本核对**：原理图是 Rev 1.A，点位文件标注 Rev 1B，版本不完全一致。打开后先对照实物板核对板框、接口位置、大芯片位号，确认点位与手上的板一致再测量，版本对不上时以实测为准。

> **操作安全**：测量前断开电源；刷 BIOS 前先备份原芯片（内含序列号、UUID、MAC、ME 数据）。

---

## 6. 资料来源

- <https://www.alisaler.com/lenovo-thinkbook-14s-15s-gen2-itl-flv34-la-k051p-bios-schematic-boardview>
- <https://www.alifixit.com/lenovo-thinkbook-14-15-g2-itl-flv34-la-k051p-bios-schematic-boardview>
- <https://thetechstall.com/lenovo-thinkbook-14s-gen2-la-k051p-rev1b-boardview-file>
- <https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-laptops-tablets-and-mobile-devices/schematic-requests-only/101000-thinkbook-14s-yoga-itl-type-20we-la-k051p-boardview-schematic>
- <https://www.vinafix.com/threads/thinkbook-14s-yoga-itl-type-20we-la-k051p.43741/>

> 这些是厂商内部流出资料，仅供维修诊断使用。

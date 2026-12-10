# picocom 串口工具使用说明（Linux）

> 工具主页：<https://github.com/derf/picocom>
> 官方手册：`man picocom`
> 适用系统：Linux / 类 Unix（deepin、Ubuntu、Debian、Arch、Fedora 等）
> 整理日期：2026-11-13

---

## 1. 简介

`picocom` 是一个**极简的串口终端程序**，用于通过串口（UART / USB 转串口）与嵌入式板卡、单片机、路由器、交换机等设备交互。

特点：

- 体积极小、依赖少（只用标准 C 库与 termios），几乎所有发行版都能装
- 支持任意波特率（含设备自定义速率），不限于列表里的标准值
- 支持数据位 / 停止位 / 校验 / 流控的完整配置
- 支持 `--imap` 字符转换（换行、退格、奇偶校验等）
- 配合 `lrzsz` 可做 XMODEM/YMODEM 文件收发（快捷键 `Ctrl+A Ctrl+S` / `Ctrl+A Ctrl+R` 调起 `sx`/`rx`）
- **不支持配置文件**，但可用 alias 或参数文件 + `$(<file)` 固化常用参数
- **退出方式明确**：`Ctrl+A` 然后 `Ctrl+X`，不会误杀终端

与 `minicom` 比：picocom 没有菜单界面、更像 `screen` 的命令行风格；与 `screen` 比：picocom 针对串口参数更专业。适合嵌入式开发的日常调试。

---

## 2. 安装

| 发行版 | 命令 |
| --- | --- |
| Debian / Ubuntu / deepin / UOS | `sudo apt install picocom` |
| Arch / Manjaro | `sudo pacman -S picocom` |
| Fedora | `sudo dnf install picocom` |
| openSUSE | `sudo zypper install picocom` |
| macOS | `brew install picocom` |

从源码编译：

```bash
git clone https://github.com/derf/picocom.git
cd picocom
make
sudo make install        # 默认装到 /usr/local/bin
```

验证：

```bash
picocom --version
```

### 2.1 Buildroot 集成（交叉编译到目标板）

**支持**。Buildroot 官方包仓库自带 `package/picocom`（`Config.in` + `picocom.mk` + `picocom.hash`），从很老的版本一直维护到最新：

| Buildroot 版本 | picocom 版本 | 上游源 |
| --- | --- | --- |
| 2021.02.x | 3.1 | github/npat-efault/picocom |
| 2024.02.x | 2023-04 | gitlab/wsakernel/picocom |
| master | 2024-07 | gitlab/wsakernel/picocom |

启用方式：

```bash
# 方式一：menuconfig 图形界面
make menuconfig
#   Target packages
#     └── System tools
#           └── [*] picocom

# 方式二：直接写 defconfig
echo 'BR2_PACKAGE_PICOCOM=y' >> configs/<你的板子>_defconfig
# 或写入 .config 后
make olddefconfig
```

编译并验证：

```bash
make picocom-rebuild        # 只重编该包（首次 make 会自动包含）
ls output/target/usr/bin/picocom      # 产物位置，会装进 rootfs 的 /usr/bin/picocom
```

关键实现细节（读 `picocom.mk` 可确认，影响实际使用）：

- **安装路径**：`/usr/bin/picocom`，不是 `/usr/local/bin`
- **无 MMU 平台**：`BR2_USE_MMU` 未选时，Buildroot 会自动加 `-DNO_FORK` 宏（无 fork 的受限实现，功能略少，但能在 Cortex-M / 无 MMU 的 SoC 上跑）
- **许可证**：GPL-2.0+，商用产品需遵守 GPL 分发义务
- **无额外依赖**：纯 libc + termios，不依赖 ncurses，rootfs 体积增量约 100 KB

目标板上的注意事项：

- rootfs 若用 **busybox 的 root 账号**，picocom 需要 root 才能打开 tty，或让用户属于 `dialout` 组（Buildroot 默认可能没有该组，需在 `BR2_ROOTFS_DEVICE_TABLE` / `BR2_ROOTFS_USERS_TABLES` 里自建）
- 若 rootfs 是 **read-only squashfs/erofs**，锁文件目录 `/var/lock` 可能不存在，会报 `FATAL: cannot lock /dev/ttyS0`，解决办法：
  ```bash
  mkdir -p /var/lock          # 放在可写的 tmpfs 或 overlay 上
  picocom --nolock /dev/ttyS0 # 或直接不用锁
  ```
- 需要 XMODEM/YMODEM 传文件时，额外启用 `BR2_PACKAGE_LRZSZ=y`

> 不要用 Buildroot 交叉编译完再把宿主机的 picocom 拷过去 —— 架构不同（`file` 命令可验证）。若包没启用但系统里已有 picocom，说明是别的 rootfs 残留或手工 `make install` 进去的。

---

## 3. 串口权限（Linux 必看）

普通用户没有串口读写权限时会报 `Permission denied`：

```bash
# 查看当前用户所在组
groups

# 加入 dialout 组（Debian/Ubuntu/deepin）；Arch 系用 uucp
sudo usermod -aG dialout $USER

# 必须注销并重新登录（或重启）才生效
```

临时方案（不推荐长期用）：

```bash
sudo picocom -b 115200 /dev/ttyUSB0
```

---

## 4. 找到串口设备

```bash
# USB 转串口常见命名
ls -l /dev/ttyUSB*        # CH340、CP210x、FTDI、PL2303 等
ls -l /dev/ttyACM*        # CDC-ACM 设备（板载 USB 调试口、Arduino 等）
ls -l /dev/ttyS*          # 主板原生串口

# 更直观：看设备厂商与型号
dmesg | grep -iE "ttyUSB|ttyACM|ftdi|ch34|cp210"
lsusb

# 按稳定路径识别（推荐在脚本里用）
ls -l /dev/serial/by-id/      # 按芯片序列号，换个 USB 口名字不变
ls -l /dev/serial/by-path/    # 按物理 USB 口，换线不换口名字不变
```

判断哪个口是新插入的：

```bash
# 插入前
ls /dev/ttyUSB* > /tmp/a
# 插入后
ls /dev/ttyUSB* > /tmp/b
diff /tmp/a /tmp/b
```

---

## 5. 基本用法

```bash
picocom [选项] <设备>
```

最常用的一条：

```bash
picocom -b 115200 /dev/ttyUSB0
```

进入后即为串口终端，键盘输入直接发到设备，设备输出直接显示。**退出：先按 `Ctrl+A`，松开后再按 `Ctrl+X`**。

### 5.1 常用选项

> 下表已按本机安装的 **picocom v2024-07** 的 `--help` 实测核对。picocom 的短选项很"省"：**没有 `-i`(imap)、`-o`(omap)、`-l`(logfile)**，字符映射与日志必须用长选项；`-p` 是停止位、`-y` 才是校验位。拿不准时一律写长选项。

| 选项 | 说明 | 示例 |
| --- | --- | --- |
| `-b, --baud <速率>` | 波特率（必设，默认 9600） | `-b 115200` |
| `-d, --databits <5\|6\|7\|8>` | 数据位，默认 8 | `-d 8` |
| `-p, --stopbits <1\|2>` | 停止位，默认 1 | `-p 1` |
| `-y, --parity <n\|o\|e>` | 校验位：`n` 无、`o` 奇、`e` 偶 | `-y n` |
| `-f, --flow <n\|h\|s>` | 流控：`n` 无、`h` 硬件 RTS/CTS、`s` 软件 XON/XOFF | `-f n` |
| `--logfile <文件>` | 会话输出记录到文件（**无短选项**） | `--logfile boot.log` |
| `--imap <映射>` | 输入字符映射（见 5.2，**无短选项**） | `--imap crcrlf` |
| `--omap <映射>` | 输出字符映射（**无短选项**） | `--omap lfcrlf` |
| `--emap <映射>` | 本地回显字符映射 | `--emap crcrlf` |
| `-t, --send-cmd <命令>` | 自定义发送文件外部程序 | `-t "sx -vv"` |
| `-r, --receive-cmd <命令>` | 自定义接收文件外部程序 | `-r "rx -vv"` |
| `-e, --escape <字符>` | 修改转义字符（默认 `a`，即 `Ctrl+A`） | `-e b` |
| `-n, --no-escape` | 禁用转义字符（退出须用 `--exit` 或杀进程） | `-n` |
| `-c, --echo` | 本地回显（设备不回显时用） | `-c` |
| `-q, --quiet` | 静默模式，不打印启动横幅 | `-q` |
| `-i, --noinit` | 不发送初始化序列 | `-i` |
| `-r, --noreset` | 退出时不复位终端设置 | `--noreset` |
| `-u, --hangup` | 退出时挂断线路（设备感知 DTR 掉线） | `-u` |
| `-l, --nolock` | 不使用锁文件（允许同设备多开，注意风险） | `--nolock` |
| `-x, --exit-after <ms>` | 运行指定毫秒后自动退出（脚本抓日志） | `-x 5000` |
| `-X, --exit` | 立即退出 | |
| `-T, --txdelay <nsec>` | 字节间发送延迟，慢速单片机防丢字符 | `-T 2000` |
| `-M, --minimal-cmds` | 精简命令集 | |
| `--lower-rts` / `--raise-rts` | 启动后拉低 / 拉高 RTS | 见 7.6 |
| `--lower-dtr` / `--raise-dtr` | 启动后拉低 / 拉高 DTR | 见 7.6 |
| `-V, --version` / `-h, --help` | 版本 / 帮助 | |

> ⚠️ **短选项版本差异**：`-p`/`-s`/`-y`、`-i`/`-o`、`-l` 这些字母在不同发行版打包的 picocom 里含义不同。**写脚本时全部用长选项**（`--baud`、`--databits`、`--stopbits`、`--parity`、`--flow`、`--imap`），换机器不会静默错位。
>
> 另外：`-b` 必须显式给出。picocom 默认 9600，而多数开发板是 115200，这是新手"乱码/无输出"最常见的原因。

### 5.2 字符映射（imap / omap）

映射值由一组关键字拼成，常用关键字：

| 关键字 | 作用 |
| --- | --- |
| `crlf` | `CR` → `LF` |
| `crcrlf` | `CR` → `CR + LF`（设备要 CR+LF 时用） |
| `lfcr` | `LF` → `CR` |
| `lfcrlf` | `LF` → `CR + LF` |
| `igncr` | 忽略输入的 `CR` |
| `ignlf` | 忽略输入的 `LF` |
| `delbs` | `DEL`(0x7F) → `BS`(0x08)（退格乱码时用） |
| `bsdel` | `BS` → `DEL` |
| `spchex` | 特殊字符（除 CR/LF/TAB）显示为 hex |
| `tabhex` / `crhex` / `lfhex` | TAB / CR / LF 显示为 hex |
| `8bithex` | 8 位字符显示为 hex |
| `nrmhex` | 普通 ASCII 也显示为 hex（全 hex 查看） |
| `upper` / `lower` | 转大写 / 转小写 |

> 上表来自本机 `picocom --help` 的 `<map>` 列表，无 `parmrk`、`istrip` 等项（那是别的工具的说法），以实际版本为准。

典型场景：

```bash
# 敲回车命令不生效 —— 设备要 CR+LF
picocom -b 115200 --imap crcrlf /dev/ttyUSB0

# 退格键变成乱码 —— DEL 与 BS 不匹配
picocom -b 115200 --imap delbs  /dev/ttyUSB0
```

### 5.3 自定义波特率

```bash
# picocom 支持任意数值，不限于标准速率
picocom -b 250000 /dev/ttyUSB0
picocom -b 1000000 /dev/ttyUSB0
```

若报 `Invalid baud rate`，说明该 USB 转串口芯片或驱动不支持该速率，换 FTDI/CP210x 通常兼容性更好。

---

## 6. 快捷键（转义序列）

picocom 的转义字符默认是 `Ctrl+A`：**先按 `Ctrl+A`，松开，再按下一个键**。

| 组合 | 功能 |
| --- | --- |
| `Ctrl+A` `Ctrl+X` | **退出 picocom**（提示 `Terminating...` 后回到 shell） |
| `Ctrl+A` `Ctrl+Q` | 退出且不做任何清理（设备卡死 / 无响应时用） |
| `Ctrl+A` `Ctrl+H` | 显示帮助（列出当前版本支持的全部快捷键） |
| `Ctrl+A` `Ctrl+C` | 切换本地回显 |
| `Ctrl+A` `Ctrl+W` | 切换输入流控挂起/恢复 |
| `Ctrl+A` `Ctrl+S` | 发送文件（调用 `-t/--send-cmd` 指定的程序） |
| `Ctrl+A` `Ctrl+R` | 接收文件（调用 `-r/--receive-cmd` 指定的程序） |
| `Ctrl+A` `Ctrl+B` | 发送 break 信号 |
| `Ctrl+A` `Ctrl+F` | 开关日志记录（`--logfile`） |
| `Ctrl+A` `Ctrl+D` | 关闭 / 重新打开串口（设备复位后不必退出重进） |
| `Ctrl+A` `Ctrl+V` | 显示版本与当前串口设置 |
| `Ctrl+A` `Ctrl+A` | 发送一个字面 `Ctrl+A`（透传给设备） |

> 与 `screen` 不同，picocom **没有** `Ctrl+A` `K` 之类的杀会话键，退出只有上面两种。若 `--no-escape`/`-n` 禁用了转义，只能用 `--exit`（启动时加 `-X`）或另开终端 `kill` 掉进程。

> 设备一直狂打日志、`Ctrl+A` 像没反应时：等一个输出间隙，**连按两次** `Ctrl+A`（第一次是转义，第二次触发命令表），再按 `Ctrl+X`。仍无效应从另一个终端 `pkill -f picocom`。

---

## 7. 常用场景

### 7.1 调试嵌入式板卡串口

```bash
# 创龙 / 瑞芯微 / 全志开发板常见参数
picocom -b 115200 -d 8 -y n -p 1 -f n /dev/ttyUSB0
```

板卡上电后应能看到 U-Boot 和内核启动日志。若一片空白，按回车看是否有登录提示符。

### 7.2 记录启动日志到文件

```bash
picocom -b 115200 --logfile boot.log /dev/ttyUSB0
```

picocom 写日志是**行缓冲、实时刷盘**的（v2024-07 无 `-g` 之类的刷新开关），断电或异常退出也不易丢数据，适合抓偶发启动失败。

日志会原样包含设备输出的 ANSI 转义序列（彩色日志的 `\033[...]`），事后 `cat` 可能显示乱花；需要干净文本时可用 `sed -r "s/\\x1B\\[[0-9;]*[mK]//g" boot.log` 过滤。

### 7.3 固化默认参数（picocom 没有配置文件）

**重要**：picocom 官方手册明确写着 *"Picocom does not support config files"* —— **不存在 `~/.picocomrc`**（网上很多教程写错了）。要固定常用参数，用 alias 或 shell 参数替换：

```bash
# 方式一：alias（写进 ~/.bashrc）
alias pc='picocom -b 115200 -d 8 -y n -p 1 -f n'
# 之后直接：
pc /dev/ttyUSB0

# 方式二：参数文件 + 命令替换（每行一个选项）
cat > ~/.picocom_args <<'EOF'
-b 115200
-d 8
-y n
-p 1
-f n
EOF

picocom $(cat ~/.picocom_args) /dev/ttyUSB0
# bash 可用更短的写法：
picocom $(<~/.picocom_args) /dev/ttyUSB0
```

> 说明：
> - 手册推荐的正是这两种做法，行为完全等价于手打参数。
> - 参数文件里的写法是**命令行选项**（带 `-`），不是 `baud 115200` 这种 `key value` 格式。
> - 排查"参数怎么改都不生效"时，先检查 shell 里是否有历史 alias：`alias picocom`、`type picocom`。

### 7.4 配合 XMODEM/YMODEM 传文件

先装工具：

```bash
sudo apt install lrzsz
```

```bash
# 板卡端执行接收命令后，在 picocom 里按 Ctrl+A Ctrl+S 选文件发送
picocom -b 115200 -t "sx -vv" -r "rx -vv" /dev/ttyUSB0
```

> 提示：XMODEM/YMODEM 对线路质量敏感，传输失败时降低波特率（如 57600）重试。

### 7.5 让设备共享给脚本或其它程序

picocom 会创建锁文件 `/var/lock/LCK..ttyUSB0`，防止同一串口被多程序占用。若的确需要多个客户端：

```bash
picocom --nolock /dev/ttyUSB0
```

> 风险：多程序同时读同一串口会导致数据被"抢"，一般不建议。需要多端共享时更合适的是 `socat` 做虚拟串口转发。

### 7.6 触发板卡复位（DTR/RTS）

某些开发板把 DTR/RTS 接到复位或进入烧写模式的引脚：

```bash
picocom -b 115200 --lower-rts --lower-dtr /dev/ttyUSB0   # 启动即拉低
```

### 7.7 退出后串口被占用 / 打不开

```bash
# 查谁在占用
sudo lsof /dev/ttyUSB0
sudo fuser -v /dev/ttyUSB0

# 清理残留锁文件（picocom 异常退出时）
sudo rm -f /var/lock/LCK..ttyUSB0
```

---

## 8. 故障排查

| 现象 | 可能原因 | 处理 |
| --- | --- | --- |
| `Permission denied` | 用户不在 `dialout` 组 | `sudo usermod -aG dialout $USER` 后重新登录 |
| `No such file or directory` | 设备名不对 / 未插好 | `ls /dev/ttyUSB*`、`dmesg \| tail` 确认 |
| `Device or resource busy` | 其它程序（minicom、screen、串口助手）占用 | `lsof`/`fuser` 查占用，或清 `/var/lock/LCK..*` |
| 输出全是乱码 | 波特率不匹配（最常见）、校验/数据位不一致 | 试 115200 / 57600 / 9600，确认 `-b -d -y -p` |
| 完全没有输出 | 线序错（TX/RX 未交叉）、只供电数据线、板卡未上电、串口被选错 | 换线、交叉 TX/RX、按回车；`dmesg \| tail` 确认插的是哪个口 |
| 能看不能发 / 回车无效 | 换行符不匹配 | `--imap crcrlf`；或检查流控 `-f n` |
| 退格键乱码 | DEL/BS 不匹配 | `--imap delbs` |
| `Invalid baud rate` | 芯片/驱动不支持该速率 | 换标准速率；换 FTDI/CP210x |
| 输入被吞 / 偶尔卡住 | 硬件流控被打开但线没接 RTS/CTS | `-f n` 关闭流控 |
| 退出后终端异常（无回显） | 终端模式未恢复 | 执行 `stty sane` 或 `reset` |
| `Ctrl+A` 无反应 | 无反应是因为设备在狂发数据，转义被吞 | 等输出间隙连按两次 `Ctrl+A`；或 `Ctrl+A Ctrl+F` 先停日志 |

---

## 9. 命令速查

```bash
# 安装
sudo apt install picocom

# 权限
sudo usermod -aG dialout $USER        # 重新登录生效

# 查串口
ls /dev/ttyUSB* /dev/ttyACM*
dmesg | grep -i ttyUSB
ls -l /dev/serial/by-id/

# 最常用
picocom -b 115200 /dev/ttyUSB0

# 完整参数
picocom -b 115200 -d 8 -y n -p 1 -f n /dev/ttyUSB0

# 记录日志到文件（实时写入）
picocom -b 115200 --logfile boot.log /dev/ttyUSB0

# 换行 / 退格修正
picocom -b 115200 --imap crcrlf /dev/ttyUSB0
picocom -b 115200 --imap delbs /dev/ttyUSB0

# 传文件（需先装 lrzsz）
picocom -b 115200 -t "sx -vv" -r "rx -vv" /dev/ttyUSB0

# 脚本里固定跑 5 秒抓日志后自动退出
picocom -b 115200 --logfile boot.log --exit-after 5000 /dev/ttyUSB0

# 查占用 / 清锁
sudo lsof /dev/ttyUSB0
sudo rm -f /var/lock/LCK..ttyUSB0

# Buildroot 目标板（编译时）
echo 'BR2_PACKAGE_PICOCOM=y' >> configs/<board>_defconfig
make picocom-rebuild
```

常用快捷键：

```text
Ctrl+A  Ctrl+X   退出
Ctrl+A  Ctrl+Q   强制退出
Ctrl+A  Ctrl+H   帮助
Ctrl+A  Ctrl+F   日志开/关
Ctrl+A  Ctrl+D   关闭/重开串口
Ctrl+A  Ctrl+B   发送 break
```

---

## 10. 与其它工具对比

| 特性 | picocom | minicom | screen | SerialRUN |
| --- | --- | --- | --- | --- |
| 体积 / 依赖 | 极小 | 中等 | 小 | 大（GUI） |
| 界面 | 命令行直连 | 菜单 + 配置 | 多会话终端复用 | 图形化多面板 |
| 参数直观度 | 高（纯命令行） | 中（需进菜单） | 低 | 高（下拉选择） |
| 任意波特率 | 支持 | 支持 | 有限 | 支持 |
| 日志记录 | `--logfile` | 有 | 需 `logfile` | 内置 |
| XMODEM/YMODEM | 配合 lrzsz | 内置 | 需外部 | 内置 |
| 协议分析 / Modbus | 无 | 无 | 无 | 内置 |

**选型建议**：临时调试、脚本化、远程 SSH 里操作 → picocom；需要多窗口协议分析（Modbus/CAN）→ SerialRUN 之类的图形工具。

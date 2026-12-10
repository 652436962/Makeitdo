# openrockcli 使用说明

> 项目地址：https://github.com/dshanpi/openrockcli
> 版本：openrockcli 1.2.0（`/usr/local/bin/openrockcli`）
> 依赖：Rockchip `upgrade_tool` v2.30（`/usr/local/bin/upgrade_tool`）+ libusb
> 实测环境：Deepin 25 x86_64，Forlinx OK3562（RK3562）
> 说明：固件级命令在 Linux 上委托 `upgrade_tool` 完成；`scan` 与低层命令用自己的 libusb 实现

## 1. 它是什么

OpenRockCLI 是面向 Rockchip SoC 的命令行 + 轻量 TUI 固件烧写工具。它保留原有的
Rockchip maskrom/loader 低层命令，并增加与 OpenixCLI 兼容的设备扫描和 `update.img`
烧写流程（`scan`、`flash`、`tui`）；另外提供 Rockchip 固件辅助命令
`devices`、`inspect`、`unpack`。

`update.img` 的烧写使用 SDK 自带的 `upgrade_tool`，低层 RockUSB 命令直接走 libusb。
具体对应关系：`flash` 走 `UF`（partition 模式先 `EXF` 再 `DI`/`WL`）、`inspect` 走
`SFI`、`devices` 走 `LD`、`unpack` 走 `EXF`；`scan` 和低层命令不经过它。
所以 `upgrade_tool` 找不到或不可执行时，`flash` / `devices` / `inspect` /
`unpack` 都会失败。

## 2. 全局选项

```bash
openrockcli --help
openrockcli --version
```

| 选项 | 说明 |
| --- | --- |
| `-v, --verbose` | 详细输出 |
| `-h, --help` | 帮助 |
| `-V, --version` | 版本 |

低层命令不在主帮助里，查看方式：

```bash
openrockcli help low-level
```

## 3. 命令总览

| 命令 | 作用 | 实现 |
| --- | --- | --- |
| `scan` | 扫描 USB 上的 Rockchip 设备 | 自身 libusb |
| `flash <FIRMWARE>` | 烧写 `update.img` | `upgrade_tool UF` / `EXF` + `DI`/`WL` |
| `inspect <FIRMWARE>` | 解析镜像头与包内条目 | `upgrade_tool` |
| `unpack <FIRMWARE> <DIR>` | 解包固件到目录 | `upgrade_tool EXF` |
| `devices` | 用 upgrade_tool 列设备 | `upgrade_tool LD` |
| `tui` | 交互式界面 | — |
| `help low-level` | 低层 RockUSB 命令 | 自身 libusb |

## 4. 依赖与权限

### 4.1 upgrade_tool

GitHub README 明确写了 `flash`、`devices`、`inspect`、`unpack` 使用 Rockchip
`upgrade_tool`。本机实测也确认了调用关系（用一层包装脚本记录传给
`upgrade_tool` 的参数）：

```
openrockcli devices                → upgrade_tool LD
openrockcli inspect update.img     → upgrade_tool SFI update.img
```

按 README，`flash` 走 `upgrade_tool UF`；`partition` 模式先 `EXF` 解包，
已知分区用 `DI`、其余按 `parameter.txt` 用 `WL`；`unpack` 走 `EXF`。
这两条没有在真机烧写中逐条验证，依据是上游 README 和二进制里的调用字符串。

默认查找路径是仓库自带的
`tools/linux/Linux_Upgrade_Tool/Linux_Upgrade_Tool/upgrade_tool`；
本机安装在 `/usr/local/bin/upgrade_tool`（v2.30），旁边有 `config.ini`。
可以用环境变量覆盖：

```bash
OPENROCKCLI_UPGRADE_TOOL=/path/to/upgrade_tool openrockcli devices
```

注意：覆盖路径不是可执行文件时会回退到默认路径，不一定报错。实测把
`OPENROCKCLI_UPGRADE_TOOL` 指到 `/nonexistent/upgrade_tool`，`inspect`
仍然成功，因为最终用回了 `/usr/local/bin/upgrade_tool`。

`config.ini` 里的注释选项（`log_dir`、`usb3_transfer_on` 等）由 upgrade_tool
读取，openrockcli 不解析。

### 4.2 udev

上游附带 `99-openrockcli.rules`，本机已安装到 `/etc/udev/rules.d/`。
规则覆盖 `2207` 下的一批 PID（含 Loader 常用的 `350d`、`330d` 等），
权限设为 `MODE="0666"`、`GROUP="users"`，并关闭 USB 自动挂起。

改规则后刷新：

```bash
sudo udevadm control --reload
```

### 4.3 设备模式

- `loader`：正常烧写模式，`update.img` 大多在此时烧；
- `maskrom`：芯片级恢复模式；低层命令里的 `maskrom` 只能在 maskrom 下用，
  且执行其他低层命令前必须先跑它。

## 5. scan

```bash
openrockcli scan
openrockcli scan -l     # -l 即 --detailed
```

本机实测输出（板子当时在系统里，ADB 接口在线）：

```
Scanning USB devices...

Bus  Port  VID:PID    Mode      Chip
---  ----  ---------  --------  --------
005  2.3   2207:0006  loader    UNKNOWN
```

注意这个**误报**：`2207:0006` 是板子的 ADB 接口，不是 Loader。
openrockcli 只按 USB 描述符判断，会把它标成 `loader / UNKNOWN`。
板子真正进入 Loader 时 PID 应为 `2207:350d`，此时 `Chip` 一列才会显示型号。

`-l` 在 1.2.0 上输出与简表相同，详细字段以实际版本为准。

## 6. devices

```bash
openrockcli devices
```

本机实测（设备不在真正的 Loader 模式）：

```
Using /usr/local/bin/config.ini
List of rockusb connected(0)
```

它等价于 `upgrade_tool LD`，看不到设备时先确认板子是否在 Loader/Maskrom，
以及 `upgrade_tool` 是否找对了 `config.ini`。

## 7. inspect

只读，不连设备：

```bash
openrockcli inspect update.img
```

实测对象：OK3562 的 `update.img`（5.79 GB RKFW）。真实输出：

```
Inspecting firmware...
Firmware: /…/update/Image/update.img
Size: 5.79 GB
Type: Update Firmware
Chip Tag: 3562
Version: 1.0.00
Build Time: 2026-11-12 17:08:01
Entry Count: 10
  [00] package-file             partition=-            type=-          offset=0x71226 size=0xe1
  [01] parameter.txt            partition=parameter    type=parameter  offset=0x71a26 size=0x213
  [02] MiniLoaderAll.bin        partition=parameter    type=-          offset=0x72226 size=0x709c0
  [03] uboot.img                partition=uboot        type=image      offset=0xe3226 size=0x400000
  [04] misc.img                 partition=misc         type=image      offset=0x4e3226 size=0xc000
  [05] boot.img                 partition=boot         type=image      offset=0x4ef226 size=0x298d200
  [06] recovery.img             partition=recovery     type=image      offset=0x2e7ca26 size=0x327da00
  [07] rootfs.img               partition=rootfs       type=image      offset=0x60faa26 size=0x161f00000
  [08] oem.img                  partition=oem          type=image      offset=0x167ffaa26 size=0x14a6000
  [09] userdata.img             partition=userdata     type=image      offset=0x1694a0a26 size=0x926b000
```

要点：

- `Entry Count` 是包内条目数，不等于分区数；
- `offset` / `size` 是十六进制字节偏移，不是扇区号；
- `Chip Tag: 3562` 与板子型号要对上；
- 分区边界以包内 `parameter.txt` 为准，`inspect` 只列条目。

## 8. unpack

```bash
openrockcli unpack update.img ./unpacked
```

- 语法是两个位置参数：固件、输出目录（不像 openixcli 用 `-o`）；
- 内部调用 `upgrade_tool EXF`，目录不存在时是否自动创建本机未验证；
- 5 GB 级固件展开后占用接近原镜像，先留足空间；
- 本机未实测（需要写入约 5.8 GB）。

## 9. flash

```bash
openrockcli flash [OPTIONS] <FIRMWARE>
```

| 选项 | 默认 | 说明 |
| --- | --- | --- |
| `-b, --bus <BUS>` | 自动 | USB 总线号 |
| `-P, --port <PORT>` | 自动 | USB 端口号 |
| `-V, --verify <true\|false>` | `true` | 写后校验偏好 |
| `--no-verify` | — | 关闭校验偏好 |
| `-m, --mode <MODE>` | `full_erase` | `partition` / `keep_data` / `partition_erase` / `full_erase` |
| `-p, --partitions <LIST>` | 无 | 逗号分隔分区名 |
| `-a, --post-action <ACTION>` | `reboot` | `reboot` / `poweroff` / `shutdown` |

模式：

| 模式 | 行为 |
| --- | --- |
| `full_erase` | 全盘擦除后烧写（默认，最危险） |
| `partition` | 只烧 `-p` 指定的分区 |
| `keep_data` | 保留用户数据 |
| `partition_erase` | 先擦指定分区再烧 |

### 9.1 分区烧写：没有独立子命令

`openrockcli` 没有 `flash-partition` 之类的单独命令，分区烧写就是 `flash` 的一种模式：

```bash
# 只烧 boot 和 rootfs
openrockcli flash update.img --mode partition --partitions boot,rootfs

# 先擦掉再写
openrockcli flash update.img --mode partition_erase --partitions userdata
```

- `--partitions` 的值是镜像内 `parameter.txt` 里的分区名，不是扇区号；
- 底层是先用 `upgrade_tool EXF` 解包，已知分区走 `DI`，其余按 `parameter.txt`
  解析偏移后用 `WL` 写；
- 低层命令表里也没有“按分区”接口，只有 `flash read/write/erase <sector>`
  这种按扇区的操作；要按分区写只能自己从 `parameter.txt` 换算起始扇区；
- 如果只拿到单个分区镜像（boot.img、rootfs.img），可以把它当固件整包之外的 RAW
  数据，用低层 `flash write <sector> <file>` 写到对应起始扇区。

示例：

```bash
# 整包烧写（默认全盘擦除 + 重启）
openrockcli flash update.img

# 多设备时指定总线/端口（来自 scan）
openrockcli flash update.img --bus 1 --port 5

# 只烧 boot、uboot、misc、recovery
openrockcli flash update.img --mode partition \
  --partitions boot,uboot,misc,recovery

# 保留用户数据
openrockcli flash update.img --mode keep_data

# 烧完关机（映射为 upgrade_tool UF -noreset）
openrockcli flash update.img --post-action poweroff
```

实现细节（来自上游 README，1.2.0 行为）：

- 整包烧写 = `upgrade_tool UF <firmware>`；
- `partition` 模式先用 `EXF` 解包，已知分区走 `DI`，rootfs/oem/userdata 等
  按 `parameter.txt` 解析后用 `WL` 写；
- `poweroff` / `shutdown` 映射为 `UF -noreset`，即不自动重启；
- `-b/-P`、非 partition 模式和 verify 参数主要是为命令兼容而接受，
  最终怎么烧由 `upgrade_tool` 决定，`--verify` 不代表一定做了逐字节回读。

支持的 `-p` 分区名：`boot`、`uboot`、`misc`、`recovery`、`kernel`、`system`、
`trust`、`resource`、`rootfs`、`oem`、`userdata` 等。名字必须与镜像内
`parameter.txt` / 包内条目一致。

## 10. 低层命令（实验性）

```bash
openrockcli help low-level
```

| 命令 | 作用 |
| --- | --- |
| `maskrom <ddr> <usbplug> [--rc4-off]` | Maskrom 模式初始化芯片 |
| `download <loader>` | Maskrom 下下载并运行 Loader |
| `upgrade <loader>` | Loader 模式下升级 Loader |
| `ready` | 查询芯片是否就绪 |
| `version` | 读芯片版本 |
| `capability` | 读能力信息 |
| `reset [maskrom]` | 复位到正常模式或 Maskrom |
| `dump <address> <length>` | 十六进制转储内存 |
| `read <address> <length> <file>` | 读内存到文件 |
| `write <address> <file>` | 写文件到内存 |
| `exec <address> [dtb]` | 调用指定地址的函数 |
| `otp <length>` | 转储 OTP |
| `sn` / `sn <string>` | 读 / 写序列号 |
| `vs dump/read/write …` | 读写 vendor storage |
| `storage [index]` | 读 / 切换存储介质 |
| `flash` | 探测 Flash 并显示信息 |
| `flash erase <sector> <count>` | 按扇区擦除 |
| `flash read <sector> <count> <file>` | 按扇区读 |
| `flash write <sector> <file>` | 按扇区写 |

还有 `extra maskrom-*` 系列（ARM32/ARM64 的转储、写入、执行）。

注意：

- 低层命令的地址从 0 开始计，不是 SDRAM 物理地址；
- `maskrom` 只能在 Maskrom 模式执行，且执行其他低层命令前必须先跑它；
- 部分 U-Boot 的 rockusb 驱动把 dump 限制在前 32 MB，需要打
  `RKUSB_READ_LIMIT_ADDR` 补丁；
- 这些命令会直接读写内存/Flash，误用可能让板子无法启动。

## 11. tui

```bash
openrockcli tui
```

交互式界面，适合手动看设备、选镜像、看进度；脚本仍建议用子命令。

## 12. 实测情况与边界

| 项目 | 结果 |
| --- | --- |
| 版本 | openrockcli 1.2.0 + upgrade_tool v2.30 |
| `scan`（ADB 接口在线） | 把 `2207:0006` 标成 `loader / UNKNOWN`（误报） |
| `devices` | `List of rockusb connected(0)`，与设备真实模式一致 |
| `flash`（不带固件） | `Error: Device not found` |
| `inspect` 5.79 GB RKFW | 成功：10 个条目、Chip Tag 3562、Build Time 2026-11-12 17:08:01 |
| `flash <update.img>` | 未实测（本机未用该工具烧写） |
| `unpack` / `tui` / 低层命令 | 未实测 |

## 13. 与 rkdevtool-next-cli 的区别

| 维度 | openrockcli | rkdevtool-next-cli |
| --- | --- | --- |
| 烧写后端 | `upgrade_tool`（外部进程） | 自带 nusb 实现 |
| 整包烧写 | 委托 `UF` | 原生解析 RKFW/RKAF |
| 设备扫描 | 自身 libusb，只看描述符 | RockUSB 实际探测，ADB 口不列出 |
| 授权模型 | 无 `--allow-flash` | 必须 `--allow-flash` |
| 读后校验 | 依赖 upgrade_tool | 写入前整包 CRC，无写后回读 |
| 低层命令 | 固定命令表（read/write/erase…） | `maintenance` 子命令（rl/wl/wlx/ppt…） |
| 设备选择 | `-b/-P` | `--device <scan 返回的 id>` |

两者都装时建议只让一个占用 USB；`upgrade_tool` 与 nusb 同时打开同一设备会失败。

## 14. 常见问题

| 现象 | 处理 |
| --- | --- |
| `scan` 显示 `2207:0006 loader UNKNOWN` | 这是 ADB 口误报；`adb reboot loader` 后 PID 应变为 `350d` |
| `devices` 显示连接数 0 | 板子不在 Loader/Maskrom，或 upgrade_tool 的 `config.ini` 路径不对 |
| `Error: Device not found` | 确认 Loader/Maskrom、USB 线、udev 权限 |
| `flash` 找不到 upgrade_tool | 安装到默认路径，或设 `OPENROCKCLI_UPGRADE_TOOL` |
| 只想换一个分区 | `--mode partition --partitions …`，别用默认 `full_erase` |
| 烧完没重启 | 检查 `--post-action`；`poweroff/shutdown` 对应 `UF -noreset` |
| 读 Flash 超过 32 MB 失败 | U-Boot rockusb 驱动限制，见上游补丁说明 |

## 15. 参考

- 低层命令：`openrockcli help low-level`
- 本机组件：`/usr/local/bin/openrockcli`、`/usr/local/bin/upgrade_tool`、
  `/usr/local/bin/config.ini`、`/etc/udev/rules.d/99-openrockcli.rules`

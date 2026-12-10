# openixcli 使用说明

> 项目地址：https://github.com/YuzukiTsuru/OpenixCLI
> 版本：openixcli 0.2.4（`/usr/local/bin/openixcli`，Linux x64 静态链接）
> 用途：全志（Allwinner）芯片的 IMAGEWTY 固件烧写、解析、解包与格式转换
> 实测环境：Deepin 25 x86_64；本机无全志设备在线，设备相关命令未实测

## 1. 它是什么

OpenixCLI 是用 Rust 编写的全志（Allwinner）芯片命令行 + TUI 固件烧写工具，
支持 **FEL（USB Boot）** 与 **FES（U-Boot）** 两种模式，用于把固件烧写到
全志 SoC 设备，支持多种烧写模式、写后校验、分区选择和 raw 镜像写入。

固件格式是 Allwinner 的 IMAGEWTY 包（常见为 `*.img`），工具按包内的 image
header、embedded files 和 MBR 分区表工作。

## 2. 全局选项

```bash
openixcli --help
openixcli --version
```

| 选项 | 说明 |
| --- | --- |
| `-v, --verbose` | 输出详细过程 |
| `--backend <auto\|libusb\|winusb>` | USB 后端；Linux 默认 `auto`（libusb） |
| `-h, --help` | 帮助 |
| `-V, --version` | 版本 |

注意：子命令 `flash` 的 `-V` 是 `--verify`，不是版本号。`openixcli -V` 打印版本，
`openixcli flash -V false` 是关闭写后校验。

## 3. 命令总览

| 命令 | 作用 | 需要设备 |
| --- | --- | --- |
| `scan` | 扫描连接的全志设备 | 是 |
| `flash <FIRMWARE>` | 烧写 IMAGEWTY 固件 | 是 |
| `inspect <FIRMWARE>` | 解析镜像头、内嵌文件、MBR 分区 | 否 |
| `unpack <FIRMWARE>` | 解包内嵌文件与分区镜像到磁盘 | 否 |
| `convert <FIRMWARE>` | IMAGEWTY 转 raw 编程器镜像 | 否 |
| `raw <FIRMWARE> <IMAGE>` | 用私有 IMAGEWTY 引导，按块写裸盘镜像 | 是 |
| `tui` | 交互式 TUI | 视操作而定 |

## 4. 前置条件

1. 板子进入 **FEL** 或 **FES** 模式，USB 线连接主机；
2. 主机能访问该 USB 设备。Linux 下普通用户通常需要 udev 规则或 root；
   OpenixCLI 上游 README 未提供 udev 规则，这一点要按发行版自行处理；
3. 依赖 libusb（本机为静态链接构建，无需额外安装）；
4. 只接一台设备时可不传 `-b/-P`；多台时必须指定总线与端口。

扫描确认：

```bash
openixcli scan
openixcli scan --detailed
```

没有设备时输出：

```
Scanning USB devices...

Error: Device not found
```

## 5. scan

```bash
openixcli scan            # 简表
openixcli scan -l         # 详细信息（-l 即 --detailed）
```

`-b/--bus` 与 `-P/--port` 的值来自 `scan` 的结果。每次插拔后总线/端口可能变化，
脚本里不要写死。

## 6. inspect

只读解析固件，不连设备：

```bash
openixcli inspect firmware.img
```

实测对象：OKT527 Linux 镜像 `t527_linux_okt527_uart0.img`（5.0 GB，IMAGEWTY）。

```
Image Header
  Magic           : IMAGEWTY
  Header version  : 0x00000300
  Image size      : 4.96 GB (5327107072 bytes)
  Embedded files  : 49
  Attr            : 0x04d00000
  Version         : 0x00100234
  Encrypted       : false
```

内嵌文件（节选）：

```
  filename                           type               size       offset
  sys_config.fex                     COMMON          17.1 KB        51200
  boot0_sdcard.fex                   12345678        72.0 KB       373760
  u-boot.fex                         12345678        1.12 MB       447488
  fes1.fex                           FES             46.3 KB      1630208
  boot_package.fex                   12345678        1.56 MB      1678336
  vmlinux.fex                        12345678      164.98 MB      4291584
  boot.fex                           RFSFAT16        37.09 MB    179558400
  rootfs.fex                         RFSFAT16        1.50 GB    218448896
  vendor.fex                         RFSFAT16       256.00 MB   1829058560
  userdata.fex                       RFSFAT16        1.37 GB   3859099648
```

MBR 分区（address / length 按 512 字节扇区理解）：

```
MBR Partitions
  Partitions: 13, magic: softw411
  name             class               address         length ro
  boot-resource    DISK                  32768          65536 rw
  env              DISK                  98304          32768 rw
  boot             DISK                 131072         131072 rw
  misc             DISK                 262144         131072 rw
  rootfs           DISK                 393216        4194304 rw
  vendor           DISK                4587520        1048576 rw
  updater          DISK                5636096        4194304 rw
  eng_system       DISK                9830400        1048576 rw
  sys-prod         DISK               10878976        1048576 rw
  chip-prod        DISK               11927552        1048576 rw
  chip_ckm         DISK               12976128        1048576 rw
  userdata         DISK               14024704       16482304 rw
  UDISK            DISK               30507008              0 rw
```

烧写前重点核对：`Encrypted`、镜像大小、分区地址与长度、分区数量。
`Encrypted: true` 的包不要直接套用普通流程。

## 7. unpack

```bash
openixcli unpack firmware.img -o ./out
```

- 解出 image header 里的内嵌文件（`.fex`）和 MBR 分区镜像；
- 不访问 USB；
- `-o` 省略时的默认输出位置以实际提示为准，脚本里建议显式指定；
- 5 GB 级别的包解包后占用会接近或超过原镜像，先留足磁盘。

## 8. flash

```bash
openixcli flash [OPTIONS] <FIRMWARE>
```

| 选项 | 默认 | 说明 |
| --- | --- | --- |
| `-b, --bus <BUS>` | 自动 | USB 总线号 |
| `-P, --port <PORT>` | 自动 | USB 端口号 |
| `-V, --verify <true\|false>` | `true` | 写后校验 |
| `-m, --mode <MODE>` | `full_erase` | 烧写模式，见下表 |
| `-p, --partitions <LIST>` | 无 | 逗号分隔的分区名 |
| `-a, --post-action <ACTION>` | `reboot` | `reboot` / `poweroff` / `shutdown` |

烧写模式：

| 模式 | 行为 |
| --- | --- |
| `partition` | 只烧指定分区 |
| `keep_data` | 保留用户数据后烧写 |
| `partition_erase` | 先擦除指定分区再烧写 |
| `full_erase` | 全盘擦除后烧写（默认，破坏性最强） |

分区烧写没有单独的子命令，用 `flash` 的模式实现；分区名取自 `inspect` 输出的
MBR 分区表（如 `boot`、`rootfs`、`vendor`、`userdata`），不是扇区号：

```bash
openixcli flash firmware.img --mode partition --partitions "boot,rootfs"
openixcli flash firmware.img --mode partition_erase --partitions "userdata"
```

单文件烧写边界（0.2.4 源码行为）：

- `flash` 的 `<FIRMWARE>` 必须是完整 IMAGEWTY 包；直接传 `boot.img`、
  `vmlinux.fex` 这类单文件会在访问 USB 前解析失败；
- `--partitions` 只匹配镜像 MBR 分区表里的名字（`boot`、`rootfs`、`vendor`…），
  不能用来选包内文件（`vmlinux.fex`、`boot.fex`）；
- 内核通常不是独立 MBR 分区：它要么是包内 `vmlinux.fex`，要么包含在 `boot.fex`
  里，所以只能整包烧写或整烧 `boot` 分区；
- 唯一能写任意镜像是 `raw`，但它固定全盘擦除、关闭校验、写完重启，
  不适合当做“只更新一个分区”的手段。

示例：

```bash
# 默认：全盘擦除 + 写后校验 + 完成后重启
openixcli flash firmware.img

# 多设备时指定总线/端口
openixcli flash firmware.img --bus 1 --port 5

# 只烧 boot 和 rootfs
openixcli flash firmware.img --mode partition --partitions "boot,rootfs"

# 保留用户数据
openixcli flash firmware.img --mode keep_data

# 关闭写后校验（不推荐）
openixcli flash firmware.img --verify false

# 烧完关机
openixcli flash firmware.img --post-action poweroff
```

注意：

- 默认 `full_erase` 会清掉整盘数据，包括 UDISK / userdata；
- `--partitions` 的名字取自 `inspect` 的 MBR 分区表，不要写 RK 平台的分区名；
- 烧写完成后按 `--post-action` 处理，默认自动重启；
- 失败后不要盲目重复提交，先回 `scan` 确认设备仍在 FEL/FES。

## 9. convert

把 IMAGEWTY 包转成可直接写入存储介质的 raw 编程器镜像：

```bash
openixcli convert firmware.img --target emmc -o firmware-emmc.img
```

| 选项 | 默认 | 说明 |
| --- | --- | --- |
| `-t, --target` | `emmc` | `spinor` / `sdcard` / `emmc` / `sdnand` / `ufs` |
| `-o, --output` | 自动 | 输出 raw 镜像路径 |
| `--logic-offset` | 自动 | 逻辑分区偏移（512 字节扇区） |
| `--uboot-start` | 自动 | SPI NOR 的 U-Boot 偏移（扇区） |
| `--nor-size` | 16 | SPI NOR 容量（MiB） |
| `--storage-size` | `auto` | GPT 目标容量，如 `8GB`、`512MB` |
| `--secure` | `auto` | `auto` / `enabled` / `disabled`，安全启动组件 |

`sdnand` 复用 eMMC 引导布局；`spinor` 需要正确的 `--nor-size` 与 `--uboot-start`
（未给时自动探测）。

## 10. raw

用私有 IMAGEWTY 包引导，再把标准 raw 盘镜像按块写入存储：

```bash
openixcli raw boot-firmware.img disk-image.img \
  --storage sdmmc --mode logic-offset
```

| 选项 | 默认 | 说明 |
| --- | --- | --- |
| `--mode` | `logic-offset` | `command` / `logic-offset` |
| `--storage` | `sdmmc` | `sdmmc` / `ufs` / `nor` |
| `--logic-offset` | 按 storage 取默认 | 512 字节扇区 |
| `-b/-P` | 自动 | 多设备时指定 |

上游 README 给出的默认逻辑偏移是 `sdmmc` / `ufs` 40960 扇区、`nor` 2106 扇区，
`logic-offset` 模式下分区起点按 `0x100000000 - logic_offset` 计算；这些默认值可能随
版本变化，脚本里建议显式传 `--logic-offset`。

> 破坏性提醒：`raw` 总是全盘擦除、关闭下载校验、写完自动重启。
> 目标存储上的数据会全部丢失。

## 11. tui

```bash
openixcli tui
```

交互式界面，适合手动选设备、看进度；无人值守脚本仍建议用子命令。

## 12. 实测情况与边界

| 项目 | 结果 |
| --- | --- |
| `openixcli --version` | 0.2.4 |
| `inspect` T527 IMAGEWTY（5.0 GB） | 成功：49 个内嵌文件、13 个 MBR 分区、未加密 |
| `scan`（无设备） | `Error: Device not found` |
| `flash` / `unpack` / `convert` / `raw` | 本机无全志设备，未实测 |

`unpack` / `convert` 是纯本地操作，与设备无关，可以随时对有镜像的机器验证；
`flash` / `raw` 会改写设备，测试前确认固件与板型匹配。

## 13. 常见问题

| 现象 | 处理 |
| --- | --- |
| `Error: Device not found` | 板子没进 FEL/FES、USB 线只供电、或权限不足 |
| 多设备时不知选哪台 | `openixcli scan`，再用 `-b/--bus` 与 `-P/--port` |
| `--backend` 报错 | Linux 用 `auto` 或 `libusb`；`winusb` 仅 Windows |
| 烧完起不来 | 确认镜像与板型/DDR/存储介质匹配；确认 `--target` 与 `--storage` 正确 |
| 只想换一个分区 | `--mode partition --partitions "name"`，不要用默认 `full_erase` |
| 误用 `raw` 清盘 | `raw` 固定全盘擦除且不校验，操作前备份 |

## 14. 参考

- 本机帮助：`openixcli --help`、`openixcli <command> --help`

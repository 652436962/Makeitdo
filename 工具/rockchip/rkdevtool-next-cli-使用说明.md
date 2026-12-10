# rkdevtool-next-cli 使用说明

> 项目地址：https://github.com/FantasyGmm/rkdevtool-next
> 适用版本：0.1.9（2026-11-12 CI 构建，Linux x64）
> 实测环境：Deepin 25 x86_64 / glibc 2.38，Forlinx OK3562（RK3562，eMMC 7.28 GiB）
> 定位：RKDevTool Next 的无界面入口，与桌面版共用同一套 Rust 后端

## 1. 它与桌面版的关系

RKDevTool Next 是社区维护的跨平台 Rockchip 烧录工具，用 **Tauri 2 + React / TypeScript + Rust**
编写，把固件选择、Loader 下载、分区管理和运行日志整合到一个桌面窗口中；USB 通信和固件
处理都在本机完成，不依赖 Python、Qt 或外部 `rkdeveloptool`。

本文只讲它的无界面入口 `rkdevtool-next-cli`：从 Release 单独下载，与桌面版共用同一套
Rust 后端，适合脚本、远程和无人值守场景。

- 固件级命令不碰硬件：`inspect`、`unpack`；
- 设备级命令需要板子处于 Loader/Maskrom：`scan`、`flash`、`maintenance`；
- `flash` 必须显式 `--allow-flash`，否则拒绝执行；
- `maintenance` 的写设备命令必须显式 `--allow-device-write`；
- `serve` 在本机回环地址提供 MCP 服务，默认只读。

所有写入都不做回滚：写入前会校验整包，但中途取消或断开会留下写了一半的设备。

## 2. 获取与安装

Release 产物是压缩包：

```
RKDevTool-Next-CLI_0.1.9_linux-x64.tar.gz
```

解压后得到单个可执行文件 `rkdevtool-next-cli`，放到 `PATH` 即可：

```bash
tar xzf RKDevTool-Next-CLI_0.1.9_linux-x64.tar.gz
install -Dm755 rkdevtool-next-cli ~/.local/opt/rkdevtool-next/rkdevtool-next-cli
ln -sf ~/.local/opt/rkdevtool-next/rkdevtool-next-cli ~/.local/bin/rkdevtool-next-cli
rkdevtool-next-cli --version
```

> 版本坑：0.1.9 存在不同日期的构建。旧构建只有 `serve` 和 `maintenance`，
> 没有 `scan/inspect/unpack/flash`，执行时会报 `Invalid command or arguments`。
> 先跑一次不带参数的 `--help` 确认列表里有 `scan`。

GUI 侧本轮验证过：deb 包 `rk-dev-tool-next 0.1.9 amd64`（`/usr/bin/rkdevtool-next`，
桌面项 `RKDevTool Next.desktop`）与 AppImage 0.1.9（FUSE 直接运行，无需解包）。

## 3. 前置条件

### 3.1 板子进入 Loader

板子跑 Ubuntu/Linux 且 adb 可用时：

```bash
adb reboot loader
lsusb | grep 2207        # 应看到 2207:350d
```

`2207:0006` 是板子的 ADB 接口，不是 Loader，`scan` 不会列出它（返回 `[]`）。

### 3.2 USB 权限

Linux 下加一条 udev 规则即可普通用户访问（Deepin/UOS 常见已有）：

```
SUBSYSTEM=="usb", ATTR{idVendor}=="2207", MODE="0666"
```

实测无需 sudo、无 polkit 弹窗。

### 3.3 设备唯一

`maintenance` 的硬件命令要求关闭桌面版、停止 MCP 服务，且只连接一台 Loader 设备。
桌面版和 CLI 同时占用会导致读写失败。

## 4. 命令总览

| 命令 | 作用 | 是否访问设备 | 授权 |
| --- | --- | --- | --- |
| `scan` | 列出 RockUSB 设备（JSON） | 是 | 无 |
| `inspect FILE` | 解析固件/压缩包（JSON） | 否 | 无 |
| `unpack FILE OUTPUT_DIR` | 解包 RKFW/RKAF | 否 | 无 |
| `flash FILE --device ID --allow-flash` | 烧写整包或 RAW 区间 | 是 | `--allow-flash` |
| `serve --state-dir DIR` | 启动 MCP 服务 | 是（被调用时） | 只读，`--allow-flash` 放开烧写 |
| `maintenance COMMAND` | 低层 RockUSB 维护 | 是 | 写操作需 `--allow-device-write` |

扇区单位固定为 512 字节。

## 5. scan

```bash
rkdevtool-next-cli scan
```

Loader 模式下的真实输出：

```json
[
  {
    "id": "2207:350d:005:28:DeviceId(DeviceId { bus: 5, addr: 28 })",
    "name": "Rockchip USB 设备",
    "chip": "Chip ID 32 36 35 33 00 00 00 00 00 00 00 00 00 00 00 00",
    "chipModel": "RK3562",
    "mode": "loader",
    "vid": "2207",
    "pid": "350d",
    "connection": "USB · 005:[2, 3] · Some(High)",
    "capacity": 7820083200
  }
]
```

要点：

- `id` 就是 `flash --device` 要传的值；
- `capacity` 是字节数，除以 512 得到总扇区数（本例 15,273,600）；
- `bus/addr` 每次插拔会变，不要把 `id` 写死；
- `mode` 可能是 `loader` 或 `maskrom`；
- 不要用 `openrockcli scan` 的结果判断 Loader——它会把 `2207:0006` 的 ADB 口标成 loader。

## 6. inspect

解析镜像，不连设备：

```bash
rkdevtool-next-cli inspect update.img
```

支持 RKFW、RKAF、RAW、MiniLoader 和受支持的镜像压缩包；压缩格式限
ZIP / gzip / xz / bzip2（不支持 7z、zstd、tar）。真实输出（节选）：

```json
{
  "path": "/…/update/Image/update.img",
  "name": "update.img",
  "size": 6214957642,
  "kind": "rkfw",
  "hasEmbeddedLoader": true,
  "model": "RK3562",
  "manufacturer": "RK3562",
  "partitions": [
    { "name": "uboot",    "size": 4194304,    "startSector": 16384 },
    { "name": "misc",     "size": 4194304,    "startSector": 24576 },
    { "name": "boot",     "size": 67108864,   "startSector": 32768 },
    { "name": "recovery", "size": 134217728,  "startSector": 163840 },
    { "name": "backup",   "size": 33554432,   "startSector": 425984 },
    { "name": "rootfs",   "size": 5939134464, "startSector": 491520 },
    { "name": "oem",      "size": 134217728,  "startSector": 12091392 },
    { "name": "amp",      "size": 4194304,    "startSector": 12353536 },
    { "name": "userdata", "size": 153530368,  "startSector": 12361728 }
  ],
  "warnings": []
}
```

烧写前用它核对三件事：芯片型号、分区名、起始扇区是否与板子/镜像预期一致。
`warnings` 非空时不要忽略。

## 7. unpack

```bash
rkdevtool-next-cli unpack update.img /data/rk-images
```

- 在已存在的 `OUTPUT_DIR` 下新建一个子目录，打印该子目录路径；
- 只处理 RKFW/RKAF，不访问 USB；
- 实测 1.78 GB 的 RKFW 解出约 1.7 GB，耗时 48 秒（约 37 MB/s）；
- 解包体积接近镜像大小，预留磁盘空间；`rootfs` 展开后通常比压缩包更大。

## 8. flash

命令形态：

```
rkdevtool-next-cli flash FILE --device ID --allow-flash
              [--start-sector LBA | --partition NAME] [--reboot]
```

三种用法：

```bash
# 整包 RKFW/RKAF（推荐）
rkdevtool-next-cli flash update.img \
  --device '2207:350d:005:28:DeviceId(DeviceId { bus: 5, addr: 28 })' \
  --allow-flash --reboot

# RAW 镜像写到指定 LBA
rkdevtool-next-cli flash rootfs.ext4 --device ID \
  --start-sector 491520 --allow-flash

# RAW 镜像写到 GPT 分区（必须是精确分区名）
rkdevtool-next-cli flash boot.img --device ID \
  --partition boot --allow-flash
```

行为要点：

- 不给 `--start-sector` / `--partition` 时，只接受 RKFW/RKAF 整包；
- RAW 必须给明确区间，工具不会猜地址和分区表；
- 板子不会自动重启，除非加 `--reboot`；
- 写入前会做整包 RKCRC-32 校验（总进度前 25%），不通过不会开写；
- 进度行形如 `[writing 63.2%] 正在写入分区 rootfs`；成功结尾是 `Flash complete: 操作完成`；
- Ctrl+C 在安全边界停止，已写扇区不回滚，需重新整包烧写；
- RKFW 整包面向可确定 IDB/GPT 布局的 eMMC / SD；加密、NAND 或布局不明确会被拒绝。

### 8.1 只烧单个分区

CLI 没有“从整个 update.img 里挑一个分区直接烧”的参数，范围选择器只对 RAW 镜像生效：

- 整包 + `--partition` 会被拒绝：`An RKFW/RKAF package cannot use --start-sector or --partition`；
- RAW 不给区间会被拒绝：`A RAW image requires --start-sector LBA or --partition NAME`；
- 分区名必须与板子当前 GPT 完全一致，否则报 `No GPT partition named …`。

所以要单独烧一个分区，先从整包解出该分区的镜像，再按分区写：

```bash
rkdevtool-next-cli unpack update.img /data/rk-images
# 解包目录里找到对应镜像，例如 boot.img / rootfs.img

rkdevtool-next-cli flash /data/rk-images/<解包子目录>/boot.img \
  --device ID --partition boot --allow-flash
```

如果不想先解包，也可以直接给 RAW 镜像加 `--start-sector`，按镜像里记录的
起始扇区写；写之前自己核对板子当前 GPT，工具不会猜布局。

### 实测记录

RK3562 开发板 + 5.79 GiB RKFW：

| 项目 | 结果 |
| --- | --- |
| 整包 CRC 校验 | 通过（进度前 25%） |
| 写入分区 | uboot、misc、boot、recovery、backup、rootfs、oem、amp、userdata |
| 总耗时 | 6 分 39 秒，退出码 0 |
| 平均速度 | 约 15.6 MB/s（含校验与收尾） |
| 烧后状态 | 自动重启，Ubuntu 22.04.5 / 内核 5.10.198，分区布局与镜像一致 |

验证边界：工具只做写入前整包 CRC，没有写后逐字节回读。判定成功的口径是
「能正常启动 + 系统版本与分区布局吻合」。

## 9. serve（MCP）

无桌面环境下提供 MCP 服务：

```bash
rkdevtool-next-cli serve --state-dir ~/.local/state/rkdevtool-headless
```

输出示例：

```
MCP listening at http://127.0.0.1:38471/mcp
Client configuration: /…/rkdevtool-next.mcp.json
Access: read-only
```

生成的客户端配置形如（`Authorization` 是本次启动生成的令牌，不要外传）：

```json
{
  "mcpServers": {
    "rkdevtool-next": {
      "type": "http",
      "url": "http://127.0.0.1:38471/mcp",
      "headers": { "Authorization": "Bearer <本次生成的令牌>" }
    }
  }
}
```

- 只监听 `127.0.0.1`；
- 默认只读；无人值守烧写需重启并加 `--allow-flash`；
- `--allow-flash` 只放开烧写（含请求的重启），擦除等写操作不通过 CLI 的 MCP 提供；
- 使用独立的私有状态目录，不与桌面版共享；
- Ctrl+C 停止接收新请求；正在烧写时等任务结束再退出。

## 10. maintenance（实验性）

```bash
rkdevtool-next-cli maintenance --help
rkdevtool-next-cli maintenance [--allow-device-write] COMMAND
```

| 命令 | 作用 |
| --- | --- |
| `ppt` | 读取并校验 GPT / legacy parameter |
| `rl LBA SECTORS OUT` | 按扇区读一段设备数据到新文件 |
| `wl LBA IMAGE` | 按地址写入 RAW 或 Android sparse |
| `wlx PARTITION IMAGE` | 写入校验过的 GPT 分区 |
| `ul LOADER` | 持久化未签名 MiniLoader 到 eMMC/SD |
| `gpt PARAMETER_OR_GPT_IMG` | 按 parameter 或整盘镜像写 GPT |
| `prm PARAMETER` | 在非 GPT 设备写 legacy PARM |
| `pack TEMPLATE DIR OUT` | 从解包条目重打包 MiniLoader |
| `unpack LOADER NEW_DIR` | 解包并校验 MiniLoader |
| `tagspl TAG SPL OUT` | 给 SPL 加标签 |

只读探测示例：

```bash
rkdevtool-next-cli maintenance rl 0 1 mbr.bin      # 读 1 个扇区
xxd -l 16 mbr.bin                                  # 55aa + EE 表示保护性 MBR
rkdevtool-next-cli maintenance ppt
```

写设备一律加 `--allow-device-write`，并确保桌面版已退出、只连一台 Loader 设备。

### 已知问题：ppt 在 OK3562 上失败

```
… · Chip ID 32 36 35 33 … · 15273600 sectors
rkdevtool-next-cli: Invalid backup GPT signature, revision, or header size
```

同一块板子 `rl 0 1` 正常、LBA0 是有效保护性 MBR、LBA64 是 `RKNS` parameter，
整包烧写也成功。怀疑该板没有合法备份 GPT 或位置不标准，已上报
[issue #4](https://github.com/FantasyGmm/rkdevtool-next/issues/4)。不影响烧写。

## 11. 常见错误

| 现象 | 原因与处理 |
| --- | --- |
| `Invalid command or arguments` | 用的是旧构建；换带 `scan/inspect` 的 0.1.9 CLI |
| `scan` 返回 `[]` | 板子还在系统里（`2207:0006` ADB 口）或没进 Loader；`adb reboot loader` |
| `flash` 被拒绝 | 没加 `--allow-flash` |
| 打不开设备 / 读写失败 | 桌面版、MCP 或其他烧写工具仍占用 USB；关掉它们，只留一台设备 |
| `Invalid backup GPT…` | 见第 10 节，只影响 `ppt` |
| 烧到一半被中断 | 已写扇区不回滚；重新整包烧写，必要时先重新进入 Loader |

## 12. 与其他工具对照

`openixcli`（全志）的命令风格是 `scan / flash / inspect / unpack / convert / raw / tui`，
`rkdevtool-next-cli` 目前覆盖其中的设备扫描、整包/区间烧写、镜像解析与解包，
命名和参数已经比较接近，迁移脚本主要是换命令名和授权参数。差异与建议已整理在
[issue #2](https://github.com/FantasyGmm/rkdevtool-next/issues/2)（含短名建议：
`rkdevcli` / `rkcli`，GUI 二进制 `rkdevtool-app`，参照 `openixcli` 的短名风格）。

CLI 暂不提供独立的擦除子命令；擦除走桌面版或 MCP。

## 13. 参考

- Linux 打包与桌面版验证：[issue #1](https://github.com/FantasyGmm/rkdevtool-next/issues/1)
- CLI 兼容与短名建议：[issue #2](https://github.com/FantasyGmm/rkdevtool-next/issues/2)
- `ppt` GPT 校验问题：[issue #4](https://github.com/FantasyGmm/rkdevtool-next/issues/4)

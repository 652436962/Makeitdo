# Rockchip 平台 OTA 本地升级指南（Recovery 方式）

> 适用平台：Rockchip RK3562 / RK3568 / RK3588 等（以创龙 RK3562-Tronlong 评估板为例）
> 升级方式：将 `update.img` 放入 eMMC 用户数据区（userdata），进入 recovery 后执行本地 OTA
> 推荐操作：全程使用 **ADB** 远程执行（`adb push` + `adb shell`），无需串口线；串口方式作为备选
> 文档整理自《RK3562 用户手册》相关章节（图 62）

---

## 1. 原理概述

Rockchip 的 OTA（Over-The-Air）升级本质上是一个**本地差分/整包烧写流程**，由 recovery 分区中的升级程序完成：

1. 系统正常运行（Ubuntu/Debian）时，把 `update.img` 拷贝到 eMMC 的 `userdata` 分区；
2. 重新挂载 `userdata` 到固定目录 `/userdata`，让 recovery 能够按约定路径找到升级包；
3. 执行 `update ota` 命令，系统重启进入 **recovery 模式**，由 recovery 解析 `update.img` 并逐分区写入；
4. 写入完成后自动重启，进入新系统。

整个过程中评估板**会重启两次**：

| 次数 | 时机 | 目的 |
| --- | --- | --- |
| 第 1 次 | 执行 `update ota` 后 | 重启进入 recovery 模式，执行固件烧写 |
| 第 2 次 | 烧写完成后 | 系统升级完成，评估板重启进入新系统 |

```
正常运行系统 ──update ota──▶ 重启 ──▶ recovery 模式烧写 update.img ──▶ 重启 ──▶ 新系统
```

---

## 2. 升级前准备

### 2.1 准备升级包

升级包 `update.img` 由 SDK 编译打包生成（通常位于 `rockdev/` 目录下），需确认：

- 升级包与当前板卡的**芯片型号、DDR 容量、分区表**一致；
- 升级包完整（建议先校验 MD5/SHA256）。

```bash
# PC 端生成校验值
md5sum update.img
```

### 2.2 确认 userdata 分区设备节点

RK3562-Tronlong 评估板上 eMMC 的 `userdata` 分区为 `/dev/mmcblk0p9`。实际节点可通过以下命令确认：

```bash
ls -l /dev/disk/by-partlabel/ | grep -i userdata
# 或
cat /proc/partitions
```

> 若分区表做过调整，分区号可能不同，请以 `by-partlabel` 的实际指向为准。

### 2.3 准备 ADB 环境（推荐方式）

ADB 方式无需串口线和键盘显示器，通过 USB 数据线（或网络 ADB）连接 PC 与评估板即可完成全部操作：

```bash
# PC 端确认设备已连接
adb devices
# List of devices attached
# 1234567890abcdef      device
```

要求：

- 评估板系统镜像已开启 adb 服务（RK Linux/Ubuntu 默认开启，root 用户可直接操作）；
- 若未识别到设备，安装 `android-tools-adb` 或瑞芯微提供的驱动；
- 状态显示 `unauthorized` 时，需在评估板端确认授权。

> **提示**：也可以用 `adb connect <板卡IP>:5555` 走网络 ADB，适合板卡不在手边的场景。

### 2.4 用 ADB 把升级镜像传到评估板（推荐）

升级包在 PC 端，通过 `adb push` 传输到评估板的 `/userdata` 目录，**前提是已先把 userdata 分区挂载到 `/userdata`**（挂载步骤见第 3 章 3.1，若尚未挂载请先执行）：

```bash
# 1. 检查 /userdata 剩余空间是否足够（update.img 通常 1~2 GB）
adb shell "df -h /userdata"

# 2. 推送升级镜像（大文件约需几分钟，终端会显示传输速度）
adb push update.img /userdata/update.img
# update.img: 1 file pushed, 0 skipped. 25.3 MB/s (1234567890 bytes in 46.6s)

# 3. 核对字节数与校验值（PC 端与板端必须一致）
adb shell "ls -l /userdata/update.img"
adb shell "md5sum /userdata/update.img"
md5sum update.img        # PC 端
```

注意：

- 推送目标必须是 `/userdata/update.img`，不能推到 `/run/media/...`；
- 若推送中断（USB 松动、ADB 掉线），删除残留文件后重新推送：
  `adb shell "rm -f /userdata/update.img"`；
- 板端 `/userdata` 空间不足时，先清理旧固件或改用 U 盘/SD 卡拷贝。

### 2.5 其他传输方式

也可通过 U 盘 / SD 卡 / `scp` 把 `update.img` 拷贝到 userdata 分区根目录，最终路径同样必须为 `/userdata/update.img`。

---

## 3. 操作步骤

以下命令均可在**串口终端**直接执行，也可通过 **ADB** 在 PC 端远程执行（命令前加 `adb shell`）。

### 方式一：ADB 远程执行（推荐，无需串口）

#### 3.1 卸载并重新挂载 userdata

正常系统下 userdata 会被自动挂载到 `/run/media/...`，需先卸载再挂到 `/userdata`：

```bash
adb shell "umount /dev/mmcblk0p9"
adb shell "mkdir -p /userdata"
adb shell "mount /dev/mmcblk0p9 /userdata"
```

若提示 `umount: target is busy`，关闭占用进程后重试：

```bash
adb shell "fuser -km /dev/mmcblk0p9"
```

> **备注**：目前文件系统中用户数据区的自动挂载点为 `/run/media/mmcblk0p9`。使用 eMMC 本地保存固件进行升级时，挂载点**仅支持** `/userdata/` 目录，**不支持**使用 `/run/media/mmcblk0p9` 的挂载点。

#### 3.2 推送升级包到 /userdata

先确认剩余空间足够，再推送镜像：

```bash
adb shell "df -h /userdata"
adb push update.img /userdata/update.img
```

推送大文件（通常 1~2 GB）需要几分钟，等待 `pushed` 输出完成后继续。推送完成后核对文件大小：

```bash
adb shell "ls -l /userdata/update.img"
```

> 推送中断时，执行 `adb shell "rm -f /userdata/update.img"` 删除残留文件后重新推送。

#### 3.3 校验升级包

```bash
# PC 端校验
md5sum update.img

# 板端校验（两者值必须一致）
adb shell "md5sum /userdata/update.img"
```

#### 3.4 确认升级包并触发 OTA

```bash
adb shell "ls -l /userdata/update.img"
adb shell "update ota /userdata/update.img"
```

执行 `update ota` 后评估板立即重启进入 recovery 开始升级，期间 ADB 会短暂掉线，属正常现象。

### 方式二：串口本地执行

在串口终端中依次执行（与 ADB 方式命令一致，去掉 `adb shell` 前缀）：

#### 3.5 卸载 userdata 分区

```bash
umount /dev/mmcblk0p9
```

`/dev/mmcblk0p9` 是 eMMC 的 userdata 分区，正常系统下会被自动挂载（Ubuntu 桌面环境常见挂载点是 `/run/media/<user>/...`），必须先卸载才能改挂到 `/userdata`。

#### 3.6 创建挂载点并挂载

```bash
mkdir -p /userdata
mount /dev/mmcblk0p9 /userdata
```

挂载成功后内核会打印类似信息：

```
[  110.286165] EXT4-fs (mmcblk0p9): mounted filesystem without journal. Opts: (null)
[  110.286192] ext4 filesystem being mounted at /userdata supports timestamps until 2038 (0x7fffffff)
```

#### 3.7 确认升级包存在并执行升级

```bash
ls -l /userdata/update.img
update ota /userdata/update.img
```

执行后提示符会从 `root@RK3562-Tronlong:~#` 变为 `Target#`，表示已进入 recovery。

> **补充**：若只需重启进入 recovery（例如 recovery 里已配置好自动升级脚本），也可以直接执行：
>
> ```bash
> adb reboot recovery
> # 或串口端
> reboot recovery
> ```

升级过程中请**不要断电、不要复位、不要拔插存储卡**。

---

## 4. 完整操作示例（ADB 终端实录）

```console
$ adb devices
List of devices attached
1234567890abcdef        device

$ adb shell "umount /dev/mmcblk0p9"
$ adb shell "mkdir -p /userdata"
$ adb shell "mount /dev/mmcblk0p9 /userdata"
$ adb push update.img /userdata/update.img
update.img: 1 file pushed, 0 skipped. 25.3 MB/s (1234567890 bytes in 46.6s)
$ adb shell "md5sum /userdata/update.img"
d41d8cd98f00b204e9800998ecf8427e  /userdata/update.img
$ adb shell "update ota /userdata/update.img"
```

执行最后一条命令后，评估板重启进入 recovery（ADB 掉线）。升级期间串口会持续输出各分区烧写进度，全部完成后评估板自动重启进入新系统。

串口端对应输出（图 62）：

```console
root@RK3562-Tronlong:~# umount /dev/mmcblk0p9
root@RK3562-Tronlong:~# mkdir -p /userdata
root@RK3562-Tronlong:~# mount /dev/mmcblk0p9 /userdata
[  110.286165] EXT4-fs (mmcblk0p9): mounted filesystem without journal. Opts: (null)
[  110.286192] ext4 filesystem being mounted at /userdata supports timestamps until 2038 (0x7fffffff)
root@RK3562-Tronlong:~# ls -l /userdata/update.img
-rw-r--r-- 1 root root 1234567890 Jan  1 00:00 /userdata/update.img
root@RK3562-Tronlong:~# update ota /userdata/update.img

Target# update ota /userdata/update.img
```

> 说明：`Target#` 是 recovery 环境下的命令行提示符，出现该提示符即表示已进入恢复模式。

---

## 5. 注意事项

1. **挂载点必须为 `/userdata`**：recovery 只在该路径下查找 `update.img`，使用 `/run/media/...` 会提示找不到升级包。
2. **升级包路径必须完整**：`update ota` 后需给出绝对路径，建议直接用 `/userdata/update.img`。
3. **升级过程会重启两次**，属正常现象，不要中途干预。
4. **升级期间严禁断电**，否则可能导致分区损坏、无法启动，需用瑞芯微工具（RKDevTool / upgrade_tool）重新烧写。
5. **同名分区表**：跨版本升级时如分区表发生变化，OTA 可能失败，需改用整包烧写（Loader + 分区表 + 镜像）。
6. **保留 userdata 数据**：OTA 一般只覆写 boot/rootfs/oem 等分区，userdata 内的用户数据通常保留；重要数据仍建议先备份。

---

## 6. 常见问题排查

| 现象 | 可能原因 | 处理方法 |
| --- | --- | --- |
| `adb devices` 列表为空 | USB 线未插好 / adb 服务未启动 / 驱动缺失 | 换 USB 口和线，板端执行 `adb start-server`，安装瑞芯微驱动 |
| 设备显示 `unauthorized` | 板端未确认 PC 授权 | 在评估板弹窗上勾选"始终允许"并确认 |
| 设备显示 `offline` | ADB 版本过旧或连接不稳 | 升级 PC 端 `adb` 至较新版本后 `adb kill-server && adb devices` |
| `adb: no devices/emulators found`（执行中掉线） | `update ota` 触发重启进入 recovery，属正常现象 | 等待升级完成自动重启后重新连接 |
| `adb push` 失败 / 权限拒绝 | `/userdata` 未挂载，或非 root 用户推送 | 先按 3.1 挂载到 `/userdata`，再执行 `adb root` 后重推 |
| `update: command not found` | 未进入 recovery，或系统镜像未包含该命令 | 确认已通过 recovery 启动（提示符为 `Target#`） |
| 提示找不到 `update.img` | 挂载点不是 `/userdata`，或文件名拼写错误 | 按第 3 章重新挂载，确认路径为 `/userdata/update.img` |
| `umount: target is busy` | userdata 被进程占用（文件管理器、当前工作目录） | 退出该目录、关闭文件管理器后重试，或 `fuser -km /dev/mmcblk0p9` |
| 挂载后目录为空 | 分区号写错（不是 userdata 分区） | 用 `ls -l /dev/disk/by-partlabel/` 核对节点 |
| 升级卡住 / 反复重启 | 升级包损坏或与板卡不匹配 | 校验 MD5，重新获取匹配型号的 `update.img` |
| 升级后仍是旧版本 | 升级包版本错误，或启动分区未更新 | 核对 `/etc/version`、`uname -a`，必要时整包烧写 |

---

## 7. 命令速查

### ADB 方式（PC 端，推荐）

```bash
# 1. 确认设备连接
adb devices

# 2. 卸载并挂载 userdata
adb shell "umount /dev/mmcblk0p9"
adb shell "mkdir -p /userdata"
adb shell "mount /dev/mmcblk0p9 /userdata"

# 3. 推送升级包并校验
adb push update.img /userdata/update.img
adb shell "md5sum /userdata/update.img"

# 4. 执行本地 OTA（触发重启进入 recovery）
adb shell "update ota /userdata/update.img"

# 5. 升级完成后查看版本
adb shell "uname -a; cat /etc/version"
```

### 串口方式（板端）

```bash
# 1. 查看分区标签与设备节点
ls -l /dev/disk/by-partlabel/

# 2. 卸载 userdata
umount /dev/mmcblk0p9

# 3. 建立固定挂载点并挂载
mkdir -p /userdata
mount /dev/mmcblk0p9 /userdata

# 4. 校验升级包
md5sum /userdata/update.img

# 5. 执行本地 OTA（进入 recovery）
update ota /userdata/update.img

# 6. 升级完成后查看版本
uname -a
cat /etc/version
```

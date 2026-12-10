# adb 使用说明（Linux / 嵌入式调试向）

> 官方文档：<https://android.googlesource.com/platform/packages/modules/adb/+/refs/heads/master/docs/user/adb.1.md>
> 本文按本机 **adb 1.0.41（platform-tools 34.0.5）** 的 `adb --help` 实测核对
> 定位：既覆盖 Android 手机调试，也覆盖 **Rockchip / 全志 / 瑞芯微开发板等 Linux 设备的 adb 调试与 OTA**
> 整理日期：2026-11-13

---

## 1. adb 是什么

`adb`（Android Debug Bridge）是主机与设备之间的调试桥梁，由三部分组成：

```
你的终端  ──▶  adb client  ──(TCP 5037)──▶  adb server  ──(USB/TCP)──▶  adbd（设备端守护进程）
```

- **client**：你敲的每条 `adb xxx` 命令
- **server**：后台常驻进程，管理所有设备连接（默认监听 `localhost:5037`）
- **adbd**：跑在设备上的守护进程，接收命令并执行

这意味着：**所有设备共用同一个 server**，端口 5037 被占用或 server 版本与 client 不一致时，会出现各种"设备连不上"。

对嵌入式开发的价值：

- `adb shell` —— 不开串口线就能进板子命令行
- `adb push/pull` —— 传固件、拉日志
- `adb logcat` —— 看内核/应用日志（Android 与部分 Linux 设备）
- `adb reboot recovery` + `adb sideload` —— OTA 升级
- `adb forward` —— 把板子上的端口映射到本机（调试 Web、gdb）

---

## 2. 安装

| 系统 | 命令 |
| --- | --- |
| Debian / Ubuntu / deepin / UOS | `sudo apt install android-tools-adb android-tools-fastboot` |
| Arch / Manjaro | `sudo pacman -S android-tools` |
| Fedora | `sudo dnf install android-tools` |
| macOS | `brew install android-platform-tools` |
| Windows | 下载 [platform-tools](https://developer.android.com/studio/releases/platform-tools) 解压，把目录加入 PATH |

验证：

```bash
adb version
# Android Debug Bridge version 1.0.41
# Version 34.0.5-debian
```

> 建议始终用**官方 platform-tools 的最新版**：`apt` 里的版本可能偏旧，新设备（Android 12+ / 无线调试）会连不上。

---

## 3. 设备连接（三种方式）

### 3.1 USB 连接（最常用）

```bash
# 1. 插上 USB 线
lsusb | grep -i -E "google|rockchip|allwinner|amlogic"
# 2. 看设备是否被识别
adb devices
```

### 3.2 udev 规则（Linux 免 sudo，必做）

默认普通用户没权限访问 USB 设备，`adb devices` 会显示 `no permissions` 或列表为空：

```bash
# 已有规则时直接生效；没有就新建
sudo tee /etc/udev/rules.d/51-android.rules >/dev/null <<'EOF'
# Google / 通用 Android
SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", MODE="0666", GROUP="plugdev"
# Rockchip
SUBSYSTEM=="usb", ATTR{idVendor}=="2207", MODE="0666", GROUP="plugdev"
# Allwinner
SUBSYSTEM=="usb", ATTR{idVendor}=="1f3a", MODE="0666", GROUP="plugdev"
# Amlogic
SUBSYSTEM=="usb", ATTR{idVendor}=="1b8e", MODE="0666", GROUP="plugdev"
# Qualcomm（高通，部分板卡 adb 走此 VID）
SUBSYSTEM=="usb", ATTR{idVendor}=="05c6", MODE="0666", GROUP="plugdev"
EOF

sudo udevadm control --reload-rules
sudo udevadm trigger

# 确认自己在 plugdev 组
sudo usermod -aG plugdev $USER     # 之后需注销重新登录
```

> 找不到 VID？`lsusb` 输出的 `ID xxxx:yyyy` 中 `xxxx` 就是 VID，照抄进去即可。

### 3.3 网络 / 无线调试（TCP）

**传统方式**（设备已通过 USB 连过一次或已 root）：

```bash
adb tcpip 5555                  # 让设备 adbd 监听 5555 端口
adb connect 192.168.1.100:5555  # 之后可拔掉 USB
adb devices                     # 应看到 192.168.1.100:5555  device
adb disconnect 192.168.1.100:5555
```

**无线调试配对**（Android 11+，需设备端开启"无线调试"）：

```bash
# 设备上：无线调试 → 使用配对码配对 → 显示 IP:端口 + 6 位码
adb pair 192.168.1.100:37000 123456
adb connect 192.168.1.100:5555
```

**嵌入式板卡的最简做法**（Linux 系统，一般已内置 adbd）：

```bash
# 板子上直接执行（串口或本地终端）
adbd &
# 或
setprop service.adb.tcp.port 5555 && stop adbd && start adbd
```

然后 PC 端 `adb connect <板卡IP>:5555`。

---

## 4. 设备状态判定

`adb devices -l` 的输出状态决定你下一步该干什么：

| 状态 | 含义 | 处理 |
| --- | --- | --- |
| `device` | 正常，可操作 | 直接用 |
| `offline` | 连接建立但 adbd 无响应 | `adb reconnect` 或重插；检查 adbd 是否在跑 |
| `unauthorized` | 设备未授权本机 | 在设备屏幕上点"允许 USB 调试"，勾选"始终允许" |
| `no permissions` | Linux USB 权限不足 | 配 udev 规则（见 3.2） |
| `recovery` | 处于 recovery 模式 | `adb sideload` / `adb shell`（功能受限） |
| `sideload` | 处于 sideload 模式 | `adb sideload update.zip` |
| `bootloader` | 处于 fastboot 模式 | 改用 `fastboot` 命令，adb 管不了 |
| `rescue` | 救援模式 | 视设备而定 |

```bash
adb devices -l
# List of devices attached
# 1234567890abcdef       device usb:1-1 product:rk3568 model:RK3568 device:rk3568 transport_id:1
```

多设备时用 `-s` 指定，或用环境变量：

```bash
adb -s 1234567890abcdef shell
export ANDROID_SERIAL=1234567890abcdef   # 之后所有命令默认对该设备
```

---

## 5. 常用命令

### 5.1 文件传输

```bash
adb push update.img /userdata/            # 本机 → 设备
adb push ./bin/ /usr/local/bin/           # 目录也支持（递归）
adb pull /userdata/log.txt ./             # 设备 → 本机
adb pull -a /data/logs/ ./logs/           # -a 保留时间戳与权限

# 只推更新的文件（增量）
adb push --sync ./firmware/ /opt/firmware/

# 传输压缩（大文件提速，设备端支持时）
adb push -z zstd update.img /userdata/
```

> 大文件（1 GB+）传输会长时间阻塞。**adb 没有 `-p` 进度条参数**（那是 `fastboot` 的），想看进度可放后台或用 `pv` 监控，或直接看 `adb push` 自带的速度输出：
> `adb push update.img /userdata/ &`

### 5.2 shell 与命令执行

```bash
adb shell                          # 进入交互 shell
adb shell ls -l /userdata          # 执行单条命令
adb shell "cat /proc/partitions"   # 带管道/重定向时整体加引号
adb shell -t top                   # -t 强制分配 pty（top、vi 等交互程序必需）
```

`adb shell` 的退出码默认会被丢掉，脚本里要判断成功与否：

```bash
adb shell -x "test -f /userdata/update.img"   # -x 保留远程退出码
echo $?                                       # 0 存在，非 0 不存在
```

> 常见坑：`adb shell "a | b"` 里的管道由 **设备的 shell** 执行，不是本机。想在本机处理，用 `adb shell a | b`（管道在本机）。

### 5.3 日志

```bash
adb logcat                          # 实时全量日志
adb logcat -c                       # 清空缓冲
adb logcat -d > log.txt             # 导出当前缓冲到文件后退出
adb logcat -s TAG1 TAG2             # 只看指定标签
adb logcat -v time                  # 带时间戳格式
adb logcat > log.txt &              # 后台持续抓

# 内核日志（Linux 板卡更常用）
adb shell dmesg
adb shell dmesg -w                  # 实时跟随

# 完整 bugreport（含系统状态、日志、dumpstate）
adb bugreport ./bugreport.zip
```

### 5.4 重启与模式切换

```bash
adb reboot                  # 重启到系统
adb reboot bootloader       # 重启到 fastboot
adb reboot recovery         # 重启到 recovery
adb reboot sideload         # 重启到 recovery 并进入 sideload 模式
adb root                    # 以 root 重启 adbd（userdebug/eng 版本可用）
adb unroot
adb remount                 # 重挂载分区为可写（adb root 之后）
adb remount -R              # 需要重启才能生效时自动重启
```

### 5.5 端口转发

```bash
# 本机 8080 → 设备 80（调试板子上的 Web 服务）
adb forward tcp:8080 tcp:80
adb forward --list
adb forward --remove tcp:8080
adb forward --remove-all

# 反向：设备访问本机
adb reverse tcp:8080 tcp:8080

# 转发 Unix socket（adb 自身调试常用）
adb forward tcp:9999 localabstract:scrcpy
```

使用场景：板子上的服务只监听 127.0.0.1，用 `adb forward` 就能在本机浏览器直接访问。

### 5.6 应用安装（Android 设备）

```bash
adb install app.apk              # 安装
adb install -r app.apk           # 覆盖安装，保留数据
adb install -d app.apk           # 允许降版本（仅 debug 包）
adb install -g app.apk           # 安装时授予全部运行时权限
adb install-multiple a.apk b.apk # 拆分 APK（App Bundle 拆出来的多包）一起装
adb uninstall com.example.app    # 卸载
adb uninstall -k com.example.app # 卸载但保留数据
adb shell pm list packages -3    # 列出第三方应用
```

### 5.7 OTA / recovery 相关（Rockchip 等嵌入式板卡常用）

```bash
adb reboot recovery                    # 进 recovery
adb wait-for-device                    # 等设备就绪
adb sideload update.zip                # 整包 OTA（Android）
adb push update.img /userdata/         # Rockchip 本地 OTA：先传包
adb shell "update ota /userdata/update.img"
```

> Rockchip 的 `update.img` 是瑞芯微私有格式，通常**不能** `adb sideload`，要用 `update ota` 或 RKDevTool。详见本机《Rockchip OTA 升级指南》。

### 5.8 其他实用命令

```bash
adb get-state          # 打印当前状态
adb get-serialno       # 打印序列号
adb wait-for-device    # 阻塞直到设备就绪（脚本开头常加）
adb wait-for-device shell 'while [ "$(getprop sys.boot_completed)" != "1" ]; do sleep 1; done'  # 等开机完成
adb bugreport          # 完整诊断包
adb jdwp               # 列出支持调试的进程 PID
adb keygen ~/.android/adbkey   # 生成 adb 公私钥
adb attach / adb detach        # 挂接/断开 USB 设备（不拔线切换给别的程序）
```

---

## 6. server 管理（90% 的"连不上"都能靠这一段解决）

```bash
adb start-server       # 启动 server（一般自动启动）
adb kill-server        # 杀掉
adb devices            # 会顺带重启 server
adb reconnect          # 从主机侧重连
adb reconnect device   # 从设备侧踢一下重连
adb reconnect offline  # 专门重置 offline / unauthorized 设备
```

排查套路（按顺序执行）：

```bash
adb kill-server
adb start-server
adb devices          # 空？→ 查 USB（lsusb / dmesg）与 udev
adb devices          # unauthorized？→ 设备端点允许
adb reconnect offline
```

---

## 7. 故障排查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `adb devices` 空，`lsusb` 也没有设备 | 线是充电线 / USB 口坏 / 设备没进 adb 模式 | 换数据线、换口；`dmesg \| tail` 看是否枚举到 |
| `no permissions (user in plugdev group?)` | udev 规则缺失 | 按 3.2 配规则并重新登录 |
| `unauthorized` | 未授权本机 | 设备亮屏点"允许 USB 调试"；无屏幕的板子删掉 `/data/misc/adb/adb_keys` 重连 |
| `error: device offline` | adbd 无响应 / server 版本不匹配 | `adb reconnect`；`kill-server` 后重来；更新 client 到与设备同版本 |
| `error: more than one device/emulator` | 多设备 | 加 `-s <序列号>` 或 `ANDROID_SERIAL` |
| `error: no devices/emulators found` | 设备掉线（重启中） | 加 `adb wait-for-device`，耐心等 |
| `cannot bind 'tcp:5037': Address already in use` | 5037 被别的进程占（另一个版本的 adb） | `ss -ltnp \| grep 5037` 找进程并杀掉，或 `adb -P 5038 devices` 换端口 |
| server/client 版本不一致警告 | 系统装了两个 adb（apt 的 + SDK 的） | `which -a adb` 统一到一个；删掉旧版或调整 PATH |
| `adb shell` 里 `top`/`vi` 报 `not a tty` | 没有分配伪终端 | 加 `-t`：`adb shell -t top` |
| 脚本里判断命令成败失效 | 没保留退出码 | 用 `adb shell -x` 或 `adb exec-out` |
| push 大文件特别慢 | USB 2.0 / 压缩未开 | 换 USB 3 口；`adb push -z zstd` |
| 网络 adb 连不上 | 板卡防火墙 / 不同网段 / adbd 未监听 | `adb connect <IP>:5555` 前先在板子 `netstat -tln \| grep 5555` 确认 |
| `adb root` 报 `adbd cannot run as root in production builds` | 正式版固件禁止 | 只能换成 userdebug 版，或用串口直接用 root shell |

---

## 8. 命令速查

```bash
# —— 连接与状态
adb devices -l
adb -s <序列号> shell
adb connect 192.168.1.100:5555
adb disconnect
adb kill-server && adb devices        # 万能重启
adb reconnect offline

# —— 文件
adb push file /path/
adb pull /path/file ./
adb push --sync ./dir/ /path/

# —— shell
adb shell
adb shell -t top
adb shell -x "test -f /x"             # 保留退出码

# —— 日志
adb logcat -c
adb logcat -d > log.txt
adb logcat -s TAG
adb shell dmesg -w
adb bugreport ./br.zip

# —— 重启 / 权限
adb reboot
adb reboot recovery
adb reboot bootloader
adb root && adb remount
adb shell "update ota /userdata/update.img"    # Rockchip 本地 OTA

# —— 端口转发
adb forward tcp:8080 tcp:80
adb forward --list
adb reverse tcp:8080 tcp:8080

# —— 应用
adb install -r app.apk
adb uninstall com.example.app
```

---

## 9. 与串口 / fastboot 的分工

| 场景 | 用什么 |
| --- | --- |
| 已开机系统，想执行命令、传文件 | **adb** |
| 系统根本没起来 / 内核崩了 | 串口（picocom）+ 串口打印的 U-Boot/Kernel log |
| 刷 BootLoader、分区表、整包烧写 | **fastboot**（Android）或 **RKDevTool / upgrade_tool**（Rockchip） |
| recovery 里整包 OTA | `adb sideload`（Android） |
| recovery 里本地 OTA | `update ota`（Rockchip，先 `adb push` 或用串口操作） |
| 无线调试 | `adb tcpip` / `adb pair` |

> adb 依赖 adbd 在跑，**adbd 挂了 adb 就彻底失效**，此时只能靠串口。所以开发板调试两手准备：adb + 串口。

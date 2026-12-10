# Zephyr RTOS 介绍与使用说明

> 项目地址：<https://github.com/zephyrproject-rtos/zephyr>  
> 官网：<https://www.zephyrproject.org/>  
> 官方文档：<https://docs.zephyrproject.org/latest/>  
> 许可：Apache-2.0  
> 文档基准：2026-11，Zephyr 4.5.0 / Zephyr SDK 1.0.1

---

## 1. Zephyr 是什么

Zephyr 是一个由 **Linux 基金会**托管的开源实时操作系统（RTOS），采用 **Apache-2.0** 许可。它最早是 Wind River 的 Rocket 内核，2016 年开源，2026 年正好十周年。

它的官方定位是：

> A scalable real-time operating system (RTOS) supporting multiple hardware architectures, optimized for resource constrained devices, and built with security in mind.

翻成大白话：**从资源很小的传感器节点，到带多核、网络、显示和音频的复杂嵌入式设备，都想用同一套 RTOS 和同一套开发方式覆盖。**

### 1.1 关键事实

| 项目 | 内容 |
|---|---|
| 维护方 | Linux Foundation 下的 Zephyr Project |
| 许可 | Apache-2.0 |
| 首次开源 | 2016 年（前身是 Wind River Rocket 内核） |
| 发布节奏 | 每年两个大版本，通常在 4 月和 10 月 |
| 当前版本 | 4.5.0（2026-10-28） |
| LTS 系列 | 3.7 |
| 支持板卡 | 1000+，4.5 单版新增 178 块板、29 个 shield |
| 官方部署规模 | 称已有 10 million+ 设备使用 Zephyr |
| 社区规模 | 官网首页统计：2601 contributors、159 repositories、105063 commits（2026-11） |

### 1.2 它不是什么

- **不是 Linux 发行版。** Zephyr 不依赖 MMU，不需要设备树之外的 Linux 用户空间，也不是用 BusyBox、systemd 那一套。它跑在 MCU 和实时核上，不是替代应用处理器上的 Linux。
- **不是“只能跑某一家芯片”的厂商 SDK。** 它有自己的统一驱动模型，同一份应用可以跨 STM32、nRF、ESP32、RISC-V 等平台迁移。
- **不是硬实时认证产品。** 它是实时内核，但本身没有拿到 IEC 61508、ISO 26262 这类功能安全认证；安全关键产品仍需自己做认证和证据链。
- **不是“比 FreeRTOS 更简单”的替代品。** 它的能力更全，代价是构建系统、配置系统和驱动模型都更复杂。

### 1.3 和常见 RTOS 的定位差异

| | Zephyr | FreeRTOS | RT-Thread | NuttX |
|---|---|---|---|---|
| 定位 | RTOS + 完整中间件平台 | 极简调度内核 | 国产 RTOS + 丰富组件 | 偏 POSIX 的嵌入式 OS |
| 构建 | west + CMake + Kconfig + devicetree | 厂商工程或自建 Make/CMake | SCons/Env + menuconfig | Make/CMake + Kconfig |
| 驱动模型 | 统一设备模型，跨厂商 | 厂商 SDK 各自提供 | 统一设备框架 | 类 Linux 驱动模型 |
| 网络/BLE/USB | 内置且完整 | 需外挂组件 | 组件丰富 | 内置，偏 POSIX |
| 资源占用 | 较大 | 很小 | 中等 | 中等偏大 |
| 学习曲线 | 陡 | 平缓 | 中等 | 中等偏陡 |
| 典型场景 | 互联产品、多芯片复用、长期维护 | 简单控制、快速出货 | 国内物联网产品 | POSIX 应用、无人机等 |

---

## 2. 核心组成

Zephyr 不是“一个内核 + 几个示例”，而是一个分层平台：

| 层 | 内容 |
|---|---|
| 内核 | 线程、调度、同步、内存管理、中断、时钟、电源管理 |
| 驱动 | GPIO、UART、I2C、SPI、ADC、PWM、CAN、USB、以太网、Wi-Fi、传感器等 |
| 服务 | 网络协议栈、蓝牙、Thread、Zigbee、文件系统、Shell、日志、DFU、加密 |
| 构建 | west、CMake、Kconfig、devicetree |
| 测试 | Twister、Ztest、native_sim、QEMU |
| 工具 | Zephyr SDK、OpenOCD、QEMU、调试与追踪工具 |

### 2.1 内核

Zephyr 内核的主要能力：

- **抢占式、优先级调度**：支持协作式与抢占式线程，优先级数量可配置。
- **SMP**：在支持的平台上支持多核调度。
- **tickless**：空闲时可关闭周期 tick，降低功耗。
- **内存保护**：基于 MPU 的用户态/内核态隔离；部分架构支持 MMU。
- **设备模型**：所有外设通过 devicetree 描述，驱动用统一的 device API 注册。
- **电源管理**：系统级和器件级低功耗状态、唤醒源管理。
- **对象追踪与调试**：线程分析、CPU load、tracing、coredump 等。

一个最小线程示例：

```c
#include <zephyr/kernel.h>

void my_thread(void *p1, void *p2, void *p3)
{
    while (1) {
        printk("hello from thread\n");
        k_msleep(1000);
    }
}

K_THREAD_DEFINE(my_tid, 1024, my_thread, NULL, NULL, NULL, 5, 0, 0);
```

### 2.2 中间件与服务

Zephyr 的“卖点”很大一部分在中间件：

- **网络**：IPv4/IPv6、TCP/UDP、DHCP、DNS、MQTT、CoAP、LwM2M、HTTP、TLS、QUIC/HTTP3、WireGuard、Wi-Fi、以太网、OpenThread。
- **蓝牙**：BLE Host/Controller、GATT、Mesh、Classic、LE Audio、FIDO2。
- **USB**：Device、Host、CDC ACM、HID、MSC、UVC、DFU。
- **工业**：CAN、Modbus、LIN、DALI、PWM、ADC、DAC、比较器。
- **存储**：LittleFS、FATFS、NVS、Flash、eMMC/SD、NVMe（视平台）。
- **系统服务**：Shell、日志、设置、MCUboot、MCUmgr、hawkBit、电源管理。
- **多媒体**：I2S、音频编解码、视频、4.5 新增的实验性 mpipe 管线。

### 2.3 构建系统：west + CMake + Kconfig + devicetree

这是 Zephyr 和 FreeRTOS 体感差异最大的地方，四件套各管一件事：

| 工具 | 作用 | 类比 |
|---|---|---|
| `west` | 工作区管理、构建/烧录/调试入口 | 类似 repo + 构建前端 |
| CMake | 真正生成构建文件 | 和普通 CMake 工程一样 |
| Kconfig | 裁剪功能、配置参数 | 类似 Linux `menuconfig` |
| devicetree | 描述板级硬件连接 | 类似 Linux DTS |

一个应用通常只需要：

```text
my_app/
├── CMakeLists.txt
├── prj.conf
├── src/
│   └── main.c
├── boards/
│   └── nrf52840dk_nrf52840.overlay
└── app.overlay
```

- `prj.conf`：Kconfig 配置片段，例如 `CONFIG_GPIO=y`。
- `boards/<board>.overlay`：针对某块板的 devicetree 覆盖。
- `app.overlay`：所有板通用的 devicetree 覆盖。
- `CMakeLists.txt`：告诉 CMake 这是一个 Zephyr 应用。

### 2.4 测试与模拟

- **Twister**：Zephyr 的测试调度器，可以在 QEMU、native_sim 和真实板卡上批量跑测试。
- **Ztest**：单元测试框架，`zassert_*()` 系列宏。
- **native_sim**：把 Zephyr 编译成 Linux 上的普通进程，没有板子也能跑应用逻辑。
- **QEMU**：支持 Cortex-M、x86、RISC-V、TriCore、Hexagon 等目标。

---

## 3. 支持的架构与硬件

### 3.1 架构覆盖

| 架构 | 典型芯片/场景 | 说明 |
|---|---|---|
| Arm Cortex-M | STM32、nRF51/52/53/54、NXP LPC/MCX、SAM D/E、GD32、RP2040 | 最主力的 MCU 平台 |
| Arm Cortex-R | TI TMS570、部分汽车/工业芯片 | 实时控制、锁步核 |
| Arm Cortex-A | i.MX、Zynq、FVP 仿真平台 | 主要用于特定板卡，不是通用 Linux 替代 |
| RISC-V | CH32V、GD32VF103、SiFive、ESP32-C3/C6/H2、Nuclei | 32/64 位，覆盖较广 |
| Xtensa | ESP32、ESP32-S2、ESP32-S3 | 主要走 Espressif HAL |
| x86 | QEMU、部分工控板 | 适合仿真和 CI |
| ARC | Synopsys ARC | 部分音频/嵌入式场景 |
| OpenRISC | FPGA、学术与自研硅 | 4.4 新增，目前 32 位 |
| MIPS / SPARC | 特定板卡 | 维护规模较小 |
| TriCore | Infineon AURIX 汽车 MCU | 4.5 新增 |
| Hexagon | Qualcomm DSP | 4.5 新增，偏音频/信号处理 |

注意：**“架构支持”不等于“某颗芯片的所有外设都能用”**。具体要看板卡列表和 SoC 驱动，冷门外设可能需要自己写驱动。

### 3.2 板卡规模

- 官方称支持 **1000+ 块板卡**。
- Zephyr 4.5 单版新增 **178 块板、29 个 shield**。
- 新增板卡很大一部分来自 Silicon Labs、NXP、Infineon、Microchip、ST、Renesas、TI、Espressif、AMD、Alif 等厂商的开发板。
- 也有不少“有趣”的板卡，例如 Pebble Round 2 手表、M5Stack StackChan 桌面机器人、LilyGO T-Deck、Tomu USB 小板。

### 3.3 常见板卡的 target 名称

Zephyr 的板卡名不是随便写的，`west build -b` 必须使用精确 target。常见例子：

| 板卡 | target |
|---|---|
| Nordic nRF52840 DK | `nrf52840dk/nrf52840` |
| STM32F4 Discovery | `stm32f4_disco/stm32f407xx` |
| ESP32 DevKitC | `esp32_devkitc/esp32/procpu` |
| ESP32-S3 DevKitC | `esp32s3_devkitc/esp32s3/procpu` |
| ESP32-C3 DevKitC | `esp32c3_devkitc/esp32c3` |
| Raspberry Pi Pico | `rpi_pico` |
| Raspberry Pi Pico 2 | `rpi_pico2/rp2350a/m33_0` |
| WCH CH32V003 EVT | `ch32v003evt/ch32v003` |
| WCH CH32V003F4P6 开发板 | `ch32v003f4p6_dev_board/ch32v003` |
| WeAct BluePill Plus CH32V203 | `bluepillplus_ch32v203/ch32v203` |
| MuseLab nanoCH32V317 | `nano_ch32v317/ch32v317` |
| WCH CH32V307 EVT | `ch32v307v_evt_r1/ch32v307` |
| GD32F407V-START | `gd32f407v_start/gd32f407` |
| GD32VF103C-START | `gd32vf103c_starter/gd32vf103` |
| Longan Nano | `longan_nano/gd32vf103` |
| QEMU Cortex-M3 | `qemu_cortex_m3` |
| QEMU x86 | `qemu_x86` |
| QEMU RISC-V 32 | `qemu_riscv32` |
| native_sim | `native_sim` |

查板卡的正确方式：

```bash
west boards
west boards | grep -i stm32
west boards | grep -i ch32
```

### 3.4 国产芯片支持情况

截至 Zephyr 4.5 的板卡列表：

- **WCH CH32V 系列**：CH32V003、CH32V006、CH32V103、CH32V203、CH32V208、CH32V303、CH32V305、CH32V307、CH32V317 都有板级支持。
- **GD32 系列**：GD32F407、GD32F450、GD32F470、GD32E103、GD32E507、GD32L233、GD32A503、GD32C231，以及 RISC-V 的 GD32VF103 等都有板卡。
- **AT32、HC32**：截至 4.5 的上游板卡列表里没有看到；如果要用，通常需要自己做 SoC/板级移植。
- **CH32V003**：虽然只有 16 KB Flash / 2 KB SRAM，但 Zephyr 确实有板级支持。它适合最小配置、裸机级验证；开日志、Shell、网络就不现实。

国产芯片的实际体验要区分“能跑”和“好用”：Zephyr 上游有板级支持，不代表厂商的 SDK、示例、量产工具链都已经围绕 Zephyr 转。选型前先确认外设驱动、烧录方式、量产烧录工具和 FAE 支持。

---

## 4. 版本与 4.5 新特性

### 4.1 发布节奏

Zephyr 从 4.4 开始改为**每年两个大版本**，节奏类似 Ubuntu：4 月一个、10 月一个。

| 版本 | 时间 | 说明 |
|---|---|---|
| 3.7 | — | 当前 LTS 系列 |
| 4.4 | 2026-04 | 新节奏下的第一个版本 |
| 4.5 | 2026-10-28 | 当前最新稳定版 |
| 4.6 | 2027 年上半年（开发中） | 文档中已有 working draft |

### 4.2 Zephyr 4.4 的主要变化

- **Zephyr SDK 1.0**：统一工具链包，内含各架构编译器、OpenOCD、QEMU；实验性 Clang/LLVM 支持。
- **C17**：最低 C 标准从 C99 提升到 C17。
- **OpenRISC**：新增 32 位 OpenRISC 架构。
- **Wi-Fi Direct（P2P）**：设备之间不经过 AP 直接互联。
- **WireGuard VPN**：在 MCU 上直接跑轻量 VPN。
- **USB Host 扩展**：新的 host class 驱动框架，支持 UVC 摄像头。
- **压力感知的 CPU 调频**：根据就绪队列长度和优先级自动升降频。
- **Cortex-M 上下文切换优化**：`CONFIG_USE_SWITCH` 下 Thread-Metric 平均提升约 8%。
- **新驱动类**：OTP、生物识别、唤醒控制器（WUC）。
- **开发体验**：`dashboard` 构建报告、堆加固、C 语言作用域清理（RAII 风格）、Ztest 基准测试框架。

### 4.3 Zephyr 4.5 的主要变化

4.5 有 1200+ 位贡献者，是迄今贡献者最多的版本。

**架构**

- 新增 **Infineon TriCore**（AURIX 汽车 MCU）和 **Qualcomm Hexagon**（DSP）。
- 两者都有 QEMU 目标：`qemu_tc3x`、`qemu_tc4x`、`qemu_hexagon`。
- 注意：TriCore QEMU 和 Hexagon 工具链还没有随 Zephyr SDK 一起提供，需要按板卡文档单独安装。

**网络**

- TCP 吞吐最高提升 21%，UDP 最高提升 12%（官方 zperf 回环基准）。
- 新增 **QUIC** 传输和 **HTTP/3** 服务端。
- 新增 **SSH server/client**，可以直接 SSH 到 Zephyr 设备的 Shell。
- 新增 **IPv4 转发、NAT、IPv6 路由通告、DHCPv6 前缀委派**，Zephyr 设备可以当小型路由器。
- 新增 **MCP server**：把板载传感器暴露成 AI agent 可调用的工具。
- 新增 RTP 栈、SNTP server、iperf3 支持、TCP SACK 默认开启。

**多媒体**

- 新增实验性 **mpipe**（Multimedia Pipeline），GStreamer 风格的 source/transform/sink 管线，零拷贝缓冲区。
- 示例：摄像头 + TensorFlow Lite Micro 目标检测 + 画面打码。

**安全与合规**

- **SPDX 3.0 SBOM**：不仅记录“用了哪些源码”，还能记录“怎么编译的”（编译器、编译选项、哪些源码进了哪个库）。
- 注意：SPDX 2.3 仍是默认，生成 3.0 需要显式指定 `--spdx-version 3.0`。
- **hardenconfig** 重构：按安全工作组建议检查配置，给出 CWE 解释，并可让 CI 失败。
- 新增 **FIDO2** 认证器子系统，可通过 USB 或 BLE 把设备做成安全密钥。
- 部分 Silicon Labs、NXP、STM32 器件支持硬件加速 PSA Crypto。

**调试与测试**

- **ZASSERT()**：按模块、按文件设置断言级别。
- 堆内存错误检测：`CONFIG_SYS_HEAP_SANITIZER_ASAN`（native_sim）、`CONFIG_SYS_HEAP_KASAN`（真实目标）。
- tracing 新增终端查看器、Shell、ITM 后端、Perfetto 导出。
- coredump 可通过 UDP 发送，不必插串口。
- native_sim 新增 Wi-Fi、音频、视频、LED、温度传感器、宿主机目录挂载。
- Twister 支持多设备测试和多工具链构建。

**驱动与内核**

- 新增 6 个驱动类：Buzzer、Clock Monitor、DALI、LIN、MUX、Pulse IO。
- STM32F412 上 Thread-Metric 内核测试整体快 3–15%，信号量 give/take 提升超过 15%，消息队列往返提升近 14%。

**板卡**

- 新增 178 块板、29 个 shield。

### 4.4 从 4.4 升级到 4.5 的注意点

4.5 有一些会直接影响现有工程的改动：

- **Ring buffer**：`ring_buf_put_claim()` / `ring_buf_put_finish()` / `ring_buf_get_claim()` / `ring_buf_get_finish()` 被弃用，改用 `ring_buf_put_ptr()` / `ring_buf_get_ptr()`。
- **CMake target**：`flash`、`debug`、`debugserver`、`attach`、`rtt` 这些 CMake target 被移除，改用对应的 `west` 命令。
- **ESP32 板名**：`esp32_devkitc_wroom/...`、`esp32_devkitc_wrover/...` 等别名被移除，使用 `esp32_devkitc/esp32/procpu` 这类新 target。
- **蓝牙**：`CONFIG_BT_RECV_CONTEXT` 及相关选项移除；部分 Host 工作项迁移到专用 Bluetooth RX 工作队列，回调执行线程可能变化。
- **SPDX**：`west spdx --init` 被弃用，构建时用 `CONFIG_BUILD_OUTPUT_META` 直接生成元数据。
- **west flash/debug**：`--skip-rebuild` 移除，改用 `--no-rebuild`。
- **SPI 术语**：`master/slave` 逐步改为 `controller/peripheral`，旧宏进入弃用期。

升级前建议先读官方迁移指南：

- <https://docs.zephyrproject.org/latest/releases/migration-guide-4.5.html>

---

## 5. 安装与开发环境

以下以 Linux（Ubuntu/Debian 系，含 Deepin）为例。

### 5.1 官方最低依赖

| 工具 | 最低版本 |
|---|---|
| CMake | 3.28.0 |
| Python | 3.12 |
| Devicetree compiler（dtc） | 1.4.6 |

官方 Getting Started 以 Ubuntu 24.04 LTS 及以后为基准。其他 Debian 系发行版可以参考，但要注意软件包版本。

### 5.2 安装系统依赖

```bash
sudo apt update
sudo apt install --no-install-recommends git cmake ninja-build gperf \
  ccache dfu-util device-tree-compiler wget python3-dev python3-venv python3-tk \
  xz-utils file make gcc gcc-multilib g++-multilib libsdl2-dev libmagic1
```

AArch64 系统上没有 `gcc-multilib` / `g++-multilib`，可以去掉这两个包。

验证版本：

```bash
cmake --version
python3 --version
dtc --version
```

### 5.3 创建工作区和 Python 虚拟环境

```bash
python3 -m venv ~/zephyrproject/.venv
source ~/zephyrproject/.venv/bin/activate
pip install west

west init -m https://github.com/zephyrproject-rtos/zephyr ~/zephyrproject
cd ~/zephyrproject
west update

west packages pip --install
west zephyr-export
```

说明：

- 以后每次新开终端，都要先 `source ~/zephyrproject/.venv/bin/activate`，否则可能找不到 `west` 或用到错误的 Python 环境。
- `west update` 会拉取大量 HAL、模块和第三方库，首次执行比较慢、占磁盘。
- 只想保留部分芯片/模块时，可以用 west 的 project groups 减少下载量。

### 5.4 安装 Zephyr SDK

官方推荐直接用 `west sdk install`：

```bash
cd ~/zephyrproject/zephyr
west sdk install
```

SDK 包含各架构的编译器、OpenOCD、QEMU 等工具。也可以只安装自己需要的架构工具链：

```bash
west sdk install --help
```

截至 2026-11，Zephyr SDK 最新版本是 **1.0.1**。

### 5.5 验证环境

```bash
west --version
west boards | head
```

能列出板卡，说明工作区和 Python 环境基本正常。

### 5.6 Deepin 25 / Debian 系注意点

本机（2026-11）实测：

- Python 3.12.13：满足要求。
- CMake 3.31.4：满足要求。
- Ninja 1.12.1：满足要求。
- west 1.5.0：已经安装。
- `dtc`：未安装，需要 `sudo apt install device-tree-compiler`。

如果系统 Python 低于 3.12，建议用 `pyenv`、`uv` 或发行版的新版 Python 包，不要直接改系统 Python。CMake 低于 3.28 时，可以用官方二进制、Kitware APT 源或 `pip install cmake`。

### 5.7 磁盘和下载优化

Zephyr 工作区完整拉取后通常是数 GB 级别。空间紧张时可以：

- 只保留需要的 vendor HAL 和模块（west project groups）。
- 定期清理 `build/` 目录。
- 不要把整个 `~/zephyrproject` 放进 Git 仓库；应用工程单独建仓，用 `west.yml` 管理依赖。

---

## 6. 第一个程序

### 6.1 无硬件：QEMU 或 native_sim

先跑一个 hello_world：

```bash
cd ~/zephyrproject/zephyr
west build -p always -b qemu_cortex_m3 samples/hello_world
west build -t run
```

或者用 native_sim，把 Zephyr 当普通 Linux 进程跑：

```bash
west build -p always -b native_sim samples/hello_world
./build/zephyr/zephyr.exe
```

`-p always` 表示强制 pristine build，先清掉旧构建产物，适合第一次或切换板卡时使用。日常可以用 `-p auto`。

### 6.2 有硬件：跑 blinky

以 nRF52840 DK 为例：

```bash
cd ~/zephyrproject/zephyr
west build -p always -b nrf52840dk/nrf52840 samples/basic/blinky
west flash
```

如果板卡没有 LED，或者 LED 不对应，可以改用 `samples/hello_world`，通过串口看输出。

### 6.3 烧录、调试、附加

```bash
west flash                  # 烧录
west debug                  # 启动调试器（通常是 GDB）
west debugserver            # 只启动 debug server
west attach                 # 不复位，附加到正在运行的目标
west build -t run           # 对 QEMU/native_sim 直接运行
```

不同板卡使用不同的 flash runner（OpenOCD、pyOCD、J-Link、DFU 等）。可以显式指定：

```bash
west flash --runner openocd
west flash --runner pyocd
```

首次在 Linux 上用调试探针，可能需要配置 udev 规则，否则会遇到权限问题。

### 6.4 配置与构建分析

```bash
west build -t menuconfig     # 文本界面配置 Kconfig
west build -t guiconfig      # 图形界面配置 Kconfig
west build -t ram_report     # RAM 占用报告
west build -t rom_report     # ROM 占用报告
west build -t dashboard      # 4.4+ 的交互式构建报告
```

`dashboard` 会把 RAM/ROM、Kconfig 来源、初始化级别、devicetree 都汇总到一个 HTML 页面，排查“空间去哪了”很方便。

---

## 7. 应用工程结构

### 7.1 最小工程

```text
my_app/
├── CMakeLists.txt
├── prj.conf
└── src/
    └── main.c
```

`CMakeLists.txt`：

```cmake
cmake_minimum_required(VERSION 3.28.0)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(my_app)

target_sources(app PRIVATE src/main.c)
```

`prj.conf`：

```ini
CONFIG_GPIO=y
CONFIG_LOG=y
CONFIG_PRINTK=y
```

`src/main.c`：

```c
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>

#define LED0_NODE DT_ALIAS(led0)
static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(LED0_NODE, gpios);

int main(void)
{
    if (!gpio_is_ready_dt(&led)) {
        return -1;
    }

    gpio_pin_configure_dt(&led, GPIO_OUTPUT_ACTIVE);

    while (1) {
        gpio_pin_toggle_dt(&led);
        k_msleep(500);
    }
}
```

构建：

```bash
cd my_app
west build -b nrf52840dk/nrf52840 .
west flash
```

### 7.2 devicetree overlay

如果板卡默认没有 `led0` 别名，或者你想换一个 GPIO，可以加 overlay。

`boards/nrf52840dk_nrf52840.overlay`：

```dts
#include <zephyr/dt-bindings/gpio/gpio.h>

/ {
    leds {
        compatible = "gpio-leds";

        my_led: my-led {
            gpios = <&gpio0 13 GPIO_ACTIVE_LOW>;
        };
    };

    aliases {
        led0 = &my_led;
    };
};
```

几个原则：

- 优先改 overlay，不要改 Zephyr 源码里的板级 DTS。
- 先看板卡目录下的 `.dts` 和 `.dtsi`，确认引脚、外设实例名和已有 alias。
- 新外设需要对应的 binding；没有 binding 时，编译会报 “no binding found”。

### 7.3 Kconfig 配置

`prj.conf` 里的每一行都是一个 Kconfig 符号。常用例子：

```ini
# 日志
CONFIG_LOG=y
CONFIG_LOG_MODE_DEFERRED=y

# 蓝牙外设
CONFIG_BT=y
CONFIG_BT_PERIPHERAL=y
CONFIG_BT_DEVICE_NAME="MySensor"

# 网络
CONFIG_NETWORKING=y
CONFIG_NET_IPV4=y
CONFIG_NET_TCP=y
CONFIG_NET_SOCKETS=y

# Shell
CONFIG_SHELL=y
```

查符号：

```bash
west build -t menuconfig
```

在 menuconfig 里按 `/` 搜索符号，能看到依赖关系和当前值。比翻文档快。

---

## 8. 常用 west 命令速查

| 命令 | 作用 |
|---|---|
| `west init -m <manifest> <dir>` | 创建工作区 |
| `west update` | 拉取/更新 manifest 里的所有模块 |
| `west boards` | 列出支持的板卡 |
| `west build -b <board> <app>` | 构建应用 |
| `west build -p always -b <board> <app>` | 强制 pristine 构建 |
| `west build -d <dir>` | 指定构建目录 |
| `west build -t <target>` | 运行 CMake target，如 `menuconfig`、`ram_report` |
| `west flash` | 烧录 |
| `west debug` | 启动调试 |
| `west debugserver` | 只启动调试服务器 |
| `west attach` | 附加到运行中的目标 |
| `west sdk install` | 安装 Zephyr SDK |
| `west packages pip --install` | 安装工作区对应的 Python 依赖 |
| `west zephyr-export` | 注册 Zephyr CMake package |
| `west spdx` | 生成 SBOM |
| `west sign` | 签名镜像（配合 MCUboot） |
| `west manifest` | 查看/修改 manifest |
| `west completion` | 生成 shell 补全 |

构建时给 Kconfig 传参：

```bash
west build -b <board> <app> -- -DCONFIG_LOG=y
```

使用额外的配置文件：

```bash
west build -b <board> <app> -DEXTRA_CONF_FILE=debug.conf
```

使用额外的 devicetree overlay：

```bash
west build -b <board> <app> -DDTC_OVERLAY_FILE=app.overlay
```

---

## 9. 典型应用场景

### 9.1 BLE 传感器 / 可穿戴

- 芯片：nRF52840、nRF5340、nRF54 系列。
- 能力：BLE GATT、LE Audio、Thread、Zigbee、电源管理、MCUboot OTA。
- 优势：Nordic 的 nRF Connect SDK 本身就是基于 Zephyr 的，工具链和示例比较完整。

### 9.2 Wi-Fi 网关 / 物联网节点

- 芯片：ESP32、STM32 + 以太网/Wi-Fi、RISC-V Wi-Fi SoC。
- 能力：IPv4/IPv6、MQTT、CoAP、LwM2M、TLS、HTTP、QUIC、WireGuard、NAT。
- 适用：传感器汇聚、边缘网关、远程运维、设备上云。

### 9.3 USB 设备

- 能力：CDC ACM、HID、MSC、DFU、UVC、FIDO2。
- 例子：USB 转串口、键盘/鼠标、U 盘、固件升级、安全密钥。
- 4.5 的 FIDO2 示例可以直接把 nRF52840 Dongle 变成 Passkey 安全密钥。

### 9.4 工业与汽车

- 总线：CAN、Modbus、LIN、DALI、RS-485（通过 UART + 收发器）。
- 场景：电机控制、PLC、传感器节点、楼宇照明、车载 ECU。
- 4.5 新增 TriCore，对 AURIX 汽车 MCU 是重要信号。

### 9.5 音频与多媒体

- 能力：I2S、音频编解码、视频、mpipe 管线。
- 场景：智能音箱、语音设备、摄像头、显示面板。
- 注意：mpipe 在 4.5 仍是实验性功能。

### 9.6 仿真与 CI

- `native_sim` 可以在 Linux 上跑应用逻辑，适合单元测试和 CI。
- QEMU 可以跑 Cortex-M、x86、RISC-V、TriCore、Hexagon。
- Twister 可以批量跑测试矩阵。

---

## 10. 和 FreeRTOS / RT-Thread / Linux 怎么选

### 10.1 选 Zephyr 的理由

- 需要 **Wi-Fi/BLE/以太网/USB/文件系统/OTA** 等完整能力，不想自己拼组件。
- 产品要覆盖 **多个芯片平台**，希望应用代码和构建方式统一。
- 团队愿意接受 **Kconfig + devicetree + CMake** 的工程化方式。
- 需要 **SBOM、安全加固、长期维护**，尤其是面向欧盟 CRA 的产品。
- 需要 **native_sim/Twister** 做自动化测试。

### 10.2 不选 Zephyr 的理由

- 只做简单 GPIO/ADC/串口控制，FreeRTOS 或裸机更轻。
- 芯片 Flash/RAM 极小，Zephyr 的默认配置放不下。
- 团队依赖厂商 IDE 一键生成工程，短期没有学习 Kconfig/devicetree 的预算。
- 芯片/外设只有厂商 SDK 支持，Zephyr 上游没有驱动。
- 需要功能安全认证，且没有能力自己做认证工作。

### 10.3 一张表看差异

| 维度 | Zephyr | FreeRTOS | RT-Thread | Linux |
|---|---|---|---|---|
| 内核规模 | 中等 | 很小 | 中等 | 很大 |
| 实时性 | 实时 | 实时 | 实时 | 原生非实时（PREEMPT_RT 另说） |
| MMU 依赖 | 不依赖 | 不依赖 | 不依赖 | 依赖 |
| 中间件 | 非常全 | 需外挂 | 很全 | 非常全 |
| 跨厂商 | 强 | 弱（依赖厂商 SDK） | 中等 | 强 |
| 构建复杂度 | 高 | 低 | 中 | 高 |
| 中文资料 | 中等 | 多 | 很多 | 很多 |
| 适合 | 复杂互联产品 | 简单控制 | 国内物联网 | 应用处理器 |

---

## 11. 优势与限制

### 11.1 优势

- **统一工程模型**：一套 west/CMake/Kconfig/devicetree，跨芯片复用。
- **中间件完整**：网络、蓝牙、USB、文件系统、Shell、OTA 基本开箱即用。
- **厂商参与度高**：ST、Nordic、NXP、Renesas、Espressif、Infineon、Silicon Labs 等持续贡献。
- **安全与合规**：SBOM、hardenconfig、CVE 跟踪、安全工作组。
- **测试友好**：native_sim、QEMU、Twister，适合 CI。
- **许可宽松**：Apache-2.0，商业产品友好。
- **治理中立**：Linux 基金会托管，不是单一厂商私有项目。

### 11.2 限制

- **学习曲线陡**：Kconfig、devicetree、CMake、west 四套东西要一起理解。
- **资源占用较大**：默认配置比 FreeRTOS 重，小芯片要仔细裁剪。
- **厂商支持不均衡**：热门芯片好用，冷门外设和部分国产芯片要自己写驱动。
- **版本演进快**：半年一个大版本，API 和 Kconfig 会变，升级要读迁移指南。
- **调试链复杂**：问题可能出在应用、驱动、devicetree、Kconfig、链接脚本或 runner 任一层。
- **不是安全认证 RTOS**：功能安全认证仍要产品侧完成。
- **不是 Linux 替代品**：不适合跑应用处理器上的完整用户空间。

---

## 12. 常见问题排查

### 12.1 `west: command not found`

没有激活虚拟环境：

```bash
source ~/zephyrproject/.venv/bin/activate
```

或者 `west` 装在了别的 Python 环境里。用 `which west`、`pip show west` 确认。

### 12.2 `west build` 找不到 Zephyr

先确认在 Zephyr 工作区内，或者应用工程能通过 `find_package(Zephyr)` 找到 Zephyr：

```bash
west zephyr-export
```

也可以显式设置：

```bash
export ZEPHYR_BASE=~/zephyrproject/zephyr
```

### 12.3 板卡名不对

```bash
west boards | grep -i <关键词>
```

Zephyr 4.x 的板卡 target 经常带 SoC/CPU cluster 限定，例如：

- `nrf52840dk/nrf52840`
- `esp32_devkitc/esp32/procpu`
- `rpi_pico2/rp2350a/m33_0`

只写 `nrf52840dk` 或 `esp32_devkitc` 可能会报错或匹配到旧别名。

### 12.4 CMake / Python 版本不够

症状：`CMake 3.28 or higher is required`、`Python 3.12 or higher is required`。

处理：

- CMake：用官方二进制、Kitware APT 源，或 `pip install cmake`。
- Python：用 `pyenv`、`uv` 或发行版的新版 Python 包，不要直接替换系统 Python。

### 12.5 `dtc` 找不到

```bash
sudo apt install device-tree-compiler
dtc --version
```

### 12.6 烧录权限不足

Linux 下常见 `Permission denied` 或找不到 USB 设备：

- 配置 udev 规则（OpenOCD、J-Link、ST-Link、CMSIS-DAP 各有规则）。
- 把当前用户加入 `plugdev` 组。
- 重新插拔设备。
- 不建议长期用 `sudo west flash` 绕过权限问题。

### 12.7 没有可用的 flash runner

症状：`No flash runner found` 或 `runner not found`。

处理：

- 安装 OpenOCD、pyOCD、J-Link 工具。
- 用 `west flash --runner <name>` 指定。
- 看板卡文档的 “Programming and Debugging” 一节。

### 12.8 Kconfig 符号未知或已移除

症状：`attempt to assign ... unknown symbol`。

处理：

- 用 `menuconfig` 搜索新符号名。
- 查 4.5 迁移指南的 “Removed APIs and options”。
- 注意有些符号是被重命名，不是简单删除。

### 12.9 devicetree binding 找不到

症状：`no binding found for compatible ...`。

处理：

- 确认 `compatible` 拼写和 `dts/bindings/` 下的 YAML 一致。
- 新驱动需要自己写 binding。
- 用 `west build -t dashboard` 或查看生成的 `zephyr.dts` 确认节点是否真的进来了。

### 12.10 RAM/ROM 溢出

症状：`region RAM overflowed`、`region FLASH overflowed`。

处理：

- `west build -t ram_report` / `rom_report` 看谁占得多。
- 关掉不必要的 `CONFIG_LOG`、`CONFIG_SHELL`、网络缓冲区。
- 减小线程栈、网络 buffer、文件系统 cache。
- 用 `-Os` 或 `CONFIG_SIZE_OPTIMIZATIONS=y`。
- 换更大 Flash/RAM 的芯片，或者换 FreeRTOS/裸机。

### 12.11 `west update` 太慢/太占空间

- 用 west project groups 只拉需要的模块。
- 定期清理 `build/`。
- 不要把整个工作区提交到 Git。
- 国内网络环境下，GitHub 访问慢会明显拖慢首次初始化。

### 12.12 ESP32 相关问题

- 使用新板名：`esp32_devkitc/esp32/procpu`、`esp32s3_devkitc/esp32s3/procpu`、`esp32c3_devkitc/esp32c3`。
- 确认 SDK 里有对应 Xtensa/RISC-V 工具链。
- Zephyr 的 ESP32 Wi-Fi/BLE 能用，但生态和资料仍以 ESP-IDF 为主；量产前要评估驱动成熟度。

### 12.13 CH32V003 资源不够

CH32V003 只有 16 KB Flash / 2 KB SRAM。虽然 Zephyr 有板级支持，但：

- 关闭日志、Shell、控制台。
- 使用最小配置，不要开网络/蓝牙/文件系统。
- 只保留必要线程和驱动。
- 如果连最小配置都放不下，直接用 WCH 裸机 SDK 更实际。

---

## 13. 学习路径

建议按这个顺序：

1. **跑通 Getting Started**：装环境、跑 hello_world/blinky。
2. **看 samples**：按领域找例子（`samples/net`、`samples/bluetooth`、`samples/drivers`、`samples/subsys`）。
3. **理解 Kconfig**：学会用 `menuconfig` 搜索和裁剪。
4. **理解 devicetree**：知道 `compatible`、`reg`、`gpios`、`status`、`aliases` 怎么用。
5. **学内核 API**：线程、信号量、互斥锁、消息队列、工作队列、定时器。
6. **学驱动 API**：GPIO、UART、I2C、SPI、ADC、PWM、传感器。
7. **学测试**：Ztest、Twister、native_sim。
8. **学移植**：SoC/board porting、devicetree binding、flash runner。
9. **学安全与升级**：MCUboot、MCUmgr、SBOM、hardenconfig。

---

## 14. 参考链接

- Zephyr 官网：<https://www.zephyrproject.org/>
- Zephyr 文档：<https://docs.zephyrproject.org/latest/>
- Getting Started：<https://docs.zephyrproject.org/latest/develop/getting_started/index.html>
- 支持的板卡：<https://docs.zephyrproject.org/latest/boards/index.html>
- Kconfig 参考：<https://docs.zephyrproject.org/latest/kconfig.html>
- Devicetree bindings：<https://docs.zephyrproject.org/latest/build/dts/api/bindings.html>
- west 文档：<https://docs.zephyrproject.org/latest/develop/west/index.html>
- Twister 文档：<https://docs.zephyrproject.org/latest/develop/twister/index.html>
- 4.5 发布说明：<https://docs.zephyrproject.org/latest/releases/release-notes-4.5.html>
- 4.5 迁移指南：<https://docs.zephyrproject.org/latest/releases/migration-guide-4.5.html>
- 4.4 发布说明：<https://docs.zephyrproject.org/latest/releases/release-notes-4.4.html>
- Zephyr 4.5 发布公告：<https://www.zephyrproject.org/zephyr-rtos-4-5-now-available-two-new-architectures-multimedia-pipelines-sboms-and-more/>
- Zephyr 4.4 发布公告：<https://www.zephyrproject.org/zephyr-rtos-4-4-now-available-wireguard-wi-fi-direct-openrisc-and-more/>
- GitHub Releases：<https://github.com/zephyrproject-rtos/zephyr/releases>
- Zephyr SDK：<https://github.com/zephyrproject-rtos/sdk-ng/releases>

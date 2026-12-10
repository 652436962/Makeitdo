# Zephyr 系统学习文档

> 面向飞控实践的 Zephyr RTOS 学习路线：环境搭建 → 构建体系 → 设备树 → 线程调度 → 子系统 API → 调试 → 飞控落地。命令只给可执行形式，不包脚本。核对时间：2026-11。

## 目 录

- [一、先搞清楚 Zephyr 是什么](#一先搞清楚-zephyr-是什么)
- [二、学习路线总览](#二学习路线总览)
- [三、开发环境搭建](#三开发环境搭建)
- [四、第一个应用 blinky](#四第一个应用-blinky)
- [五、West 与 CMake 构建体系](#五west-与-cmake-构建体系)
- [六、设备树 Devicetree](#六设备树-devicetree)
- [七、Kconfig 与 prj.conf](#七kconfig-与-prjconf)
- [八、线程与调度](#八线程与调度)
- [九、定时与工作队列](#九定时与工作队列)
- [十、常用子系统 API](#十常用子系统-api)
- [十一、调试与日志](#十一调试与日志)
- [十二、飞控落地的注意点](#十二飞控落地的注意点)
- [十三、官方资源与延伸阅读](#十三官方资源与延伸阅读)

---

## 一、先搞清楚 Zephyr 是什么

Zephyr 是 Linux 基金会治理的 RTOS，**不是飞控算法框架**。它给的是一套地基，不给飞控功能。

| Zephyr 提供 | Zephyr 不提供 |
|---|---|
| 抢占式实时内核、多线程与同步原语 | 姿态估计（EKF / 互补滤波） |
| 设备模型（Devicetree）+ 统一子系统 API | 控制律（PID / INDI / MPC） |
| west + CMake 构建体系 | 混控、PWM 分配 |
| 900+ 板卡支持，Arm/RISC-V/Xtensa/ARC | MAVLink、地面站、任务管理 |
| 日志、调试、 MCUboot、网络栈 | 失败保护、返航 |

**和飞控的关系**：Zephyr 只保证"按时执行"，不保证"算得对"。换成 Zephyr 后，[07-无人机算法框架](./开源飞控/07-无人机算法框架-估计控制制导规划.md) 里那些东西一个都不会自动出现，全在应用层自己写或移植。

当前版本：**Zephyr 4.5**（4.4.x 为维护版）。

---

## 二、学习路线总览

| 阶段 | 目标 | 关键产物 |
|---|---|---|
| 1 | 跑通 blinky | 工具链、west 工作区、烧录链路打通 |
| 2 | 理解构建体系 | 能自己写 `CMakeLists.txt` / `prj.conf` |
| 3 | 掌握设备树 | 会用 overlay 挂 I2C/SPI 传感器、改 alias |
| 4 | 线程与同步 | 高优先级控制环 + 低优先级服务线程分工 |
| 5 | 子系统 API | GPIO/I2C/SPI/UART/PWM 读写与回调 |
| 6 | 调试 | 日志分级、RTT、时序实测 |
| 7 | 飞控落地 | 对照 [09-CH32V303 计划](./开源飞控/09-CH32V303-飞控制作计划.md) 开做 |

**建议节奏**：阶段 1–3 在 qemu_x86 或手头开发板上过一遍；阶段 4–6 必须在真板上做（中断延迟和时序只有真板能测）。

---

## 三、开发环境搭建

以 Linux（deepin / Ubuntu / Debian）为例。deepin 不可变系统的包安装走 `pkexec apt install ...`，其余命令直接执行。

```bash
sudo apt install git cmake ninja-build gperf ccache dfu-util device-tree-compiler \
  wget python3-dev python3-pip python3-setuptools python3-wheel \
  xz-utils file make gcc gcc-multilib g++-multilib libsdl2-dev

python3 -m venv ~/zephyr-venv
source ~/zephyr-venv/bin/activate
pip install west

west init ~/zephyrproject
cd ~/zephyrproject
west update
west zephyr-export
pip install -r zephyr/scripts/requirements.txt
```

安装 SDK（版本号从 [sdk-ng releases](https://github.com/zephyrproject-rtos/sdk-ng/releases) 取最新版）：

```bash
tar xvf zephyr-sdk-*_linux-x86_64.tar.xz -C ~
~/zephyr-sdk-*/setup.sh
```

验证：

```bash
west --version
cmake --version
west boards | head
```

> 以后每次开终端先 `source ~/zephyr-venv/bin/activate`。

---

## 四、第一个应用 blinky

先在仿真里跑通，不依赖硬件：

```bash
cd ~/zephyrproject/zephyr
west build -b qemu_x86 samples/basic/blinky
west build -t run
```

换真板（以 CH32V303 EVT 为例）：

```bash
west build -b ch32v303vct6_evt samples/basic/blinky -p always
west flash
```

`-p always` 强制 clean build，换板或改 overlay 后必加，否则会复用旧构建缓存。

---

## 五、West 与 CMake 构建体系

### 5.1 常用 west 命令

```bash
west init ~/zephyrproject       # 初始化工作区
west update                     # 更新所有 module
west boards                     # 列出支持的板卡
west build -b <board> <app>     # 构建
west build -t menuconfig        # 图形化配置
west build -t clean             # 清构建
west flash                      # 烧录
west debug                      # 启动调试器
west attach                     # 附着到已运行目标
```

### 5.2 最小应用结构

```text
my_app/
├── CMakeLists.txt
├── prj.conf
└── src/main.c
```

```cmake
cmake_minimum_required(VERSION 3.20)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(my_app)
target_sources(app PRIVATE src/main.c)
```

构建产物在 `build/zephyr/`：`zephyr.elf`（调试）、`zephyr.hex` / `zephyr.bin`（烧录）。

---

## 六、设备树 Devicetree

DTS 描述"板子上有什么、接在哪"，overlay 用来改板级配置而不动源码。这是 Zephyr 跨平台能力的核心，也是 [02-Zephyr 飞控系统](./开源飞控/02-Zephyr-飞控系统.md) 里 ArduPilot HAL 能做到"换板只写 4 个文件"的原因。

### 6.1 在 C 里取设备

```c
#include <zephyr/drivers/gpio.h>

#define LED0_NODE DT_ALIAS(led0)
static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(LED0_NODE, gpios);

gpio_pin_configure_dt(&led, GPIO_OUTPUT_ACTIVE);
gpio_pin_toggle_dt(&led);
```

### 6.2 overlay 挂传感器

```dts
&i2c0 {
    status = "okay";
    clock-frequency = <I2C_BITRATE_FAST>;

    imu@68 {
        compatible = "invensense,icm20689";
        reg = <0x68>;
        status = "okay";
    };
};
```

### 6.3 飞控常用的 alias 映射

```dts
aliases {
    ardupilot-serial0 = &uart2;   /* MAVLink 地面站 */
    ardupilot-serial1 = &uart4;   /* GPS */
    ardupilot-i2c0    = &i2c0;    /* IMU / 气压计 / 磁力计 */
    ardupilot-spi0    = &spi0;    /* 高速 SPI 传感器 */
    ardupilot-pwm0    = &pwm0;    /* 电调 / 舵机 */
    ardupilot-rcinput = &uart3;   /* SBUS */
};
```

**缺省即不存在**：alias 没写，对应代码路径直接跳过——通用代码里不需要 `#ifdef SOC_FOO`。

生成的完整设备树在 `build/zephyr/zephyr.dts`，排查"设备怎么没起来"时先看它。

---

## 七、Kconfig 与 prj.conf

`prj.conf` 决定编译进哪些功能，等价于配置开关。

```conf
CONFIG_GPIO=y
CONFIG_I2C=y
CONFIG_SPI=y
CONFIG_PWM=y
CONFIG_UART_ASYNC_API=y
CONFIG_SENSOR=y
CONFIG_LOG=y
CONFIG_LOG_MODE_IMMEDIATE=y
CONFIG_PRINTK=y
CONFIG_MAIN_STACK_SIZE=4096
```

交互式配置：

```bash
west build -t menuconfig
```

改完配置直接 `west build` 即可，不用手动清（Kconfig 变更会触发重配置）。

---

## 八、线程与调度

```c
#include <zephyr/kernel.h>

#define FLIGHT_STACK 2048
#define FLIGHT_PRIO 5        /* 数字越小优先级越高 */

K_THREAD_DEFINE(flight_tid, FLIGHT_STACK, flight_entry,
                NULL, NULL, NULL, FLIGHT_PRIO, 0, 0);
```

同步原语：

```c
K_MUTEX_DEFINE(data_mutex);
K_SEM_DEFINE(imu_ready_sem, 0, 1);

k_mutex_lock(&data_mutex, K_FOREVER);
/* 临界区 */
k_mutex_unlock(&data_mutex);

k_sem_take(&imu_ready_sem, K_FOREVER);
```

**飞控约定**：控制环最高优先级（独占 CPU 直到 `.await` 等价的阻塞点），日志/遥测/GPS 解析放低优先级线程，避免优先级反转。实时路径上禁用 `k_malloc`。

---

## 九、定时与工作队列

```c
K_TIMER_DEFINE(loop_timer, on_loop_tick, NULL);
k_timer_start(&loop_timer, K_NO_WAIT, K_MSEC(1));   /* 1 kHz 控制环 */

K_WORK_DELAYABLE_DEFINE(telemetry_work, telemetry_send);
k_work_reschedule(&telemetry_work, K_MSEC(20));     /* 50 Hz 遥测 */

k_msleep(100);
k_sleep(K_USEC(500));
k_yield();
```

- **控制环**：专用高优先级线程 + `k_timer` 唤醒，不要用 workqueue
- **低频服务**：`k_work_delayable` 足够（日志落盘、参数保存、心跳）
- 实测周期抖动用逻辑分析仪或 GPIO 翻转，不要只看代码里的 `K_MSEC`

---

## 十、常用子系统 API

| 子系统 | 关键 API | 飞控用途 |
|---|---|---|
| GPIO | `gpio_pin_configure_dt` / `gpio_pin_set_dt` | 电机使能、LED、片选 |
| I2C | `i2c_read` / `i2c_write` / `i2c_transceive` | IMU、气压计、磁力计 |
| SPI | `spi_transceive` | 高速 IMU（1 kHz 以上采样） |
| UART | `uart_callback_set` / `uart_rx_enable` | GPS、SBUS、遥测 |
| PWM | `pwm_set` / `pwm_set_cycles` | 舵机、电调（注意默认频率限制，见十三） |
| Sensor | `sensor_sample_fetch` / `sensor_channel_get` | 标准化传感器读数 |
| ADC | `adc_read` | 电池电压监测 |

统一 API 的代价是多一层间接：最高频的 IMU 采样路径常需要绕过通用 API 直连寄存器，换取确定性的时序。

---

## 十一、调试与日志

```c
#include <zephyr/logging/log.h>
LOG_MODULE_REGISTER(flight, LOG_LEVEL_DBG);

LOG_INF("roll=%.2f pitch=%.2f", roll, pitch);
```

```bash
west build -t menuconfig      # 打开 CONFIG_LOG / CONFIG_RTT_CONSOLE
west debug                    # 启动 GDB + 调试探针
west attach                   # 附着已运行目标
```

调试建议：

- 用 GPIO 翻转 + 逻辑分析仪测控制环实际周期和抖动，比日志时间戳可靠
- 日志在高频路径上会拉长中断关闭时间，飞行测试时降到 `LOG_LEVEL_WRN`
- J-Link / CMSIS-DAP 探针配 RTT 可在不占 UART 的情况下看日志

---

## 十二、飞控落地的注意点

| 坑 | 说明 |
|---|---|
| Zephyr 不给算法 | EKF、PID、混控全要自己写或移植，见 [07-无人机算法框架](./开源飞控/07-无人机算法框架-估计控制制导规划.md) |
| 默认 PWM 频率 | 有项目为电调同步**直接改 Zephyr 内核**才拿到 400 Hz，选型前先确认目标板 PWM 能力 |
| UART 默认缓冲 | 默认 64 字节可能丢 GPS 包，有项目改到 512 字节 |
| 中断延迟 | 子系统封装引入额外开销，IMU 高频路径考虑绕过 |
| 内存分配 | 实时路径禁用 `k_malloc`，静态分配为主 |
| 纯 Zephyr 飞控项目 | 最好的 `MaroMetelski/quadcopter` 也只是"开发中"的骨架，README 未列已实现功能，无飞行验证 |

**路线选择**：想用 Zephyr 地基又要有飞控功能，走 [02-Zephyr 飞控系统](./开源飞控/02-Zephyr-飞控系统.md) 里的 ArduPilot Zephyr HAL；自研则照 [09-CH32V303 飞控制作计划](./开源飞控/09-CH32V303-飞控制作计划.md) 执行。

---

## 十三、官方资源与延伸阅读

- 入门指南：<https://docs.zephyrproject.org/latest/develop/getting_started/index.html>
- 完整文档：<https://docs.zephyrproject.org/latest/>
- 源码仓库：<https://github.com/zephyrproject-rtos/zephyr>
- SDK 下载：<https://github.com/zephyrproject-rtos/sdk-ng/releases>
- 目录内关联：[00-选型总览](./开源飞控/00-开源飞控与RTOS选型总览.md) · [02-Zephyr 飞控系统](./开源飞控/02-Zephyr-飞控系统.md) · [09-CH32V303 飞控制作计划](./开源飞控/09-CH32V303-飞控制作计划.md)

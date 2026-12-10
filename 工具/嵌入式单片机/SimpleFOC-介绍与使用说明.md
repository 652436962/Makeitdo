# SimpleFOC 介绍与使用说明

> 项目地址：<https://github.com/simplefoc/Arduino-FOC>  
> 官网：<https://simplefoc.com/>  
> 官方文档：<https://docs.simplefoc.com/>  
> 社区论坛：<https://community.simplefoc.com/>  
> 许可：MIT  
> 文档基准：2026-12，SimpleFOClibrary v2.4.0

---

## 1. SimpleFOC 是什么

SimpleFOC 是一个用 C++ 编写的**开源磁场定向控制（FOC，Field Oriented Control）库**，最初面向 Arduino 生态，现已扩展到 STM32、ESP32、Teensy、RP2040 等众多 MCU 平台。它的目标用一句话概括：**让 BLDC（无刷直流电机）和步进电机的 FOC 控制变得"简单、低成本、跨平台"。**

传统上，驱动 BLDC 电机的高性能方案（VESC、ODrive 等）要么贵、要么绑定特定硬件。SimpleFOC 的切入点是：

- 尽可能多地支持 **电机 + 传感器 + 驱动器 + MCU** 的自由组合，换一套硬件只改几行配置；
- 每个硬件组件都是**一个 C++ 对象**，API 直观易读；
- 配套开源驱动板（SimpleFOCShield / Mini 等），整个链路低成本可自制。

### 1.1 关键事实

| 项目 | 内容 |
|---|---|
| 主库 | SimpleFOClibrary（Arduino-FOC 仓库） |
| 许可 | MIT |
| 最新版本 | v2.4.0（新增 `estimated_current` 转矩模式、`custom`/`angle_nocascade` 运动模式、前馈项等） |
| 主要作者 | Antun Skuric（askuric），及社区贡献者 |
| 学术出版 | JOSS 论文（Journal of Open Source Software）可引用 |
| 支持电机 | BLDC / PMSM、步进电机（两相） |
| 支持 MCU | Arduino（UNO R4、MEGA、DUE、MKR 等）、STM32、ESP32 全系（S2/S3/C3/C6）、Teensy 3.x/4.x、RP2040/RP2350、SAMD、Portenta H7、nRF52、SILABS（Nano Matter）等 |
| 官方驱动板 | SimpleFOCShield、SimpleFOCMini、DriveShield、QtFOC、Nano、microspora |
| 配套工具 | SimpleFOC Studio（桌面 GUI）、WebController（浏览器版） |
| 交流渠道 | 社区论坛 + Discord |

### 1.2 它适合什么，不适合什么

**适合：**
- 云台电机（Gimbal motor）的低成本高精度控制；
- 机器人关节、机械臂、触觉反馈（Haptics）、力反馈方向盘；
- 教学和学习 FOC 原理（代码可读性好，文档完整）；
- 中小功率场景（一般峰值 20A 以内，取决于驱动板）；
- 需要在不同 MCU 平台间快速迁移的项目。

**不适合 / 有局限：**
- **超大功率**（>50A）场景，请看 VESC；
- **高性能伺服替代品**：默认控制频率、电流环性能不如商用伺服驱动器，对实时性要求极高的场合需要自己深度优化；
- **功能安全认证**：没有 ISO 13849 / IEC 61508 之类认证；
- 高速场景下电压模式转矩控制精度有限，需要真正电流闭环时应使用 `foc_current` 模式并配置电流采样。

### 1.3 与同类项目对比

| | SimpleFOC | VESC | ODrive | moteus (mjbots) | Tinymovr |
|---|---|---|---|---|---|
| 定位 | 简单、跨平台的 FOC 库 | 电调（滑板/电动车） | 机器人关节驱动 | 机器人关节驱动 | 机器人关节驱动 |
| 开源固件 | ✅ | ✅ | ⚠️ 近年部分闭源 | ✅ | ✅ |
| 开源硬件 | ✅（官方板全套） | ✅ | ⚠️ | ✅ | ❌ |
| 硬件绑定 | 无，随便组合 | 绑定 VESC 板 | 绑定 ODrive 板 | 绑定 moteus 板 | 绑定自家板 |
| 成本 | 很低（可自制） | >100$ | >200$ | 70–160$ | ~90$ |
| 功率等级 | 低-中（≤20A 常见） | 很高（>100A） | 高（>50A） | 中-高 | 低-高 |
| 步进电机支持 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 上手难度 | 低 | 中 | 中 | 中 | 中 |

一句话：**SimpleFOC 是"软件库 + 自由硬件"，其他几家多是"整套硬件方案"。**

---

## 2. FOC 是什么（一分钟版）

BLDC 电机要平稳转动、精确控制转矩，核心问题是：**如何让定子产生的磁场始终以最优角度"拖"着转子磁铁转。**

FOC 的做法：

1. **测量转子位置**（编码器 / 霍尔 / 无感估计）；
2. **Clarke / Park 变换**：把三相电流变换到随转子旋转的 d-q 坐标系；
3. 在 d-q 系里，**q 轴电流正比于转矩、d 轴电流控制磁场**——把交流控制问题变成两个直流量（类似控制有刷 DC 电机）；
4. **逆 Park / 逆 Clarke（或 SVPWM）**：算出三相电压，经 PWM 输出到半桥。

对用户来说，SimpleFOC 把以上全部封装在 `motor.loopFOC()` 一次调用里。

```
传感器 ──┐
         ▼
    ┌─ loopFOC() ── Clarke/Park ── PI(q轴) ── SVPWM ── 三相PWM ── 电机
    │
    └─ move()  ── 运动控制环（转矩/速度/位置 PID）── 目标电流/电压
```

---

## 3. 库的架构：四个核心对象

SimpleFOC 的代码结构非常模块化，最小系统由这几个 C++ 对象组成：

| 对象 | 职责 | 典型类 |
|---|---|---|
| **Motor** | 电机本体 + FOC 算法 + 运动控制环 | `BLDCMotor`、`StepperMotor` |
| **Driver** | 功率级 PWM 接口 | `BLDCDriver3PWM`、`BLDCDriver6PWM`、`StepperDriver4PWM`、`StepperDriver2PWM` |
| **Sensor** | 转子位置反馈 | `Encoder`、`HallSensor`、`MagneticSensorSPI/I2C/Analog/PWM`、`GenericSensor` |
| **CurrentSense**（可选） | 相电流采样 | `InlineCurrentSense`、`LowsideCurrentSense`、`HighsideCurrentSense` |

另有辅助对象：

| 对象 | 职责 |
|---|---|
| `Commander` | 串口/I2C 命令行接口，实时调参 |
| `StepDirListener` | 步进方向脉冲接口，当"高级步进驱动"用 |
| `PIDController` / `LowPassFilter` | 内部使用的 PID 和低通滤波，可单独使用 |

对象之间用 `link*()` 显式组装：

```cpp
sensor.init();
motor.linkSensor(&sensor);
driver.init();
motor.linkDriver(&driver);
currentSense.init();
motor.linkCurrentSense(&currentSense);
motor.init();
motor.initFOC();
```

### 3.1 控制模式一览（v2.4）

**转矩控制（Torque）** —— 决定 `move()` 输出到 FOC 环的目标量：

| 模式 | 说明 | 是否需要电流采样 |
|---|---|---|
| `voltage` | 电压模式，直接控制 Uq | ❌（最简单，默认） |
| `estimated_current` | 基于电机模型（相电阻）估算电流 | ❌ |
| `dc_current` | 直流电流模式，用单电流估计 | 1 路 |
| `foc_current` | 完整 FOC 电流闭环（d-q 解耦 PI） | 2–3 路 |

**运动控制（Motion Control）**：

| 模式 | 说明 |
|---|---|
| `torque` | 直接转矩（电压/电流）控制 |
| `velocity` | 速度闭环 |
| `angle` | 位置闭环（默认级联：位置环 → 速度环 → 转矩） |
| `angle_nocascade` | 位置环不级联速度环（大惯量负载更稳） |
| `velocity_openloop` | 开环速度（无需传感器） |
| `angle_openloop` | 开环位置（无需传感器） |
| `custom` | 用户自定义控制函数 |

v2.4 起**开环模式也能搭配电流类转矩模式**（如 `velocity_openloop` + `foc_current`）。

---

## 4. 支持硬件速查

### 4.1 MCU

| 平台 | 支持情况 | 备注 |
|---|---|---|
| Arduino AVR（UNO/MEGA/Nano） | ✅ | 性能弱，UNO R4（Renesas）更好；3PWM 电压模式可用 |
| Arduino DUE / MEGA | ✅ | 速度稍快 |
| STM32 | ✅ 功能最全 | Nucleo、Bluepill、B-G431B-ESC1、H7 等都有官方示例；低侧电流同步采样支持最好 |
| ESP32 全系 | ✅ | v2.4 对 ESP32 做了大量安全优化，兼容 arduino-esp32 v3.x |
| Teensy 3.x / 4.x | ✅ | 性能好，适合高控制频率 |
| RP2040 / RP2350 | ✅ | Pico 便宜好用 |
| SAMD21/51、nRF52、Portenta H7 | ✅ | MBED 核心注意 PWM 引脚限制 |
| SILABS | ✅ | Arduino Nano Matter 官方支持 |

### 4.2 电机

- **BLDC / PMSM**：云台电机（低 KV、大相电阻，最好上手）、无人机电机（需电流环）、滑板轮毂电机等；
- **步进电机**：两相步进当成"两相 BLDC"做 FOC，安静、高效、力矩可控。

电机需要知道的关键参数：**极对数（pole pairs）** 和 **相电阻**（voltage 模式下用于限制电压）。

### 4.3 位置传感器

| 类型 | 类 | 常见型号 | 备注 |
|---|---|---|---|
| 增量编码器 | `Encoder` | 各类 AB/ABZ 正交编码器 | 引脚最好支持中断/定时器编码器 |
| 霍尔传感器 | `HallSensor` | 3 霍尔电调内置 | 精度低（60° 电角度），适合速度环 |
| 磁编码器 SPI | `MagneticSensorSPI` | AS5047P、AS5048A、MA730、MT6835 等 | 精度高，首选 |
| 磁编码器 I2C | `MagneticSensorI2C` | AS5600、MT6701 | 接线少，速度稍慢 |
| 磁编码器模拟 | `MagneticSensorAnalog` | AS5600 模拟模式 | 受 ADC 精度限制 |
| 通用传感器 | `GenericSensor` | 外部提供角度回调 | 接 CAN 反馈、仿真等 |

**推荐组合**：磁编码器 SPI（如 AS5047P + 磁钢），分辨率 14 位，接线 4 根。

### 4.4 驱动板（功率级）

| 接口类型 | 类 | 典型芯片/板 |
|---|---|---|
| 3PWM（半桥芯片自带死区） | `BLDCDriver3PWM` | L6234、DRV8302、SimpleFOCShield、SimpleFOCMini、L298N（低压玩具级） |
| 6PWM（MCU 生成 6 路带死区） | `BLDCDriver6PWM` | B-G431B-ESC1、HMBGC、IR2101 自搭半桥 |
| 4PWM（步进两全桥） | `StepperDriver4PWM` | DRV8833、L298N、TB6612 |
| 2PWM（步进驱动器接 EN/DIR 类） | `StepperDriver2PWM` | A4988、DRV8825 的 STEP/DIR 方式 |

扩展库 [SimpleFOCDrivers](https://docs.simplefoc.com/drivers_library) 还提供 DRV8316、DRV83xx 系列、无感磁链观测器（sensorless）、CAN 通信、Flash 参数存储等。

---

## 5. 安装

### 5.1 Arduino IDE

1. 库管理器搜索 **"Simple FOC"**，安装 SimpleFOClibrary；
2. （可选）再装 SimpleFOCDrivers 扩展库。

### 5.2 PlatformIO

```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
framework = arduino
lib_deps =
    askuric/Simple FOC@^2.4.0
```

### 5.3 源码安装

从 GitHub 下载 zip 或 clone 仓库，放到 Arduino 的 `libraries` 目录。

---

## 6. 快速上手：三个递进示例

> 推荐按官方 Getting Started 流程走：先测传感器 → 再测驱动器（开环）→ 最后闭环。一小时内可让电机转起来。

### 6.1 开环速度（不需要传感器，先验证硬件）

```cpp
#include <SimpleFOC.h>

BLDCMotor motor(11);              // 极对数
BLDCDriver3PWM driver(9, 5, 6, 8); // U/V/W 相 PWM 引脚 + 使能引脚

void setup() {
  driver.voltage_power_supply = 12;   // 供电电压
  driver.init();
  motor.linkDriver(&driver);

  motor.voltage_limit = 3;            // 开环限压（从云台电机小值开始！）
  motor.velocity_limit = 20;          // rad/s

  motor.controller = MotionControlType::velocity_openloop;
  motor.init();

  motor.target = 2.0;                 // 目标速度 rad/s
}

void loop() {
  motor.move();
}
```

> ⚠️ 开环模式下电机发热大，`voltage_limit` 从相电阻对应的安全电流算起：`V = I × R_phase`。

### 6.2 位置闭环（磁编码器 SPI）

```cpp
#include <SimpleFOC.h>

BLDCMotor motor(11);                     // 极对数
BLDCDriver3PWM driver(9, 5, 6, 8);
MagneticSensorSPI sensor(AS5147P, 10);   // 型号 + SPI 片选引脚

Commander command = Commander(Serial);
void onMotor(char* cmd) { command.motor(&motor, cmd); }

void setup() {
  sensor.init();
  motor.linkSensor(&sensor);

  driver.voltage_power_supply = 12;
  driver.init();
  motor.linkDriver(&driver);

  // 运动控制参数
  motor.controller = MotionControlType::angle;
  motor.PID_velocity.P = 0.2;
  motor.PID_velocity.I = 20;
  motor.PID_velocity.output_ramp = 1000;
  motor.LPF_velocity.Tf = 0.01;

  motor.P_angle.P = 20;
  motor.voltage_limit = 3;

  motor.useMonitoring(Serial);
  motor.init();
  motor.initFOC();                       // 校准 + 进入 FOC

  command.add('M', onMotor, "motor");
  Serial.println("Motor ready.");
  motor.target = 1.0;                    // 目标角度 rad
}

void loop() {
  motor.loopFOC();      // FOC 电流/电压环（越快越好，kHz 级）
  motor.move();         // 运动控制环（默认每 10ms 或尽量快）
  motor.monitor();      // 串口监控输出
  command.run();        // 串口命令处理
}
```

串口输入 `M` 回车进入命令模式，输入 `T3.14` 设目标角度，`MP`、`MI` 在线调 PID——**不需要重新烧录就能调参**。

### 6.3 完整 FOC 电流闭环（低侧采样）

```cpp
#include <SimpleFOC.h>

BLDCMotor motor(11);
BLDCDriver6PWM driver(PA8, PA9, PA10, PB13, PB14, PB15);
LowsideCurrentSense cs(0.003, -64.0, PA0, PA1, PA2); // 采样电阻/增益/引脚

void setup() {
  driver.voltage_power_supply = 12;
  driver.init();
  motor.linkDriver(&driver);

  cs.init();
  motor.linkCurrentSense(&cs);

  // 转矩控制：完整 FOC 电流模式
  motor.torque_controller = TorqueControlType::foc_current;
  motor.controller = MotionControlType::torque;
  motor.PID_current_q.P = 0.5;
  motor.PID_current_q.I = 100;
  motor.PID_current_d.P = 0.5;
  motor.PID_current_d.I = 100;
  motor.current_limit = 2;   // A

  motor.init();
  motor.initFOC();
}

void loop() {
  motor.loopFOC();
  motor.move();
}
```

> 电流环要求 `loopFOC()` 跑得足够快（建议 ≥5–10 kHz），对 MCU 和 ADC 时序有要求，STM32 上体验最好。

---

## 7. 调参与工具

### 7.1 调参流程（官方推荐）

1. **测电机参数**：极对数（手动转一圈数磁阻点数）、相电阻（万用表）、KV 值；
2. **调速度环 PID**：先 P 后 I，配合输出斜坡 `output_ramp` 防抖；
3. **调位置环 P**：级联模式下位置环先只加 P；
4. **调电流环**（仅 `foc_current` 模式）：先 q 后 d，看 `monitor` 曲线收敛。

### 7.2 SimpleFOC Studio

Python 编写的桌面 GUI（需 Qt），连接串口即可：

- 实时绘制位置/速度/电流曲线；
- 图形化调所有 PID / LPF / 限制参数；
- 保存/加载电机配置；
- 直接发运动指令。

```bash
pip install simplefoc-studio   # 或从 GitHub 拉源码运行
```

浏览器党可以用 [SimpleFOCWebController](https://docs.simplefoc.com/webcontroller)（Web Serial，Chrome/Edge 直连）。

### 7.3 Commander 常用命令速查

| 命令 | 作用 |
|---|---|
| `T<值>` | 设置目标（角度/速度/转矩） |
| `MP` / `MI` / `MD` | 调 P / I / D |
| `ML` | 设置电压/电流限制 |
| `MM` | 显示运动控制模式 |
| `MS` | 打印所有配置 |
| `?` | 帮助 |

### 7.4 常见坑

- **PWM 引脚选择**：不是所有引脚都有对应定时器通道，Arduino/MBED 平台尤其要注意（官方有 Choosing PWM pins 指南）；
- **极对数填错**：电机抖动不转、校准失败，90% 的"电机不转"都是它；
- **`initFOC()` 校准时电机必须能动**：会先动 1 相再转一圈对齐编码器方向，被卡住会失败；
- **开环发热**：开环没有反电动势抵消，电压给大了电机狂热，先算 `V = I × R`；
- **ESP32 ADC 引脚**：电流采样引脚在 ESP32 上限制较多，参考 Choosing ADC pins；
- **中断优先级**：ESP32 上其他高频中断（如 WiFi）会破坏 FOC 实时性，驱动电机时慎用 WiFi；
- **磁编码器对齐**：磁钢要同心、气隙 0.5–2mm，偏心会导致角度周期性误差 → 低速抖动。

---

## 8. 官方开发板

| 板 | 形态 | 规格 | 适合 |
|---|---|---|---|
| **SimpleFOCShield v4.1** | Arduino UNO/Nucleo 扩展板 | 峰值 8A，带电流采样 | 入门首选，直接插 UNO |
| **SimpleFOCMini v2.3** | 微型驱动板 | 峰值 8A | 配任意 MCU（含 ESP32/Pico），自制机器人关节 |
| **SimpleFOC DriveShield** | 大电流 UNO shield | 20A | 轮毂电机级别 |
| **QtFOC** | XIAO / QT Py 尺寸 | 峰值 8A | 超紧凑空间 |
| **SimpleFOC Nano** | Nano shield | 2.5A | 小步进/小云台 |
| **microspora** | 全集成（STM32+驱动+编码器+CAN） | 峰值 8A | 一块板解决，支持 CAN 组网 |

所有官方板**开源硬件**（Gerber 可下载），可以发 JLCPCB 自制，官方文档有打样和焊接指南。

---

## 9. 典型应用场景

- **云台 / 手持稳定器**：SimpleFOC 的发家场景；
- **机器人腿/关节**：Mini + 磁编码器是社区最流行的关节方案；
- **触觉设备**：力反馈方向盘（Steer-by-wire）、旋钮、遥杆；
- **倒立摆/科研教学**：Reaction wheel pendulum 官方示例；
- **静音步进替代**：3D 打印机、精密平台的步进 FOC 化；
- **教学**：JOSS 论文 + 完整文档，是学 FOC 原理最好的教材之一。

---

## 10. 基于 SimpleFOC 的开源项目

以下项目均确认在固件中使用 SimpleFOC 库（截至 2026-12，Star 数为大致量级），可作为学习参考或二次开发的基础。

### 10.1 力反馈旋钮（SimpleFOC 最出圈的应用方向）

| 项目 | Stars | 简介 |
|---|---|---|
| [SmartKnob](https://github.com/scottbez1/smartknob) | ~22k | **SimpleFOC 生态最著名的项目。** 云台电机 + 磁编码器做闭环力矩控制，把旋钮的"棘轮手感、端点、回弹"全部变成软件定义。旗舰版 SmartKnob View 在旋钮中央嵌 240x240 圆形 LCD（线穿过电机中空轴），PCB 挠曲 + 贴片电阻做按压应变检测。ESP32 + TMC6300 驱动，固件核心是 `motor_task.cpp` 中的 SimpleFOC 转矩环。许可证 Apache-2.0 / CC-BY-4.0 |
| [X-Knob](https://github.com/SmallPond/X-Knob) | — | **中文社区代表作**，SmartKnob 与 X-TRACK UI 框架的合体：LVGL 界面 + 7 种旋钮模式（边界、棘轮、回弹等组合），支持 MQTT 智能家居控制和蓝牙 Surface Dial。硬件为 ESP32-S3 + MT6701 磁编码器 + 3205 无刷电机（约 10 元）+ 圆形 GC9A01 屏 + 锂电池，成本远低于原版 SmartKnob |
| Super Dial | — | B 站 @455555菌 与 @虫二 开源的电机旋钮屏，是 X-Knob 的硬件灵感来源，用低成本直筒结构替换原版 SmartKnob 的昂贵中空轴电机（见 X-Knob README 中的介绍） |

> 旋钮类项目还有第三方的 NanoFOC DevKit++（SmartKnob 社区成员设计的小型硬件，SmartKnob 固件开箱即用，见 SmartKnob README 介绍），以及 Hackaday 上大量复刻（如 Kokensha 的简化版，换用普通电机 + 外置屏）。

### 10.2 官方示例项目

官方示例有两个入口，均已收录在下面（链接逐个验证可用）：

- **官网示例项目页**：<https://www.simplefoc.com/example_projects>（教程项目 + 官方精选社区视频）
- **文档示例页**：<https://docs.simplefoc.com/examples>（12 篇教程，含接线图和代码）

**有独立 GitHub 仓库的完整项目：**

| 项目 | 简介 |
|---|---|
| [SimpleFOC Balancer](https://github.com/simplefoc/Arduino-FOC-balancer) | 两轮自平衡机器人：两个云台电机 + 两块 SimpleFOCShield，双 PID 级联控制，含 STL/CAD 文件和 BOM，即插即玩 |
| [Reaction Wheel Inverted Pendulum](https://github.com/simplefoc/Arduino-FOC-reaction-wheel-inverted-pendulum) | 反作用轮倒立摆（~164 stars），SimpleFOC Shield + 云台电机，状态空间 LQR 控制器，适合算法实验平台；3D 打印件在 [Thingiverse](https://www.thingiverse.com/thing:4416233) |
| [Stepper Motor Control with SimpleFOCShield](https://docs.simplefoc.com/stepper_control_shield) | 步进电机 + SimpleFOCShield 的闭环控制，把 NEMA17 做成"安静的大力矩闭环电机" |

**官方文档教程式示例（每篇含完整接线图 + 代码 + 调参说明）：**

| 示例 | 硬件组合 | 链接 |
|---|---|---|
| 位置闭环入门 | SimpleFOCShield + 云台电机 + AMT103 编码器 | [position_control_example](https://docs.simplefoc.com/position_control_example) |
| 速度闭环入门 | SimpleFOCShield + 云台电机 + AS5600 | [velocity_control_example](https://docs.simplefoc.com/velocity_control_example) |
| 云台控制器 | HMBGC V2.2 云台板 + I2C 编码器 | [gimbal_velocity_example](https://docs.simplefoc.com/gimbal_velocity_example) |
| 倒立摆（教程版） | SimpleFOCShield + 动量轮 | [simplefoc_pendulum](https://docs.simplefoc.com/simplefoc_pendulum) |
| 位置闭环（Nucleo） | STM32 Nucleo-64 + L6234 | [position_control_nucleo_example](https://docs.simplefoc.com/position_control_nucleo_example) |
| 大电流驱动 | DRV8302 板 + Nucleo/Arduino | [drv8302_example](https://docs.simplefoc.com/drv8302_example) |
| 双电机力反馈 | SimpleFOCShield x2 + AS5600/AMT103（Steer-by-Wire） | [haptics_examples](https://docs.simplefoc.com/haptics_examples) |
| 步进控制（Nucleo） | Nucleo + L298N + NEMA17 | [stepper_control_nucleo](https://docs.simplefoc.com/stepper_control_nucleo) |
| Mini + UNO | SimpleFOCMini + Arduino UNO | [mini_example](https://docs.simplefoc.com/mini_example) |
| Mini + Nucleo | SimpleFOCMini + STM32 Nucleo | [mini_example_nucleo](https://docs.simplefoc.com/mini_example_nucleo) |
| 无感 FOC | Nucleo + SimpleFOCDrivers 磁链观测器 | [sensorless_foc_nucleo_example](https://docs.simplefoc.com/sensorless_foc_nucleo_example) |

**官方精选社区视频项目**（来自官网 example_projects 页的 Featured community projects，YouTube 链接均验证可达）：

| 视频 | 链接 | 内容看点 |
|---|---|---|
| DIY haptic input knob: BLDC motor + round LCD | [YouTube](https://www.youtube.com/watch?v=ip641WmY4pA) | SmartKnob 作者 Scott Bezek 的原始演示——SimpleFOC 官方置顶的"镇店之宝" |
| I Built a New Kind of Star System Inside a Coffee Table | [YouTube](https://www.youtube.com/watch?v=x3iUpv1Wclw) | 咖啡桌内会动的"星系"艺术装置 |
| I made an animatronic manta ray lamp! | [YouTube](https://www.youtube.com/watch?v=gm7lJdtPDAk) | 会扇动"翅膀"的动画鳐鱼灯 |
| Making Aim assist real | [YouTube](https://www.youtube.com/watch?v=9wdTMc54OPQ) | 现实版"辅助瞄准"，力反馈玩出新花样 |
| I built a baby rotary speaker based on a Leslie 122 | [YouTube](https://www.youtube.com/watch?v=oRT1C9RtNtw) | 复刻 Leslie 旋转音箱的"迷你旋转喇叭" |
| Tapeshnik Pt.6: Spindle Motor Control | [YouTube](https://www.youtube.com/watch?v=3gg_O02B6kA) | DIY 机床主轴电机的 FOC 控制 |
| We Took Our Etch-A-Sketch Robot to OpenSauce | [YouTube](https://www.youtube.com/watch?v=p4cUWCG7fM4) | 磁力画板绘图机器人 |
| Makech - Second Generation Quadruped Robot | [YouTube](https://www.youtube.com/watch?v=ETEX-fiC768) | 四足机器人二代 |
| simpleFOC gokart | [YouTube](https://www.youtube.com/watch?v=NIp7VRE-ZG0) | SimpleFOC 驱动的卡丁车 |
| Tiny wheeled inverted pendulum powered by SimpleFOC | [YouTube](https://www.youtube.com/watch?v=5sXEKwi0VvQ) | 小型轮式倒立摆（平衡车） |
| SimpleFOC 家のドロイド【電子工作 | [YouTube](https://www.youtube.com/watch?v=VEoghlQHK6E) | 日语频道：家用"星球大战式"机器人 |
| Self balancing bike ver. 2 | [YouTube](https://www.youtube.com/watch?v=dHJQcyGBasM) | 自平衡摩托车（反应轮方案） |
| Drifting with a Two-Wheeled Robot | [YouTube](https://www.youtube.com/watch?v=D_PE1BMayu8) | 会漂移的两轮机器人 |
| AI Designed This Linear Motor | [YouTube](https://www.youtube.com/watch?v=QiLD2wS3MTo) | AI 设计的直线电机 |
| Finally Solved? 3D Printed Robotic Actuators | [YouTube](https://www.youtube.com/watch?v=02vmEU2-5d4) | 3D 打印机器人关节执行器（James Bruton 等频道常见路线） |
| ESP32 dual motor BLDC driver! fully support simpleFOC! | [YouTube](https://www.youtube.com/watch?v=IgbAx9IfV7Q) | ESP32 双电机驱动板方案 |

### 10.3 机器人与关节执行器

| 项目 | Stars | 简介 |
|---|---|---|
| [Janus Controller](https://github.com/byDagor/Janus-Controller) | ~135 | ESP32 DevKit shield 形态的 BLDC 驱动板（DRV8305 + MA730 板载编码器 + 温度/电流检测，峰值 23A），README 明确推荐 SimpleFOC 并提供适配 ESP32 的位置/速度控制示例代码；作者用它搭了 "Big J" 五连杆并联直驱机械臂。JLCPCB 可 SMT 代工，硬件文档非常完整 |
| [microspora 固件](https://github.com/simplefoc/SimpleFOC-microspora) | — | 官方 microspora 一体化驱动板（STM32G431 + DRV8316 + MT6701 + CAN）的参考固件，走 PlatformIO + CAN 组网，是学习多节点 CAN 电机控制的好起点 |

> 说明：社区里大量四足/腿式机器人用 SimpleFOCMini + 磁编码器做关节（B 站、YouTube 上视频很多），但完整开源硬件 + 固件 + 结构的仓库相对少，动手做机器人时可参考上面两个项目的驱动板思路。

### 10.4 力反馈方向盘（Sim Racing）

| 项目 | Stars | 简介 |
|---|---|---|
| [wheel03-pico](https://github.com/suryavip/wheel03-pico) | — | DIY 直驱力反馈方向盘：Raspberry Pi Pico + **平衡车电机（hoverboard motor）** + 2x IBT-2 驱动 + AS5600 编码器，电机控制层用 SimpleFOC，PC 端配套软件经 USB 串口接 vJoy 映射到游戏。项目分模块组织（配置/接线/传感器/驱动/电机/踏板/通信），代码可读性好 |

> 提示：Sim racing 圈另一个主流 DIY 方案是 [FFBeast](https://ffbeast.github.io/) 和 [OpenFFBoard](https://github.com/Ultrawipf/OpenFFBoard)（不基于 SimpleFOC，走 STM32H7 + 专用固件，1k+ stars），转矩更大（12–15Nm+）；想用 hoverboard 电机 + SimpleFOC 低成本入门可以参考 wheel03-pico 的路线。

### 10.5 中文社区项目（DengFOC 生态）

**[灯哥开源 DengFOC](https://github.com/ToanTech/Deng-s-foc-controller)**（~1.5k stars）是国内最完整的 SimpleFOC 本土化生态——作者灯哥正是 **SimpleFOC 官方中文文档的翻译者**。核心硬件是 ESP32 主控的双路无刷 FOC 驱动板（12–24V、单路 120W、板载电流检测），完全兼容 SimpleFOC 库，配套 B 站视频教程、PDF 使用文档、QQ 交流群和淘宝套件，入门门槛极低。

| 项目 | 简介 |
|---|---|
| [Deng-s-foc-controller](https://github.com/ToanTech/Deng-s-foc-controller) | 核心驱动板（V1–V3 开源 PCB/BOM/Gerber + 使用文档 PDF），国内玩家最常用的 SimpleFOC 入门硬件之一 |
| [Balance_Bot_DengFOC](https://github.com/ToanTech/Balance_Bot_DengFOC) | 无刷自平衡车，基于 SimpleFOC 官方平衡车项目低成本化改进：2204 云台电机 x2 + AS5600 x2 + MPU6050，微信小程序蓝牙遥控 |
| [Inverted_Pendulum_DengFOC](https://github.com/ToanTech/Inverted_Pendulum_DengFOC) | 动量轮倒立摆，基于 SimpleFOC 官方项目小型化，LQR 控制 + 串口在线调参 |
| [Lailuo_DengFOC](https://github.com/ToanTech/Lailuo_DengFOC) | 莱洛三角形自平衡"独轮"结构，配套 WiFi 可视化调试上位机 |
| [py-apple-bldc-quadruped-robot](https://github.com/ToanTech/py-apple-bldc-quadruped-robot) | 无刷四足并联腿机器狗（菠萝狗）——DengFOC 驱动板批量驱动 8+ 个云台电机的完整实例，另有一整套四足控制软件 [py-apple-dynamics](https://github.com/ToanTech/py-apple-dynamics) |
| [DengFOC_FFBKnob](https://github.com/ToanTech/DengFOC_FFBKnob) | DengFOC 版力反馈旋钮（SmartKnob 思路的低成本实现） |
| [DengFOC 官网](http://dengfoc.com/) | 课程讲义 + 库文档 + 硬件文档，纯中文，还有"手把手教写 FOC 算法"B 站系列课 |

> 注意区分：配套应用项目（平衡车、倒立摆等）直接运行 SimpleFOC 库；而 [DengFOC_Lib](https://github.com/ToanTech/DengFOC_Lib)（610 stars）是灯哥后来**自研的极简 FOC 库**（仅参考了 SimpleFOC 的设计，更开放、内存占用更低），不属于 SimpleFOC 应用。

其他中文项目：

| 项目 | 简介 |
|---|---|
| [simplefoc_balance_car](https://github.com/FranHawk/simplefoc_balance_car)（FranHawk） | ESP32 自平衡车：板载双路电机驱动 + 电流环，FreeRTOS 任务分核跑平衡环/速度环/灯效，开源 PCB（立创 EDA）+ 3D 打印件 + CSDN 教程 + B 站视频 |
| [X-Knob](https://github.com/SmallPond/X-Knob)（见 10.1） | 中文 LVGL 力反馈智能旋钮 |

### 10.6 选型建议

- **想学 SimpleFOC 本身**：先跑官方示例（10.2 节），代码量小、文档全；
- **零基础中文入门**：DengFOC 生态（10.5 节）——中文文档 + 视频课 + 套件齐全，跟着做平衡车或倒立摆即可走完全流程；
- **想做触觉旋钮/人机交互**：SmartKnob（资料最全）或 X-Knob（中文文档 + 成本低）；
- **想做机器人关节/机械臂**：Janus Controller（自焊驱动板 + FOC 位置控制）或官方 microspora；想做四足可参考菠萝狗；
- **想做游戏外设**：wheel03-pico（低成本直驱 FFB）；
- 找更多项目：[SimpleFOC 社区论坛](https://community.simplefoc.com/) 的 Projects 版块和 GitHub 搜索 `simplefoc` topic。

---

## 11. 资源汇总

| 资源 | 链接 |
|---|---|
| 官方文档（含中文版） | <https://docs.simplefoc.com/>（中文：<https://docs.simplefoc.com/docs_chinese>） |
| GitHub 主库 | <https://github.com/simplefoc/Arduino-FOC> |
| 扩展驱动库 | <https://github.com/simplefoc/Arduino-FOC-drivers> |
| SimpleFOC Studio | <https://github.com/simplefoc/SimpleFOCStudio> |
| 官方驱动板合集 | <https://docs.simplefoc.com/boards> |
| 官方示例项目页 | <https://www.simplefoc.com/example_projects> |
| 社区论坛 | <https://community.simplefoc.com/> |
| Discord | <https://discord.gg/kWBwuzY32n> |
| 中文生态（DengFOC） | 官网 <http://dengfoc.com/>，硬件 <https://github.com/ToanTech/Deng-s-foc-controller> |
| JOSS 论文 | 见官方文档 Citing SimpleFOC 页 |
| B 站教程 | 搜索 "SimpleFOC"，有大量中文入门与实战视频 |

**学习路径建议**：

1. 读官网首页 + 安装库（10 分钟）；
2. 跑通开环示例（`examples/open_loop`）；
3. 加传感器跑位置闭环（`examples/motion_control/position_control`）；
4. 用 Commander / Studio 调 PID；
5. 按需深入：电流采样、多电机、`custom` 控制模式、SimpleFOCDrivers 扩展；
6. 想找参考项目，从第 10 章按场景挑选一个动手复现。

---

*本文基于 SimpleFOClibrary v2.4.0 官方文档整理，API 可能随版本变化，以官方文档为准。*

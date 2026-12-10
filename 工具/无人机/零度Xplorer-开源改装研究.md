# 零度 Xplorer V 开源改装研究

> 整理日期：2026-12-01
> 结论先行：**原装云台和飞控都没有现成开源固件可刷**；可行路线是"保留机身/电机/机械件，更换控制板"。

---

## 一、背景与公司现状

零度智控（ZEROTECH / XIRO），Xplorer 系列约 2015 年发布。**公司经历：巅峰 → 破产重整 → 名存实亡**：

| 时间 | 事件 |
|---|---|
| 2007/2009 | 零度智控（北京）成立，深圳零度智能飞行器有限公司（Xplorer 生产运营主体）2015 年成立 |
| 2014–2016 | 巅峰期：Xplorer 系列发布，是大疆之外国内民用无人机主要玩家之一，供应商曾以同时供货大疆和零度为荣 |
| 2021-04 | 零度智控（北京）申请**破产重整**，北京一中院受理；经审计总资产仅 4627 万元，所有者权益 **-2.53 亿元**，严重资不抵债 |
| 2021-12 | 法院批准重整计划：重整投资人信达海胜（深圳）基金以约 4010 万元偿债，零度智控法人主体存续、核心研发团队留用 |
| 2022 至今 | 工商状态仍为"在营（开业）"，但参保人数仅个位数，"ZERO TECH"商标 2025-09-27 到期终止，消费级无人机业务彻底退出 |

**结论：法律意义上公司还"活着"（重整后存续），但消费级无人机业务早已死亡**——Xplorer/DOBBY 的官网服务、固件更新、售后全部停止，不会有任何官方支持。手上这台 Xplorer V 只能按"无官方支持的孤儿设备"对待，这也是走开源改装路线的根本原因。

| 型号 | 云台 | 说明 |
|---|---|---|
| Xplorer V | 3 轴无刷云台 + 一体相机（1080p） | 本文档研究对象，改装价值最高 |
| Xplorer G | 2 轴云台，挂 GoPro | 同样可换 STorM32 板 |
| DOBBY | 口袋机，结构紧凑 | 基本没有改装空间，不建议折腾 |

Xplorer V 的优势：机身结构扎实、电机/电调素质不错、二手便宜（两三百元）；作为开源平台"练手壳"性价比很高。

---

## 二、云台：没有现成开源固件可刷

### 原因

- 开源云台固件（STorM32、Martinez/BruGi、EvvGC）都与**硬件引脚布局强绑定**：电机驱动接法、IMU 型号与接口（I2C/SPI）、PWM 输出、SWD 烧录口全部写死在固件板级配置里
- Xplorer V 云台板是零度私有设计，MCU/驱动/IMU 布局与上述开源项目完全对不上，强刷只会变砖
- 官方从未开放固件源码或硬件资料，社区也无移植先例（大疆部分云台有人逆向过协议，零度没有）

### 可行路线：换控制板，保留机械 + 电机

RCGroups 和国内论坛的经典玩法：

1. 拆掉原装云台控制板，保留机械结构、三个无刷电机、减震球
2. 购买 **STorM32 BGC v1.3x 兼容板**（淘宝搜"storm32 云台板"，几十元），或用开源 PCB 自行打板
3. 电机三线接 M0/M1/M2，另装 MPU6050 IMU 小板
4. 刷 STorM32 固件，用官方 GUI 调 PID

改装收益：

- 可接 ArduPilot/PX4 飞控（MAVLink/串口协议，[ArduPilot 官方配置文档](https://ardupilot.org/rover/docs/common-storm32-gimbal.html)）
- 可脱离无人机独立使用，或换装其他相机（需重新调平衡）

注意：STorM32 硬件开源、固件免费提供 hex、GUI 开源；调参旧固件建议用 v0.90 GUI（新版兼容性有坑）。

---

## 三、飞控：没有开源固件，GitHub 现状

GitHub 上 Xplorer 相关仓库仅 3 个，**全部不是飞控固件**：

| 仓库 | 内容 |
|---|---|
| [LarryBoyG/Xplorer-Open-Platform](https://github.com/LarryBoyG/Xplorer-Open-Platform) | 通信协议研究 + 开发工具 |
| [LarryBoyG/xplorer-android-app](https://github.com/LarryBoyG/xplorer-android-app) | 开源 Android App，替代官方 App（协议层逆向） |
| [adamu77/Xiro-Xplorer-Payload-Release](https://github.com/adamu77/Xiro-Xplorer-Payload-Release) | Arduino 舵机投放机构小工具 |

### 刷不了的原因

- 飞控是零度自研私有方案：MCU、传感器布局、电调协议、私有 Wi-Fi 数传全部非标
- Betaflight/INAV/ArduPilot/PX4 按飞控板型号出固件，没有 Xplorer 的 target，也无人为其移植
- 厂商已退出消费机市场，官方资料彻底断供

### 可行路线：换飞控板（"留壳换脑"）

1. 拆原飞控，装开源飞控（Matek H743 / Pixhawk 4 / Cube 类，机内空间足够）
2. 电调信号线重接到新飞控 MAIN OUT（需先确认 Xplorer 电调协议；常见为 PWM，可通用）
3. **遥控必须换**：原机 Wi-Fi 遥控器 + 私有 2.4G 无法复用，需配 ELRS/FRSKY 接收机
4. GPS/罗盘换成普通 M8N/M10 模块
5. 刷 **ArduPilot Copter**（四轴最稳、教程最多），完成整机开源化
6. 云台按第二章换 STorM32 板，MAVLink 接新飞控——**整套即为全开源平台**

### 失效功能（换脑代价）

视觉定位、一键环绕/跟随、官方 App 图传，全部失效。

---

## 四、成本与建议

| 项目 | 费用估算 |
|---|---|
| STorM32 云台板 + IMU | ~50 元 |
| 开源飞控（Matek H743 级） | ~300 元 |
| ELRS 接收机 + GPS 模块 | ~100 元 |
| **合计** | **约 450~500 元 + 调试时间** |

- **适合**：想学 ArduPilot/开源云台、要一个便宜的开源平台练手壳
- **不适合**：只想让原机"飞得更好"——零度原厂固件虽然老旧但整体匹配良好，折腾成本高于直接买新机

---

## 五、相关开源项目索引

| 项目 | 地址 | 用途 |
|---|---|---|
| STorM32 BGC | [github.com/olliw42/storm32bgc](https://github.com/olliw42/storm32bgc) | 云台控制板（硬件+固件+GUI），wiki：[olliw.eu](http://www.olliw.eu/storm32bgc-wiki/) |
| ArduPilot | [github.com/ArduPilot/ardupilot](https://github.com/ArduPilot/ardupilot) | 换脑后的飞控固件 |
| STorM32 云台 ArduPilot 配置 | [ardupilot.org 文档](https://ardupilot.org/rover/docs/common-storm32-gimbal.html) | MAVLink 对接参数 |
| SimpleFOC | [github.com/SimpleFOC/SimpleFOClibrary](https://github.com/SimpleFOC/SimpleFOClibrary) | 云台电机自研算法路线 |
| rainluacgq/3Axis_gimbal | [github.com/rainluacgq/3Axis_gimbal](https://github.com/rainluacgq/3Axis_gimbal) | 中文 STorM32 三轴云台 + Qt 上位机（波形显示） |
| Martinez/BruGi | GitHub 搜 "BruGi" | SimpleBGC 开源克隆，低硬件门槛路线 |

---

## 六、合规与法律风险

> 一般性分析，不构成法律意见。

| 场景 | 风险 | 说明 |
|---|---|---|
| 拆机、换控制板、刷开源固件，个人自用 | ≈0 | 硬件为个人财产；"替换式改装"不提取、不修改原厂代码，不触及任何知识产权 |
| 逆向通信协议做研究 | 低 | 学习研究目的的逆向普遍存在；**不要分发提取的原厂固件 bin**（软件著作权在重整中已转给投资人，权利仍在） |
| 发布自己写的代码/分析 | 低 | 别把原厂代码或固件打包进仓库即可 |
| 改装做生意、卖刷机/复刻整机 | 中高 | 涉及原固件分发、专利、商业经营，性质完全不同 |

**真正要注意的是飞行法规**（《无人驾驶航空器飞行管理暂行条例》，2024-01-01 施行）：

- 实名登记：整机远超 250g，需在 UOM 平台登记
- 空域：适飞空域真高 120m 以下，管制空域需申请
- 刷 ArduPilot 后原厂电子围栏/限高/禁飞区保护**全部失效**，约束从"厂家兜底"变为"自行负责"——这是比版权更实际的风险点

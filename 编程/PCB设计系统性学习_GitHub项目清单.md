# PCB 设计系统性学习：GitHub 项目清单

整理日期：2026-12-11

用途：按“EDA 工具 → 设计流程 → 封装/库 → 制造/BOM → 仿真与审查 → 项目实战 → 源码阅读”组织一条可执行的 PCB 学习路径。

> 星数为 2026-12-11 查询值，只作参考。PCB 设计不是“会画线”就行，核心是原理图正确、封装匹配、布局合理、DFM 可制造。

---

## 0. 快速选择

| 你的情况 | 建议 |
|---|---|
| 零基础，想系统学 PCB | **KiCad + keyboard-pcb-guide** |
| 想要更简单的 EDA | **LibrePCB** |
| 想要现代 C++ 实现 | **Horizon EDA** |
| 想做面包板/教学图 | **Fritzing** |
| 想用代码画电路 | **tscircuit / SKiDL** |
| 想用 AI 辅助 | **KiCAD MCP Server / kicad-happy / copperhead** |
| 想自动布线 | **Freerouting / OrthoRoute** |
| 想快速打样 | **kicad-jlcpcb-tools / Fabrication-Toolkit** |
| 想拼板 | **KiKit** |
| 想看新项目 | **PCBCraft（2026 年新项目）** |
| 想读源码 | **KiCad source mirror / LibrePCB / Horizon** |

如果只选一条主线：

```text
KiCad
   ↓
原理图 + 符号/封装
   ↓
两层板布局/布线/DRC
   ↓
Gerber/BOM/CPL + 打样
   ↓
四层板 + 电源/地/高速
   ↓
仿真 + 审查 + 拼板 + 测试
```

---

## 1. 主流开源 EDA

| 项目 | 星数 | 许可 | 定位 | 适合谁 |
|---|---:|---|---|---|
| [KiCad/kicad-source-mirror](https://github.com/KiCad/kicad-source-mirror) | 3.3k | GPL-3.0 | 最主流的开源 EDA，原理图、PCB、3D、仿真、CLI 全流程 | 首选主线；官方开发在 GitLab，这是 GitHub 镜像 |
| [LibrePCB/LibrePCB](https://github.com/LibrePCB/LibrePCB) | 3.1k | GPL-3.0 | 一体化 EDA，库管理比 KiCad 更集中，界面直观 | 想避开 KiCad 库管理复杂度的人 |
| [horizon-eda/horizon](https://github.com/horizon-eda/horizon) | 1.3k | GPL-3.0 | 现代 C++ 写的 EDA，集成原理图/PCB/库，规则驱动 DRC，复用 KiCad 交互式布线器 | 想看现代 EDA 架构、喜欢一体化工作流的人 |
| [fritzing/fritzing-app](https://github.com/fritzing/fritzing-app) | 4.9k | 见仓库 | 面包板视图、教学和创客风格 | 入门演示、Arduino 教学；不适合高速/量产 |
| [tscircuit/tscircuit](https://github.com/tscircuit/tscircuit) | 3.2k | MIT | 用 TypeScript/React 写真实电路和 PCB，代码化设计 | 喜欢代码优先、自动化和版本管理的人 |
| [tangency-labs/pcbcraft](https://github.com/tangency-labs/pcbcraft) | 297 | Apache-2.0 | 2026 年新项目，Rust，桌面+浏览器，原理图和 PCB，AI agent 在同一编辑器 | 关注新方向、愿意接受早期项目的人；不建议作为唯一生产工具 |

### 建议

- **第一套工具用 KiCad**。教程、库、插件、打样流程最完整。
- **LibrePCB** 可以作为第二套工具，体验不同的库管理方式。
- **Horizon EDA** 更适合有 C++ 基础、想看 EDA 内部结构的人。
- **Fritzing** 只适合入门演示，不要用它做正式板。
- **PCBCraft** 很新，适合关注和试验，生产项目先以 KiCad 为准。

---

## 2. PCB 设计流程

| 阶段 | 要做的事 | 常见坑 |
|---|---|---|
| 1. 需求与选型 | 确定电源、接口、芯片、板框、层数、成本 | 芯片买不到、封装不匹配、供电不够 |
| 2. 原理图 | 画连接、网络标签、电源标志、去耦电容 | 网络名冲突、电源没接、ERC 警告忽略 |
| 3. 符号与封装 | 确认引脚编号、焊盘尺寸、极性、3D 模型 | 符号和封装引脚号不一致、二极管极性反 |
| 4. 布局 | 先放连接器、电源、晶振、敏感信号，再放小器件 | 连接器太靠边、晶振太远、散热不够 |
| 5. 布线 | 先电源和地，再关键信号，最后普通信号 | 回流路径断裂、线宽不够、过孔太少 |
| 6. 检查 | ERC、DRC、未连接、丝印、装配图 | DRC 0 错误不等于能工作 |
| 7. 制造文件 | Gerber、钻孔、BOM、CPL/坐标、拼板 | 层选错、钻孔文件缺失、极性/方向错 |
| 8. 打样与测试 | 下单、焊接、上电、测电压、测信号 | 首次上电不串限流、短路烧板 |

### 基础验收标准

- [ ] 能独立完成原理图、ERC
- [ ] 能自己建符号和封装
- [ ] 能完成两层板布局和布线
- [ ] 能处理电源、地、去耦、晶振、USB
- [ ] 能导出 Gerber、钻孔、BOM、CPL
- [ ] 能完成一次打样、焊接和上电测试
- [ ] 能解释线宽、间距、过孔、阻抗的基本取舍

---

## 3. 教程与学习资源

| 仓库 | 星数 | 类型 | 说明 |
|---|---:|---|---|
| [ruiqimao/keyboard-pcb-guide](https://github.com/ruiqimao/keyboard-pcb-guide) | 5.0k | 教程 | 用 KiCad 从零设计键盘 PCB，步骤完整，适合第一个正式项目 |
| [MalphasWats/hawk](https://github.com/MalphasWats/hawk) | 486 | 教程 | 用 KiCad 设计 ARM 开发板的教程，覆盖 MCU、USB、电源 |
| [kitspace/awesome-electronics](https://github.com/kitspace/awesome-electronics) | 8.4k | 索引 | 电子工程资源大全，含 PCB、EDA、元器件、制造 |
| [joanbono/awesome-kicad](https://github.com/joanbono/awesome-kicad) | 670 | 索引 | KiCad 插件、工具、库、教程合集 |
| [devbisme/kicad-3rd-party-tools](https://github.com/devbisme/kicad-3rd-party-tools) | 854 | 索引 | 第三方 KiCad 工具列表，适合找插件 |
| [KiCad 官方文档](https://docs.kicad.org/) | — | 官方文档 | 最权威的入门和操作说明；先看 Getting Started |

### 推荐顺序

1. 读 KiCad 官方 Getting Started
2. 跟 `keyboard-pcb-guide` 做一块键盘 PCB
3. 自己改一块 LED/按键/传感器小板
4. 再做一块带 MCU、USB、电源的板
5. 最后进入四层板和高速信号

---

## 4. 封装、库与元器件

| 仓库 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [uPesy/easyeda2kicad.py](https://github.com/uPesy/easyeda2kicad.py) | 1.8k | AGPL-3.0 | 把 LCSC/EasyEDA 元件转成 KiCad 符号和封装，适合用嘉立创元件 |
| [devbisme/skidl](https://github.com/devbisme/skidl) | 1.8k | MIT | 用 Python 描述电路连接，自动生成网表，适合代码化原理图 |
| [Digi-Key/digikey-kicad-library](https://github.com/Digi-Key/digikey-kicad-library) | 2.0k | 见仓库 | Digi-Key 的 KiCad 元件库 |
| [espressif/kicad-libraries](https://github.com/espressif/kicad-libraries) | 1.5k | 见仓库 | ESP32/ESP8266 模组和开发板的 KiCad 库 |
| [sparkfun/SparkFun-KiCad-Libraries](https://github.com/sparkfun/SparkFun-KiCad-Libraries) | 740 | 见仓库 | SparkFun 的 KiCad 库，适合找现成模块封装 |
| [KiCad/kicad-symbols](https://github.com/KiCad/kicad-symbols) | 773 | 见仓库 | 官方符号库的 GitHub 镜像，版本较旧；实际以安装包/GitLab 为准 |

### 建库原则

- 符号引脚号必须和封装焊盘号一致。
- 自己建封装时，以数据手册的推荐焊盘图为准，不要凭感觉画。
- 极性器件（二极管、电解电容、LED、连接器）一定要在丝印和装配图上标清楚。
- 第一次用的封装，先打一块测试板，不要直接上正式板。
- 从 EasyEDA/LCSC 转库后，必须人工核对引脚和焊盘。

---

## 5. 布线、自动布线与拼板

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [freerouting/freerouting](https://github.com/freerouting/freerouting) | 2.4k | GPL-3.0 | 老牌 PCB 自动布线器，支持 KiCad 导出 DSN |
| [bbenchoff/OrthoRoute](https://github.com/bbenchoff/OrthoRoute) | 439 | MIT | GPU 加速的 KiCad 自动布线器，偏研究/实验 |
| [drandyhaas/KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools) | 953 | MIT | KiCad 布线和布局辅助工具，Python/Rust |
| [yaqwsx/KiKit](https://github.com/yaqwsx/KiKit) | 2.1k | MIT | KiCad 拼板、制造准备、面板化自动化 |

### 自动布线的正确用法

- 自动布线适合练习、验证连通性，不适合直接量产。
- 电源、地、晶振、USB、差分对、模拟信号要手动布。
- 自动布线后必须逐段检查线宽、间距、回流路径和过孔。
- 拼板前先确认板厂的最小尺寸、工艺边、V-Cut/邮票孔要求。

---

## 6. 制造、BOM 与装配

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [openscopeproject/InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) | 4.7k | MIT | 生成交互式 HTML BOM，焊接时高亮元件位置 |
| [Bouni/kicad-jlcpcb-tools](https://github.com/Bouni/kicad-jlcpcb-tools) | 2.2k | MIT | 生成 JLCPCB 的 BOM/CPL，分配 LCSC 料号 |
| [bennymeg/Fabrication-Toolkit](https://github.com/bennymeg/Fabrication-Toolkit) | 717 | Apache-2.0 | 嘉立创 PCB 制造插件，生成 Gerber/BOM/坐标 |
| [jaseg/gerbolyze](https://github.com/jaseg/gerbolyze) | 422 | AGPL-3.0 | 把 SVG 叠加到 Gerber/Excellon，做丝印、阻焊、艺术图案 |
| [curtacircuitos/pcb-tools](https://github.com/curtacircuitos/pcb-tools) | 311 | Apache-2.0 | Python 读写 Gerber/Excellon，做自动化检查 |

### 出板前检查清单

- [ ] ERC 0 错误
- [ ] DRC 0 错误
- [ ] 所有网络已连接，没有悬空引脚
- [ ] 封装与实物一致，极性正确
- [ ] 板框、安装孔、连接器位置正确
- [ ] 丝印不压焊盘，位号清晰
- [ ] Gerber 层完整，钻孔文件正确
- [ ] BOM 料号、封装、数量正确
- [ ] CPL 坐标和旋转角度正确
- [ ] 拼板/工艺边符合板厂要求

---

## 7. 仿真、审查与 AI 辅助

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [arwidcool/BetterSPICE](https://github.com/arwidcool/BetterSPICE) | 630 | 见仓库 | 边画边仿真的电路模拟器，导线实时显示电压/电流，适合验证电源、滤波、放大电路 |
| [aklofas/kicad-happy](https://github.com/aklofas/kicad-happy) | 2.0k | MIT | KiCad 项目的 AI 设计审查：解析原理图/PCB/Gerber，查电源树、网络和常见错误 |
| [mixelpixx/KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) | 3.9k | MIT | 让 LLM 通过 MCP 操作 KiCad，支持原理图、布局、检查等 |
| [zhoushoujianwork/easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent) | 1.5k | 见仓库 | 嘉立创 EDA 专业版的 AI 自动化，支持 CLI/Agent Skill/MCP |
| [copperheadhq/copperhead](https://github.com/copperheadhq/copperhead) | 775 | Apache-2.0 | “电路板界的 Cursor”，从 prompt 设计、文档、验证 PCB，直接改 KiCad 仓库；早期 |
| [salitronic/eda-agent](https://github.com/salitronic/eda-agent) | 470 | Apache-2.0 | MCP server，让 AI 驱动 Altium Designer，也支持 KiCad/EasyEDA |

### 使用 AI 的边界

- AI 可以帮你查网络、生成初稿、解释 datasheet、写检查脚本。
- AI 不能替你确认封装、引脚、极性、电源余量、EMC 和安规。
- AI 生成的原理图必须人工逐网核对，AI 生成的封装必须按数据手册复核。
- 第一次打样不要完全交给 AI；先做小测试板。

---

## 8. 项目实战：从简单到复杂

| 项目 | 难度 | 练什么 |
|---|---|---|
| LED 闪烁板 | 入门 | 原理图、封装、板框、两层布线、Gerber |
| USB-UART 转换板 | 入门到中 | USB、稳压、ESD、连接器、差分对基础 |
| 键盘 PCB | 中 | 矩阵、二极管、USB、按键封装、`keyboard-pcb-guide` |
| ESP32/STM32 传感器板 | 中 | MCU、电源、晶振、去耦、I2C/SPI、天线净空 |
| 电源模块（Buck/Boost） | 中高 | 开关电源布局、地平面、反馈、热设计 |
| 电机驱动板 | 高 | 大电流、散热、续流、隔离、保护 |
| 四层 MCU 板 | 高 | 叠层、阻抗、差分、过孔、回流路径 |
| 高速/RF 板 | 很高 | 阻抗控制、匹配、屏蔽、EMC、测试 |

### 推荐实战顺序

1. LED 闪烁板：确认工具链和打样流程
2. USB-UART：练 USB、稳压、ESD
3. 键盘 PCB：跟教程完整做一遍
4. ESP32/STM32 传感器板：练 MCU 和电源
5. 电源模块：练布局和热设计
6. 四层板：练叠层、阻抗、回流
7. 高速/RF：最后再碰

每块板都要保留：

- 原理图 PDF
- Gerber/钻孔文件
- BOM/CPL
- 装配图/丝印图
- 测试记录和问题清单

---

## 9. 源码阅读：进阶阶段

| 仓库 | 看什么 | 建议 |
|---|---|---|
| [KiCad/kicad-source-mirror](https://github.com/KiCad/kicad-source-mirror) | 原理图/PCB 数据模型、DRC、交互式布线器、文件格式 | 先看 `pcbnew` 相关模块和插件 API，不要从 GUI 入口硬啃 |
| [LibrePCB/LibrePCB](https://github.com/LibrePCB/LibrePCB) | 库管理、项目结构、原理图/PCB 编辑器 | 代码结构比 KiCad 小，适合第一个 EDA 源码 |
| [horizon-eda/horizon](https://github.com/horizon-eda/horizon) | 现代 C++、规则驱动 DRC、集成编辑器 | 想看干净架构时读 |
| [tangency-labs/pcbcraft](https://github.com/tangency-labs/pcbcraft) | Rust、浏览器/桌面、AI agent 集成 | 新项目，适合看 Rust + Web 架构，不要当成熟参考 |
| [yaqwsx/KiKit](https://github.com/yaqwsx/KiKit) | KiCad 文件操作、拼板算法、CLI | 想写 KiCad 自动化脚本时读 |
| [openscopeproject/InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) | KiCad 插件、BOM 解析、HTML 可视化 | 适合写第一个 KiCad 插件 |

读源码不要从头读到尾。选一个功能，例如：

- KiCad 如何表示一个 footprint
- DRC 如何检查间距
- KiKit 如何拼板
- InteractiveHtmlBom 如何解析位号和坐标

读完写笔记，最好再提一个 issue 或 PR。

---

## 10. 一条 12 周路线

| 周次 | 任务 | 产出 |
|---|---|---|
| 第 1 周 | 装 KiCad，读官方 Getting Started，画 LED 电路 | 原理图 + ERC 通过 |
| 第 2 周 | 建符号/封装，画板框，两层布局布线 | 第一块 LED 板 Gerber |
| 第 3 周 | BOM/CPL、下单、焊接、上电测试 | 一块能工作的板 |
| 第 4 周 | 跟 `keyboard-pcb-guide` 做键盘 PCB | 键盘原理图 + PCB |
| 第 5 周 | USB-UART 或 ESP32 传感器板 | 带 USB/稳压/MCU 的板 |
| 第 6 周 | 电源、地、去耦、晶振、ESD 布局 | 布局评审记录 |
| 第 7 周 | 四层板叠层、阻抗、差分对基础 | 四层板练习 |
| 第 8 周 | BetterSPICE 仿真电源/滤波电路 | 仿真报告 |
| 第 9 周 | kicad-happy / KiCAD MCP 做设计审查 | 审查问题清单 |
| 第 10 周 | KiKit 拼板 + JLC 制造插件 | 拼板 Gerber/BOM/CPL |
| 第 11 周 | 打样、焊接、上电、测试、改版 | 测试报告 + 改版记录 |
| 第 12 周 | 读 LibrePCB 或 KiCad 的一个子系统 | 源码笔记 + 插件/脚本 |

---

## 11. 学习原则与避坑

- 先学原理图和封装，再学布线。原理图错，板画得再漂亮也没用。
- 封装必须按数据手册核对，尤其是连接器、二极管、电解电容、QFN/BGA。
- 第一次打样一定做小板，不要直接做整机主板。
- 自动布线只能辅助，电源、地、晶振、USB、差分对必须手动。
- DRC 0 错误不代表板能工作；还要检查回流路径、电源余量、热设计和装配。
- 不要忽略 ERC 的“未连接”和“电源未驱动”警告。
- 首次上电用限流电源，先测电压，再插 MCU/模组。
- 旧项目注意年代：Fritzing、旧库、旧教程可能停留在 KiCad 5/6；以当前 KiCad 版本为准。
- 开源 EDA 的许可证各不相同：KiCad/LibrePCB/Horizon 是 GPL，PCBCraft 是 Apache-2.0，tscircuit 是 MIT；商用前确认合规。
- AI 工具可以加速，但不能替代人工核对封装、引脚、极性和电源。

---

## 12. 最后验收

学完这条路线，目标不是“看过多少 PCB 教程”，而是拥有自己的完整设计：

- [ ] 能独立完成原理图、ERC、符号和封装
- [ ] 能完成两层板和至少一次四层板练习
- [ ] 能处理电源、地、去耦、晶振、USB、ESD
- [ ] 能导出 Gerber、钻孔、BOM、CPL
- [ ] 能完成打样、焊接、上电和测试
- [ ] 能做一次设计审查和改版
- [ ] 能写一个 KiCad 插件或自动化脚本
- [ ] 至少读过并记录过一个 EDA 项目的子系统

这比收藏一堆 PCB 视频更接近真正的系统学习。

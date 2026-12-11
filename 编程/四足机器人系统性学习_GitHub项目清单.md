# 四足机器人系统性学习：GitHub 项目清单

整理日期：2026-12-11

用途：按“理论 → 仿真 → 经典控制 → 强化学习 → Sim2Real → 整机/感知”组织一条可执行的四足机器人学习路径。

> 星数为 2026-12-11 查询值，只作参考。四足机器人不是“调一个 RL 策略”就结束，机械、执行器、状态估计、控制、感知和安全缺一不可。

---

## 0. 快速选择

| 你的情况 | 建议 |
|---|---|
| 零基础，想低成本做一台 | **Sesame / OpenCat** |
| 想 3D 打印 + ROS | **SpotMicro + 中文攻略** |
| 想学四足控制器 | **CHAMP** |
| 想学 MIT Cheetah | **Cheetah-Software** |
| 想学 MPC / WBC | **legged_control / Quadruped-PyMPC** |
| 想做强化学习 | **IsaacLab / legged_gym / unitree_rl_gym** |
| 想做 Sim2Real | **rl_sar / PACE / quadruped_ros2_control** |
| 想用 Unitree Go2 | **unitree_sdk2 / unitree_ros2 / unitree_mujoco** |
| 想做感知导航 | **elevation_mapping / FAST_LIO / Nav2** |
| 想先看全景 | **Awesome_Quadrupedal_Robots** |
| 想看 2026 新项目 | **mjlab / Orion / BotBrain / 菠萝狗 5 AI** |

如果只选一条主线：

```text
运动学 / 动力学 / 接触基础
        ↓
MuJoCo + URDF：先让机器人站住
        ↓
腿逆解 + Trot 步态 + VMC
        ↓
MPC / WBC 或 RL（二选一深入）
        ↓
Sim2Real：执行器辨识 + 状态估计 + 安全
        ↓
感知 / 导航 / 整机测试
```

**不要从强化学习开始。** 先用经典方法让机器人在仿真里站住、走稳，再上 RL，否则很难判断问题出在策略、模型还是硬件。

---

## 1. 先建立技术栈地图

### 1.1 四足机器人由哪些层组成

| 层级 | 关键问题 | 代表项目 |
|---|---|---|
| 机械与执行器 | 12 个关节、3 自由度/腿、QDD/舵机、减速器、足端 | ODRI、moteus、ODrive |
| 嵌入式与通信 | MCU、IMU、CAN/EtherCAT、1 kHz 控制周期 | master-board、Unitree Actuator SDK |
| 运动学 | 正解/逆解、雅可比、机身位姿、足端轨迹 | SpotMicro、CHAMP |
| 步态 | Trot/Pace/Bound/Walk、相位、支撑相/摆动相 | CHAMP、OpenQuadruped |
| 动力学与控制 | 单刚体模型、MPC、WBC、VMC、PD | Cheetah-Software、legged_control、PyMPC |
| 状态估计 | IMU 姿态、腿式里程计、接触检测、漂移 | Cheetah-Software、legged_control |
| 学习控制 | PPO、教师-学生、域随机化、Sim2Real | legged_gym、rsl_rl、IsaacLab、rl_sar |
| 感知与导航 | 高程图、LiDAR、视觉 SLAM、路径规划 | elevation_mapping、FAST_LIO、Nav2 |
| 工程工具 | ROS2、ros2_control、MuJoCo、IsaacLab | ros2_control、MuJoCo |

### 1.2 推荐学习顺序

1. **数学与编程**：线性代数、刚体运动、Python/C++、Linux、ROS2 基础。
2. **运动学**：单腿正解/逆解、雅可比、机身位姿控制。
3. **仿真**：URDF/MJCF、MuJoCo、让机器人站立和抬腿。
4. **步态**：Trot 步态、相位、足端轨迹、机身稳定。
5. **经典控制**：PD、VMC、MPC、WBC、状态估计。
6. **强化学习**：PPO、奖励设计、域随机化、Sim2Real。
7. **感知导航**：高程图、LiDAR/视觉、Nav2。
8. **硬件**：执行器、IMU、电源、通信、安全。

### 1.3 理论底座

这些不是 GitHub 项目，但值得配合看：

| 资源 | 用途 |
|---|---|
| [Underactuated Robotics](https://underactuated.mit.edu/) | MIT 免费课程/教材，讲欠驱动机器人、接触、MPC、腿足运动 |
| [Legged Robots that Balance](https://mitpress.mit.edu/9780262680424/legged-robots-that-balance/) | Marc Raibert 的腿足机器人经典 |
| [Rigid Body Dynamics Algorithms](https://link.springer.com/book/10.1007/978-1-4899-7560-7) | Featherstone 刚体动力学，进阶必读 |
| [Reinforcement Learning: An Introduction](http://incompleteideas.net/book/the-book.html) | Sutton & Barto，RL 基础 |

不要一开始啃完再动手。先看运动学和 MuJoCo，遇到问题再回头补理论。

---

## 2. 开源整机与套件

| 项目 | 星数 | 许可 | 类型 | 特点 / 适合谁 |
|---|---:|---|---|---|
| [PetoiCamp/OpenCat-Quadruped-Robot](https://github.com/PetoiCamp/OpenCat-Quadruped-Robot) | 5.6k | MIT | 小型套件/固件 | 小型机器狗，STEM 和创客友好，Arduino/C++；不是高性能研究平台 |
| [dorianborian/sesame-robot](https://github.com/dorianborian/sesame-robot) | 5.3k | Apache-2.0 | 低成本整机 | ESP32、3D 打印、约 50–60 美元硬件，适合第一次做会走的四足 |
| [Nate711/StanfordDoggoProject](https://github.com/Nate711/StanfordDoggoProject) | 2.6k | MIT | 研究整机 | Stanford Doggo，能跳、翻、trot；项目已 EOL，后续看 Pupper v3 |
| [mike4192/spotMicro](https://github.com/mike4192/spotMicro) | 2.2k | MIT | 3D 打印整机 | SpotMicro，ROS + C++/Python，含运动、SLAM；代码基于较老 ROS Kinetic，但结构清晰 |
| [stanfordroboticsclub/StanfordQuadruped](https://github.com/stanfordroboticsclub/StanfordQuadruped) | 1.8k | MIT | 研究整机 | Stanford Pupper/Woofer，树莓派平台；v1 已 EOL，Pupper v3 在推进 |
| [ToanTech/py-apple-quadruped-robot](https://github.com/ToanTech/py-apple-quadruped-robot) | 1.4k | GPL-3.0 | 中文整机 | 菠萝狗，低成本大型全套软硬件，运动学 + 步态 + VMC；中文资料完整 |
| [OpenQuadruped/spot_mini_mini](https://github.com/OpenQuadruped/spot_mini_mini) | 957 | MIT | 研究平台 | PyBullet/Gym、域随机化、Sim2Real；2020 年后停止开发，适合读思路 |
| [mangdangroboticsclub/mini-pupper-ros](https://github.com/mangdangroboticsclub/mini-pupper-ros) | 199 | Apache-2.0 | 套件/ROS2 | Mini Pupper 的 ROS 1/2 支持，ROS2 Humble、导航、视觉；有整机套件 |
| [michaelkubina/SpotMicroESP32](https://github.com/michaelkubina/SpotMicroESP32) | 438 | GPL-3.0 | 3D 打印整机 | ESP32 低层控制、免支撑打印；项目仍是 WIP，软件部分不完整 |
| [MiRoboticsLab/cyberdog_ros2](https://github.com/MiRoboticsLab/cyberdog_ros2) | 738 | Apache-2.0 | 商用平台 | 小米 CyberDog 的 ROS2 功能包，中文文档多；硬件是商用产品，不是全开源硬件 |

### 怎么选

- **只想先做一台会走的小四足**：Sesame 或 OpenCat。
- **想学 3D 打印 + ROS + 逆解**：SpotMicro，配合中文攻略。
- **想学控制器而不是造整机**：CHAMP + 现成 URDF。
- **想做研究/RL**：优先仿真 + Unitree Go2 或自建 QDD 平台。
- **想学硬件**：ODRI 的执行器/主控资料 + moteus/ODrive。

---

## 3. 控制与运动规划

| 项目 | 星数 | 许可 | 看什么 | 难度 |
|---|---:|---|---|---|
| [mit-biomimetics/Cheetah-Software](https://github.com/mit-biomimetics/Cheetah-Software) | 3.3k | MIT | MIT Cheetah 3 / Mini Cheetah 的机器人代码、仿真、状态机、控制器 | 高 |
| [chvmp/champ](https://github.com/chvmp/champ) | 2.3k | BSD-3-Clause | 分层四足控制器、ROS、Gazebo、URDF 配置、setup assistant | 中 |
| [qiayuanl/legged_control](https://github.com/qiayuanl/legged_control) | 1.9k | BSD-3-Clause | NMPC、WBC、状态估计、Sim2Real，基于 OCS2 + ros-controls | 高 |
| [iit-DLSLab/Quadruped-PyMPC](https://github.com/iit-DLSLab/Quadruped-PyMPC) | 543 | BSD-3-Clause | 单刚体模型 MPC，Python，acados/JAX，支持 MuJoCo 和实机 | 中高 |
| [silvery107/rl-mpc-locomotion](https://github.com/silvery107/rl-mpc-locomotion) | 1.0k | MIT | 用深度 RL 辅助 MPC 的四足运动控制 | 高 |
| [LeCAR-Lab/dial-mpc](https://github.com/LeCAR-Lab/dial-mpc) | 1.0k | Apache-2.0 | 全阶采样 MPC、torque-level 控制，研究前沿 | 很高 |
| [ethz-adrl/towr](https://github.com/ethz-adrl/towr) | 1.1k | BSD-3-Clause | 腿足机器人轨迹优化，Eigen/C++；项目较老但经典 | 高 |
| [legubiao/quadruped_ros2_control](https://github.com/legubiao/quadruped_ros2_control) | 589 | Apache-2.0 | ROS2-Control 四足实现，支持 Go2、Gazebo、Isaac Sim、Sim2Real | 中高 |
| [google-deepmind/mujoco_mpc](https://github.com/google-deepmind/mujoco_mpc) | 1.8k | Apache-2.0 | MuJoCo 上的预测控制，通用工具，可做四足 MPC 实验 | 中高 |

### 学习建议

- 先看 **CHAMP**：结构清楚，能把 URDF、步态、ROS 串起来。
- 再看 **SpotMicro**：理解逆解、机身位姿、Trot 和 ROS 节点。
- 然后看 **Cheetah-Software**：理解状态机、状态估计、腿控制器和仿真。
- 最后看 **legged_control / PyMPC**：进入 NMPC、WBC、接触力优化。

不要一上来读 `legged_control` 的 OCS2 部分。先把单腿逆解和 Trot 写出来。

---

## 4. 强化学习与 Sim2Real

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [leggedrobotics/legged_gym](https://github.com/leggedrobotics/legged_gym) | 3.2k | 见仓库 | ETH 的 Isaac Gym 腿足 RL 环境，含执行器网络、摩擦/质量随机化、噪声和推力扰动；已有限更新，建议迁移 IsaacLab |
| [leggedrobotics/rsl_rl](https://github.com/leggedrobotics/rsl_rl) | 3.2k | 见仓库 | ETH 的轻量 RL 库，PPO 等算法，常与 legged_gym 配套 |
| [isaac-sim/IsaacLab](https://github.com/isaac-sim/IsaacLab) | 8.8k | 见仓库 | NVIDIA 统一机器人学习框架，legged_gym 的后续方向 |
| [unitreerobotics/unitree_rl_gym](https://github.com/unitreerobotics/unitree_rl_gym) | 3.7k | BSD-3-Clause | Unitree Go2/H1/G1 的 RL 训练与部署，Isaac Gym/MuJoCo/实机；有中文 README |
| [fan-ziqi/rl_sar](https://github.com/fan-ziqi/rl_sar) | 1.5k | Apache-2.0 | 仿真验证 + 实物部署框架，支持 IsaacGym/IsaacSim、ROS1/2、libtorch/ONNX；有中文文档 |
| [leggedrobotics/pace-sim2real](https://github.com/leggedrobotics/pace-sim2real) | 914 | Apache-2.0 | 系统化 Sim2Real，辨识执行器和关节动力学 |
| [iit-DLSLab/sim2real-robot-identification](https://github.com/iit-DLSLab/sim2real-robot-identification) | 146 | BSD-3-Clause | 四足/机械臂关节标定，方便从 IsaacLab/MuJoCo 迁移到实机 |
| [Argo-Robot/quadrupeds_locomotion](https://github.com/Argo-Robot/quadrupeds_locomotion) | 305 | AGPL-3.0 | 从零讲四足 RL：动作、观测、奖励、训练、Sim2Real |
| [mujocolab/mjlab](https://github.com/mujocolab/mjlab) | 3.5k | Apache-2.0 | 基于 MuJoCo-Warp 的 Isaac Lab API，2025 年新项目，适合新实验 |
| [haozhang04/LeggedSkillDeploy](https://github.com/haozhang04/LeggedSkillDeploy) | 229 | 见仓库 | 腿足 RL 策略部署框架，覆盖双足/四足/轮足；2026 年新项目 |

### 学习建议

1. 先跑通 `legged_gym` 或 `IsaacLab` 的 ANYmal/Go2 例子。
2. 理解 observation、action、reward、termination、domain randomization。
3. 再换成自己的 URDF，先训平地 Trot。
4. 最后做执行器辨识、延迟建模、状态估计和实机部署。

RL 不是魔法。策略在仿真里能走，不代表实机能在水泥地、地毯、斜坡上走。

---

## 5. 仿真与模型

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [google-deepmind/mujoco](https://github.com/google-deepmind/mujoco) | 18.9k | Apache-2.0 | 主流物理仿真，四足入门首选 |
| [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) | 4.5k | 见仓库 | 高质量模型集合，含 Unitree Go1/Go2/A1、ANYmal B/C、Spot、Barkour 等；模型许可各自不同 |
| [isaac-sim/IsaacLab](https://github.com/isaac-sim/IsaacLab) | 8.8k | 见仓库 | GPU 并行仿真 + RL，适合大规模训练 |
| [mujocolab/mjlab](https://github.com/mujocolab/mjlab) | 3.5k | Apache-2.0 | MuJoCo-Warp + Isaac Lab API，2025 年新项目 |
| [unitreerobotics/unitree_mujoco](https://github.com/unitreerobotics/unitree_mujoco) | 1.3k | BSD-3-Clause | Unitree 机器人在 MuJoCo 中的仿真 |
| [bulletphysics/bullet3](https://github.com/bulletphysics/bullet3) | 15.0k | 见仓库 | PyBullet，老牌仿真；CHAMP/spot_mini_mini 等旧项目常用 |
| [google-deepmind/mujoco_mpc](https://github.com/google-deepmind/mujoco_mpc) | 1.8k | Apache-2.0 | MuJoCo 预测控制，适合做 MPC 对比实验 |
| [robot-descriptions/awesome-robot-descriptions](https://github.com/robot-descriptions/awesome-robot-descriptions) | 1.7k | CC0-1.0 | URDF/MJCF 模型索引，找机器人描述文件很方便 |

### 仿真入门顺序

```text
加载现成 Go2/ANYmal 模型
        ↓
固定基座，测试关节方向和限位
        ↓
释放浮动基座，调 PD，让机器人站住
        ↓
单腿抬腿、逆解、足端轨迹
        ↓
Trot 步态、速度指令、转向
        ↓
加扰动、斜坡、粗糙地面
```

不要一上来就训练。先确认模型质量、关节方向、碰撞体、执行器参数和 PD 增益。

---

## 6. 感知、状态估计与导航

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [ANYbotics/elevation_mapping](https://github.com/ANYbotics/elevation_mapping) | 1.9k | BSD-3-Clause | 机器人中心高程图，粗糙地形导航常用 |
| [ANYbotics/grid_map](https://github.com/ANYbotics/grid_map) | 3.3k | BSD-3-Clause | 通用栅格地图库，常与高程图配合 |
| [hku-mars/FAST_LIO](https://github.com/hku-mars/FAST_LIO) | 5.5k | GPL-2.0 | LiDAR-inertial odometry，四足/无人机常用 |
| [NVIDIA-ISAAC-ROS/isaac_ros_visual_slam](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_visual_slam) | 1.5k | Apache-2.0 | NVIDIA 加速的视觉 SLAM/里程计 |
| [realsenseai/realsense-ros](https://github.com/realsenseai/realsense-ros) | 3.5k | Apache-2.0 | RealSense 相机 ROS 驱动 |
| [ros-navigation/navigation2](https://github.com/ros-navigation/navigation2) | 5.2k | 见仓库 | ROS2 导航框架，做 waypoint/自主导航 |
| [ros-controls/ros2_control](https://github.com/ros-controls/ros2_control) | 1.1k | Apache-2.0 | ROS2 硬件接口和控制器管理 |
| [ros-controls/ros2_controllers](https://github.com/ros-controls/ros2_controllers) | 878 | Apache-2.0 | 常用 ROS2 控制器 |

### 建议

- 先把本体走稳，再上感知。本体不稳，高程图和导航只会放大问题。
- 状态估计优先用 IMU + 腿式里程计 + 接触检测，再考虑视觉/LiDAR。
- 高程图适合楼梯、斜坡、碎石；LiDAR 适合室外和弱光；视觉适合纹理丰富环境。
- `FAST_LIO` 是 GPL-2.0，商用前确认许可。

---

## 7. 执行器与电子硬件

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [open-dynamic-robot-initiative/open_robot_actuator_hardware](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware) | 1.5k | BSD-3-Clause | ODRI 的执行器、电子、机械开源资料，含 Solo8/Solo12 |
| [open-dynamic-robot-initiative/master-board](https://github.com/open-dynamic-robot-initiative/master-board) | 140 | BSD-2-Clause | Solo 四足主控板，1 kHz 闭环，SPI/WiFi/Ethernet |
| [mjbots/moteus](https://github.com/mjbots/moteus) | 1.4k | Apache-2.0 | 无刷伺服执行器，含固件和 PCB；高功率电子，注意安全 |
| [odriverobotics/ODrive](https://github.com/odriverobotics/ODrive) | 3.9k | MIT | 高性能电机控制，适合自制关节 |
| [unitreerobotics/unitree_actuator_sdk](https://github.com/unitreerobotics/unitree_actuator_sdk) | 151 | BSD-3-Clause | Unitree 执行器 SDK |
| [EPFLXplore/XRE_LeggedRobot_HW](https://github.com/EPFLXplore/XRE_LeggedRobot_HW) | 352 | Apache-2.0 | 机器狗的 PCB 设计，适合学四足电子硬件 |

### 硬件检查清单

- [ ] 12 个主动关节，每条腿 3 自由度
- [ ] 关节扭矩、转速、热余量满足 Trot/跳跃需求
- [ ] 执行器编码器、零位、方向、限位已确认
- [ ] IMU 刚性安装，方向与 URDF 一致
- [ ] CAN/EtherCAT 总线终端电阻、线束、屏蔽
- [ ] 电池电压/电流、BMS、熔断、急停、防反接
- [ ] 1 kHz 控制环路和实时性
- [ ] 测试支架/吊架、限流、限扭矩
- [ ] 足端摩擦、减震、机械限位、夹点防护

四足机器人有高扭矩关节和锂电池。第一次上电不要直接跑策略，先吊起来、限流、限幅、急停。

---

## 8. 商用平台 SDK

| 项目 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [unitreerobotics/unitree_sdk2](https://github.com/unitreerobotics/unitree_sdk2) | 1.5k | BSD-3-Clause | Unitree 新一代 SDK，Go2/B2/H1 等平台以官方文档为准 |
| [unitreerobotics/unitree_ros2](https://github.com/unitreerobotics/unitree_ros2) | 911 | BSD-3-Clause | Unitree ROS2 接口 |
| [unitreerobotics/unitree_ros](https://github.com/unitreerobotics/unitree_ros) | 1.7k | BSD-3-Clause | Unitree ROS1 模型、控制器、Gazebo |
| [unitreerobotics/unitree_mujoco](https://github.com/unitreerobotics/unitree_mujoco) | 1.3k | BSD-3-Clause | Unitree MuJoCo 仿真 |
| [unitreerobotics/unitree_rl_gym](https://github.com/unitreerobotics/unitree_rl_gym) | 3.7k | BSD-3-Clause | Unitree RL 训练/部署 |
| [boston-dynamics/spot-sdk](https://github.com/boston-dynamics/spot-sdk) | 2.5k | 见仓库 | Boston Dynamics Spot SDK，Python 示例丰富；硬件不开放 |
| [MiRoboticsLab/cyberdog_ros2](https://github.com/MiRoboticsLab/cyberdog_ros2) | 738 | Apache-2.0 | 小米 CyberDog ROS2 功能包 |
| [MiRoboticsLab/cyberdog_ws](https://github.com/MiRoboticsLab/cyberdog_ws) | 282 | Apache-2.0 | CyberDog 工作空间和子模块 |

### 注意

- **SDK 开源不等于硬件开源。** Unitree、Spot、CyberDog 的硬件和商用条款要单独确认。
- CyberDog 的 ROS2 版本较老（Galactic），新系统上要处理兼容性。
- 商用平台适合学接口、状态估计、RL 部署，不适合学完整硬件设计。

---

## 9. 索引与中文资源

| 资源 | 星数 | 类型 | 说明 |
|---|---:|---|---|
| [curieuxjy/Awesome_Quadrupedal_Robots](https://github.com/curieuxjy/Awesome_Quadrupedal_Robots) | 1.2k | 索引 | 四足机器人平台、论文、课程、工具大全；有 “Good to start” 部分 |
| [gaiyi7788/awesome-legged-locomotion-learning](https://github.com/gaiyi7788/awesome-legged-locomotion-learning) | 487 | 索引 | 腿足运动学习/RL 资源；最后更新 2023，注意时效 |
| [apexrl/awesome-rl-for-legged-locomotion](https://github.com/apexrl/awesome-rl-for-legged-locomotion) | 226 | 索引 | RL + Sim2Real 资源，2025 年整理 |
| [bianglibeyond/spotMicro-Chinese](https://github.com/bianglibeyond/spotMicro-Chinese) | 174 | 中文教程 | SpotMicro 中文攻略，适合纯新手；代码来自 mike4192/spotMicro |
| [Deng-ge-open-source/py-apple-quadruped-robot-AI](https://github.com/Deng-ge-open-source/py-apple-quadruped-robot-AI) | 9 | 中文新项目 | 菠萝狗 5，2026 年新仓库，含 STL、策略、训练、ESP32 部署；非常新，先看文档和 issue |
| [Unitree 开发者文档](https://support.unitree.com/home/zh/developer) | — | 官方文档 | Go2/B2/H1 的 SDK、ROS2、RL 示例，中文入口 |
| [Underactuated Robotics](https://underactuated.mit.edu/) | — | 课程/教材 | 腿足、接触、MPC 的理论底座 |

中文资料的优势是上手快，但要注意版本：ROS1/ROS2、Python 版本、CUDA、Isaac Gym/Isaac Sim 变化都很快。

---

## 10. 值得关注的新项目

> 新 ≠ 成熟。先看 README、issue、复现视频和最近提交，再决定是否投入。

| 项目 | 星数 | 时间 | 许可 | 看点 |
|---|---:|---|---|---|
| [dorianborian/sesame-robot](https://github.com/dorianborian/sesame-robot) | 5.3k | 2025-11 | Apache-2.0 | ESP32 低成本四足，完整教程和 3D 打印 |
| [mujocolab/mjlab](https://github.com/mujocolab/mjlab) | 3.5k | 2025-06 | Apache-2.0 | MuJoCo-Warp + Isaac Lab API，新的 RL 仿真路线 |
| [leggedrobotics/pace-sim2real](https://github.com/leggedrobotics/pace-sim2real) | 914 | 2025-09 | Apache-2.0 | 执行器/关节动力学辨识，系统化 Sim2Real |
| [AshishA26/Orion-Quadruped](https://github.com/AshishA26/Orion-Quadruped) | 324 | 2025-11 | 见仓库 | ROS2 驱动的 12 自由度四足，从零设计/搭建/编程 |
| [botbotrobotics/BotBrain](https://github.com/botbotrobotics/BotBrain) | 405 | 2026-01 | AGPL-3.0 | 腿足机器人模块化“大脑”，Web UI、遥操作、导航 |
| [haozhang04/LeggedSkillDeploy](https://github.com/haozhang04/LeggedSkillDeploy) | 229 | 2026-01 | 见仓库 | 腿足 RL 策略部署框架，覆盖四足/双足/轮足 |
| [ASIG-X/JEPLO](https://github.com/ASIG-X/JEPLO) | 112 | 2026-09 | GPL-3.0 | 基于 LiDAR 的无地图感知运动，JEPA 路线 |
| [Deng-ge-open-source/py-apple-quadruped-robot-AI](https://github.com/Deng-ge-open-source/py-apple-quadruped-robot-AI) | 9 | 2026-11 | GPL-3.0 | 中文 RL 四足，STL + 策略 + ESP32 部署，资料完整但极新 |

---

## 11. 项目实战：从简单到复杂

| 项目 | 难度 | 练什么 |
|---|---|---|
| 12 自由度舵机 SpotMicro | 入门到中 | 3D 打印、逆解、Trot、ROS、机身位姿 |
| ESP32 小型四足（Sesame/OpenCat） | 入门 | 嵌入式、BOM、Arduino、步态、蓝牙遥控 |
| Stanford Pupper / Mini Pupper | 中 | 树莓派、ROS、Trot、导航、视觉 |
| CHAMP + 自定义 URDF | 中 | 控制器框架、Gazebo、URDF 配置、步态参数 |
| Unitree Go2 + RL | 中高 | SDK、仿真、策略部署、安全限幅 |
| MPC/WBC 四足 | 高 | 单刚体 MPC、状态估计、接触力、QDD 关节 |
| 感知运动（楼梯/碎石） | 很高 | 高程图、LiDAR/视觉、RL 感知策略 |
| 自定义 QDD 硬件 | 很高 | 执行器、机械、热设计、总线和实时控制 |

### 推荐实战顺序

1. **仿真站立**：MuJoCo + 现成模型，调 PD，站住。
2. **单腿逆解 + Trot**：在仿真里走起来。
3. **低成本实物**：Sesame/SpotMicro，先低速、吊架测试。
4. **ROS 化**：CHAMP 或 SpotMicro 的 ROS 节点，加 IMU 和遥控。
5. **MPC/RL 二选一**：MPC 学原理，RL 学策略和 Sim2Real。
6. **感知导航**：高程图、Nav2、室外测试。

每完成一台机器人，保留：

- 机械/电气 BOM
- URDF/MJCF 和标定参数
- 控制参数和调参记录
- 测试视频/日志
- 故障和改版记录

---

## 12. 一条 12 周路线

> 这是理想节奏。业余时间建议拉长到 6 个月，不要为了赶周次跳过仿真和硬件标定。

| 周次 | 任务 | 产出 |
|---|---|---|
| 第 1 周 | 线性代数/刚体运动、Python/C++、ROS2 基础 | 能跑 ROS2 节点，理解坐标系 |
| 第 2 周 | URDF/MJCF、MuJoCo，加载 Go2/ANYmal | 机器人能在仿真里站立 |
| 第 3 周 | 单腿正解/逆解、雅可比、足端轨迹 | 单腿能按轨迹抬腿 |
| 第 4 周 | Trot 步态、相位、机身位姿、PD/VMC | 仿真里能低速 Trot |
| 第 5 周 | IMU/腿式里程计/接触检测 | 状态估计曲线和日志 |
| 第 6 周 | 单刚体 MPC 或 WBC 入门 | 能解释并跑一个 MPC demo |
| 第 7 周 | IsaacLab/legged_gym 训练 PPO | 一个能走的 RL 策略 |
| 第 8 周 | 域随机化、执行器建模、Sim2Real | 策略在扰动/不同摩擦下不崩 |
| 第 9 周 | 实物 bring-up：电机 ID、零位、方向、限流 | 吊架上的关节测试 |
| 第 10 周 | 实物站立、Trot、转向、停止 | 一台能走的实物 |
| 第 11 周 | 高程图/LiDAR/视觉 + Nav2 | 简单自主导航 |
| 第 12 周 | 整机测试、日志、改版、文档 | 测试报告 + 演示视频 |

---

## 13. 学习原则与避坑

- **不要从 RL 开始。** 先让机器人站住、走稳，再谈策略。否则你分不清是奖励设计、模型还是硬件的问题。
- **仿真不是现实。** 接触模型、摩擦、执行器延迟、关节柔度、足端形状、电池电压都会改变行为。
- **电机方向、零位、关节顺序必须逐个确认。** 一个符号错，机器人就会原地翻倒或撞限位。
- **第一次上电必须限流、限扭矩、吊架/支架、急停。** 四足机器人扭矩足以伤人，锂电池也有风险。
- **状态估计优先做扎实。** IMU 姿态、腿式里程计、接触检测比“更炫的 RL”更重要。
- **RL 奖励要可解释。** 速度跟踪、姿态、高度、能耗、足端滑动、动作平滑，逐项加，逐项看曲线。
- **域随机化不是万能。** 随机化范围过大策略变保守，过小实机就崩；要配合执行器辨识。
- **不要直接复制别人的策略。** 关节顺序、限位、质量、质心、执行器参数不同，策略不能直接用。
- **硬件先做测试台。** 单腿测试台、关节标定台、吊架，比直接上整机省时间。
- **注意项目寿命。** `OpenQuadruped` 2020 年停止开发，`StanfordQuadruped` v1 已 EOL，`legged_gym` 已建议迁移 IsaacLab；看代码时注意年代。
- **许可证要确认。** GPL/AGPL 项目（如 `py-apple`、`SpotMicroESP32`、`Argo`、`BotBrain`、`FAST_LIO`）不能随意闭源商用；商用 SDK 也有独立条款。
- **星数不等于成熟度。** 新项目可能只有几百星但质量很好，老项目也可能已经没人维护。看 issue、提交、文档和复现视频。
- **中文资料可能滞后。** ROS1/ROS2、Python、CUDA、Isaac Gym/Isaac Sim 版本变化快，以代码和官方文档为准。
- **记录日志。** 关节角、IMU、足端接触、电流、温度、策略输入输出；没有日志就无法调参。

---

## 14. 最后验收

学完这条路线，目标不是“收藏了多少四足机器人仓库”，而是能独立完成一台/一个策略：

- [ ] 能解释浮动基座、欠驱动、接触、支撑相/摆动相
- [ ] 能实现单腿正解/逆解和足端轨迹
- [ ] 能在 MuJoCo/IsaacLab 里让四足站立和 Trot
- [ ] 能训练一个 RL 策略，或跑通一个 MPC/WBC 控制器
- [ ] 能完成电机 ID、零位、方向、限位和 IMU 标定
- [ ] 能在吊架/限流/急停保护下完成实物站立和行走
- [ ] 能记录并分析关节、IMU、接触、电流、温度日志
- [ ] 能读懂一个四足项目的控制子系统，并写笔记
- [ ] 能说清楚自己的机器人哪里不行，下一步怎么改

这比收藏一堆“机器狗视频”更接近真正的系统学习。

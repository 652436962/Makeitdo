# 3D 打印航模图纸资源与下载清单

整理日期：2026-12-11

用途：收集可 3D 打印的 RC 航模 STL/3MF、说明书、切片配置和试飞资料。

---

## 1. 先判断：这是摆件还是能飞的航模

下载前先看标题和描述里有没有这些关键词：

- `RC plane`、`RC airplane`、`3D printed RC`
- `LW-PLA`、`vase mode`、`single wall`
- `flying`、`maiden flight`、试飞视频
- `BOM`、`CG`、`control throws`

重点检查：

- 是否附带 BOM（电机、电调、桨、舵机、电池规格）
- 是否给出重心位置（CG）和舵面行程
- 是否说明材料、层高、壁厚、打印方向和胶水方式
- 是否有真实试飞视频，而不只是渲染图

很多飞机 STL 只是桌面摆件，不能直接拿来飞。

---

## 2. 免费模型站

| 站点 | 地址 | 说明 |
|---|---|---|
| Printables | <https://www.printables.com/tag/rcplane> | 打印社区，模型通常带打印配置和 remix，适合入门 |
| Thingiverse | <https://www.thingiverse.com/> | 搜 `RC plane`、`3D printed airplane`；Eclipson 免费版 Model T 在这里 |
| Cults3D | <https://cults3d.com/en/tags/rc-plane> | 免费和付费混合，注意筛选价格 |
| Thangs | <https://thangs.com/> | 聚合搜索，适合跨站找模型和 remix |
| Yeggi | <https://www.yeggi.com/> | 3D 模型搜索引擎，可搜 `RC plane STL` |

Eclipson 免费 Model T：

- <https://www.thingiverse.com/thing:3302937>

---

## 3. 专业 3D 打印航模品牌

| 品牌 | 地址 | 特点 |
|---|---|---|
| Eclipson | <https://www.eclipson-airplanes.com/> | 有免费机型（Model A、Model T 免费版），也有付费整机；适合入门滑翔机/练习机 |
| 3DLabPrint | <https://www.3dlabprint.com/> | 老牌 3D 打印航模厂商，以付费机型为主，设计成熟；先看官网是否有免费测试件 |
| Planeprint | <https://www.planeprint.com/> | 付费机型为主，说明书、打印配置和试飞资料通常比较完整 |
| Flightory | <https://flightory.com/> | 偏 UAV/平台化设计，付费为主 |

这些付费机型通常附带 BOM、打印配置、重心位置、舵面行程和试飞说明，比免费 STL 省很多调试时间。

---

## 4. 社区清单与国内渠道

- RC Groups 的 3D 打印机型清单（标注免费/付费）：
  <https://www.rcgroups.com/forums/showthread.php?3525641-List-of-3d-printed-plane-plans>
- [5iMX 我爱模型玩家论坛](http://www.5imx.com/)：国内航模论坛，可搜装机帖和试飞经验。
- [模友之吧](https://www.moz8.com/)：航模、车模、船模社区。
- [B 站搜索：3D 打印航模](https://search.bilibili.com/all?keyword=3D%E6%89%93%E5%8D%B0%E8%88%AA%E6%A8%A1)：可看装机、打印参数和试飞视频。
- B 站也可搜：`LW-PLA 航模`、`3D printed RC plane`。

---

## 5. 适合起步的免费机型

1. **Eclipson Model A / Model T 免费版**
   - 滑翔机/练习机路线，比战斗机好飞。
   - Model A：<https://www.eclipson-airplanes.com/modela>
   - Model T 免费版：<https://www.thingiverse.com/thing:3302937>
   - Model T 免费版不含起落架和浮筒。
2. **Falkonsen 1**
   - <https://www.printables.com/model/445044-rc-plane-falkonsen-1>
   - 专为轻量化打印设计，适合作为第一架 3D 打印飞机。

第一架不建议选涵道战斗机、像真机或大尺寸机型，先拿滑翔机/高翼练习机练手。

---

## 6. 下载后归档规则

建议每个机型单独一个目录，不要把不同飞机的 STL 混在一起：

```text
airplane/
├── README.md
├── models/
│   └── <厂商_机型_版本>/
│       ├── original/     # 原始 zip、STL、3MF，保持原样
│       ├── sliced/       # 自己切片后的 3MF/G-code
│       └── source.md     # 来源、作者、许可证、下载日期
├── docs/                 # 说明书、BOM、切片配置、参数表
└── references/           # 试飞记录、照片、调试笔记
```

每个 `source.md` 至少记录：

- 来源 URL
- 作者/厂商
- 许可证（是否允许转载、商业使用、 remix）
- 下载日期
- 推荐材料、层高、壁厚
- 电机/电调/桨/舵机/电池配置
- 重心位置和舵面行程原文

---

## 7. 下载检查清单

- [ ] 确认是 RC 航模，不是摆件
- [ ] 有完整 STL/3MF/STEP 文件
- [ ] 有 BOM 和动力配置
- [ ] 有打印配置（材料、层高、壁厚、填充、方向）
- [ ] 有重心 CG 和舵面行程
- [ ] 有试飞视频或装机记录
- [ ] 记录来源、作者、许可证和下载日期
- [ ] 保留原始压缩包，不要只留切好的 G-code

---

## 8. 打印与飞行注意

- 材料优先按作者建议：常见是 **LW-PLA**（轻量发泡），也有 PLA+/PETG 设计。
- 很多机型使用单壁/花瓶模式，壁厚和挤出量对重量影响很大，先打小测试件校准。
- 机翼通常需要碳管/碳片加强；舵面铰链、电机座和起落架是容易失效的位置。
- 用 Blender 的 **3D Print Toolbox** 或切片软件检查非流形边、法线和壁厚：
  <https://docs.blender.org/manual/en/latest/addons/mesh/3d_print_toolbox.html>
- 首飞前检查重心、舵面方向和电机转向；在空旷、合法、远离人群和机场的区域飞行。
- 3D 打印航模强度有限，不要载人、不要靠近人群，遵守当地无人机/航模管理规定。

---

## 9. 大型多发货机（能飞的 3D 打印 RC）

大型轰炸机/运输机真正有完整 3D 打印 RC 套件的并不多，很多网上模型只是静态摆件。下面这些是明确按 RC 飞行设计的：

| 机型 | 来源 | 规格 | 费用 | 备注 |
|---|---|---|---|---|
| **B-25J Mitchell** | [3DLabPrint](https://3dlabprint.com/shop/b25jmitchell/) | 翼展 1.72 m / 68 in | $60 | 双发；成熟套件，被称为首架可打印轰炸机，但不是新手机 |
| **B-52 Stratofortress** | [OrionRider / Cults3D](https://cults3d.com/en/3d-model/game/b-52-stratofortress-rc-jet-single-ducted-fan) | 80%：1.26 m，50 mm EDF；130%：2.05 m，90 mm EDF | $22.40；有[免费测试包](https://cults3d.com/en/3d-model/game/b-52-stratofortress-rc-jet-single-ducted-fan-free-test-package) | 单涵道藏在机身里，不是四发；不适合作为第一架 3D 打印飞机 |
| **B-17G Flying Fortress** | [3DAeroventures](https://www.3daeroventures.com/b-17flyingfortress) | 翼展约 2.1 m / 1:15 | 免费 | 四发；含 STL、LW-PLA 配置、硬件指南；工程量大 |
| **B-17 Flying Fortress** | [Eclipson](https://www.eclipson-airplanes.com/b-17) | 翼展 1.7 m / 67 in | 付费 | 螺旋花瓶打印，套件完整，适合有经验者 |
| **C-130 Hercules** | [Printables / theidd](https://www.printables.com/model/403682-c-130-hercules-rc-model-2-meter-wing-span) | 2 m；另有 2.3 m 放大版 | 免费 | 四发运输机，可放大；比轰炸机更适合练习多发 |

更大尺寸的 **B-52H 3.14 m** 项目可看 RC Groups 的新品讨论帖，属于大场地、大预算工程：
<https://www.rcgroups.com/forums/showthread.php?p=54554277>

### B-29、B-24、Lancaster、He-111 等情况

- **B-29 Superfortress**：网上大多数是静态/摆件或小比例模型；有 1/20 的 RC 项目在更新，但公开的成熟套件很少，下载前确认是否真的是可飞套件。
- **B-24 Liberator**：MakerWorld 等有免费拼装套件，但偏静态展示；能飞的全打印 RC 套件较少。FlightLineRC 2000 mm B-24 是泡沫机，另有 3D 打印件可选，不是全打印。
- **Avro Lancaster**：RC Groups 有 1300 mm 自制 build log，属于个人设计，不是现成商业套件：
  <https://www.rcgroups.com/forums/showthread.php?4015895-Avro-Lancaster-1300mm>
- **Heinkel He 111 / Ju 88**：Cults3D、Thingiverse 上多为静态比例模型，完整 RC 飞行套件很少。

如果你说的是**传统木制/泡沫航模的 PDF 图纸**，不是 STL，可以去 AeroFred、Outerzone、RC Groups 搜 `B-25 plans`、`B-52 plans`；那类图纸需要激光切割或木工，不是直接 3D 打印。

---

## 10. 常用搜索词

```text
RC plane STL
3D printed RC airplane
3D printed glider
rcplane
LW-PLA RC plane
vase mode RC plane
```

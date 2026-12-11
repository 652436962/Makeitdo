# C++ 系统性学习：GitHub 项目清单

整理日期：2026-12-11

用途：按“路线图 → 语言与现代特性 → 工程化 → 项目实战 → 源码阅读”组织一条可执行的 C++ 学习路径。

> 星数为 2026-12-11 查询值，只作参考。系统学习的关键不是收藏仓库，而是按顺序学、动手写、做项目。

---

## 0. 快速选择

| 你的情况 | 建议 |
|---|---|
| 零基础或基础不稳 | 先用 **CPlusPlusThings** 打底 |
| 有基础，想系统学现代 C++ | 主线用 **d2mcpp** |
| 想补 C++11 到 C++26 | 用 **modern-cpp-tutorial** 查漏补缺 |
| 不会搭工程 | **ModernCppStarter + learning-cmake + googletest** |
| 想通过项目练手 | **cpp-httplib / tinyrenderer / build-your-own-x** |
| 想进阶读源码 | **fmt / nlohmann-json / leveldb** |

如果只选一个主线：**d2mcpp**。

如果基础还不稳：**CPlusPlusThings 打底，再进入 d2mcpp**。

---

## 1. 路线图：先知道要学什么

| 仓库 | 星数 | 用途 | 怎么用 |
|---|---:|---|---|
| [salmer/CppDeveloperRoadmap](https://github.com/salmer/CppDeveloperRoadmap) | 3.6k | C++ 开发者路线图，有中文版；讲学习顺序、书单、工具链、项目想法 | 花半天看整体方向，不要当教材从头读到尾 |
| [liyupi/codefather](https://github.com/liyupi/codefather) | 9.2k | 中文编程路线合集，包含 C++ 路线 | 内容比较杂，适合补充方向，不适合当主线 |

路线图的作用是帮你排除无关内容，不是替代写代码。

---

## 2. 语言基础与现代特性

| 仓库 | 星数 | 特点 | 怎么用 |
|---|---:|---|---|
| [Light-City/CPlusPlusThings](https://github.com/Light-City/CPlusPlusThings) | 43.6k | 中文，地基篇/进阶篇/实战篇，覆盖语法、STL、并发、设计模式 | 第一遍系统过基础；仓库未标许可证，学习可以，别直接商用或搬运内容 |
| [mcpp-community/d2mcpp](https://github.com/mcpp-community/d2mcpp) | 1.8k | 中文/英文，书 + 视频 + 代码，现代 C++ 核心语言特性和实际用法 | 有基础后的现代 C++ 主线；由 mcpp 社区维护，偏 C++20/23 实践 |
| [changkun/modern-cpp-tutorial](https://github.com/changkun/modern-cpp-tutorial) | 26k | MIT，C++11/14/17/20/23/26 现代特性教程，中文/英文 | 第二遍查漏补缺，重点看 move、lambda、constexpr、concepts、ranges、coroutine |
| [AnthonyCalandra/modern-cpp-features](https://github.com/AnthonyCalandra/modern-cpp-features) | 22k | 现代 C++ 特性速查表 | 遇到不熟的特性查，不要从头背 |
| [isocpp/CppCoreGuidelines](https://github.com/isocpp/CppCoreGuidelines) | 45.5k | C++ 核心准则 | 不是入门教程，是写代码时的规范检查表；学完基础再读 |

### 推荐顺序

```text
CPlusPlusThings 基础 / STL / 并发
        ↓
d2mcpp 现代核心特性
        ↓
modern-cpp-tutorial 查漏 + CppCoreGuidelines 规范
```

不要一上来就读 CppCoreGuidelines，很多条目没有实际项目经验会看不懂。

### 阶段验收标准

学完这一层，应该能独立解释和使用：

- [ ] RAII、栈/堆、对象生命周期
- [ ] `unique_ptr` / `shared_ptr` / `weak_ptr`
- [ ] 移动语义、完美转发、右值引用
- [ ] STL 容器、迭代器、算法、lambda
- [ ] 异常安全、const 正确性
- [ ] 模板基础、编译期计算、`constexpr`
- [ ] C++20 的 concepts、ranges（至少会用）
- [ ] 线程、互斥量、条件变量、原子操作基础

---

## 3. 工程化：从“会写语法”到“会做项目”

| 仓库 | 星数 | 用途 |
|---|---:|---|
| [TheLartians/ModernCppStarter](https://github.com/TheLartians/ModernCppStarter) | 5.4k | 现代 CMake 项目模板：库/可执行文件分离、测试、CI、覆盖率、clang-format、依赖管理 |
| [Akagi201/learning-cmake](https://github.com/Akagi201/learning-cmake) | 3.3k | CMake 小例子合集：静态库/动态库、外部库、config.h、gtest、boost 等 |
| [google/googletest](https://github.com/google/googletest) | 39.8k | 单元测试框架；学会给自己的代码写测试 |
| [cpp-best-practices/cppbestpractices](https://github.com/cpp-best-practices/cppbestpractices) | 8.9k | C++ 最佳实践合集；内容不错，但 2024 年后基本没更新，当参考不当主线 |

### 阶段验收标准

从零建一个仓库，至少包含：

- [ ] CMake 构建
- [ ] 单元测试
- [ ] GitHub Actions CI
- [ ] clang-format
- [ ] README 和示例
- [ ] 一个可运行的 demo

---

## 4. 项目实战：按难度递进

| 项目 | 难度 | 能学到什么 |
|---|---|---|
| [yhirose/cpp-httplib](https://github.com/yhirose/cpp-httplib) | 中 | header-only HTTP 库。先读接口，再写一个带路由、静态文件、JSON 接口的小服务 |
| [ssloy/tinyrenderer](https://github.com/ssloy/tinyrenderer) | 中高 | 从零写软件渲染器：向量/矩阵、光栅化、纹理、着色。C++ 和图形学一起练 |
| [codecrafters-io/build-your-own-x](https://github.com/codecrafters-io/build-your-own-x) | 中高 | “从零造轮子”索引：HTTP server、Redis、Git、JSON parser、Shell 等，选 C++ 实现 |
| [practical-tutorials/project-based-learning](https://github.com/practical-tutorials/project-based-learning) | 入门到中 | 按语言和项目类型找教程，C++ 部分有命令行工具、游戏、网络等 |
| [TheAlgorithms/C-Plus-Plus](https://github.com/TheAlgorithms/C-Plus-Plus) | 入门 | 算法和数据结构练习；它是算法库，不是 C++ 语言教程 |

### 推荐项目顺序

1. 命令行小工具：JSON 解析器、线程池、mini shell
2. 网络：基于 `cpp-httplib` 写一个 REST 服务
3. 图形：`tinyrenderer`
4. 系统：参考 `build-your-own-x` 写一个 Redis 风格的内存数据库
5. 进阶：读一个真实库的源码

每个项目最好都包含：README、构建脚本、测试、示例输入输出。

---

## 5. 源码阅读：进阶阶段

| 仓库 | 星数 | 看什么 |
|---|---:|---|
| [fmtlib/fmt](https://github.com/fmtlib/fmt) | 26k | 现代 C++ API 设计、模板、编译期检查、格式化性能 |
| [nlohmann/json](https://github.com/nlohmann/json) | 51k | header-only 设计、模板、异常安全、序列化 |
| [google/leveldb](https://github.com/google/leveldb) | 39.6k | 存储引擎、内存管理、并发、日志和 compaction |
| [google/googletest](https://github.com/google/googletest) | 39.8k | 测试框架设计、宏、断言、测试发现 |

读源码不要从头读到尾。选一个子系统，例如：

- `fmt` 的格式化参数解析
- `nlohmann/json` 的模板与序列化
- `leveldb` 的 memtable 或 compaction
- `googletest` 的测试注册与断言宏

带着问题读，读完写一篇笔记。

---

## 6. 一条 10 周路线

| 周次 | 任务 | 产出 |
|---|---|---|
| 第 1–2 周 | CPlusPlusThings 基础篇 + STL | 10 个左右的小程序 |
| 第 3–4 周 | d2mcpp 现代特性 | 用 `unique_ptr`、lambda、`constexpr`、`ranges` 重构旧代码 |
| 第 5 周 | ModernCppStarter + learning-cmake + googletest | 一个带 CI 的项目骨架 |
| 第 6–8 周 | 做 `cpp-httplib` 小服务或 `tinyrenderer` | 一个可运行、可展示的项目 |
| 第 9–10 周 | 读 fmt/json/leveldb 的一个子系统；再做 `build-your-own-x` 项目 | 源码笔记 + 第二个项目 |

---

## 7. 学习原则与避坑

- 不要只收藏仓库，按阶段学，每学一个特性就改自己的旧代码。
- 不要一上来读 `leveldb`、LLVM 这类大型项目，先从 `cpp-httplib`、`fmt` 这种规模适中的代码开始。
- 不要只刷算法题；算法是基本功，但不能替代工程能力。
- 每做一个项目，都要补 README、测试和 CI，否则只能算“跑通过”。
- 星数只是参考，仓库是否适合你要看内容结构、最近提交和 issue 情况。
- `CPlusPlusThings` 未标许可证，适合本地学习，不要直接搬运到商业项目或付费课程。
- `build-your-own-x`、`project-based-learning` 是索引列表，不是完整课程，需要自己选项目并坚持做完。

---

## 8. 最后验收

学完这条路线，目标不是“看过多少仓库”，而是拥有一个自己的 C++ 项目：

- [ ] 能从零用 CMake 构建
- [ ] 有清晰的目录结构
- [ ] 有单元测试和 CI
- [ ] 有 README、构建步骤和示例
- [ ] 能解释关键设计取舍
- [ ] 至少读过并记录过一个开源项目的子系统

这比收藏一堆教程更接近真正的系统学习。

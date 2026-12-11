# Rust 系统性学习：GitHub 项目清单

整理日期：2026-12-11

用途：按“入门教材 → 练习 → 进阶语言特性 → 工程化 → 项目实战 → 源码阅读”组织一条可执行的 Rust 学习路径。

> 星数为 2026-12-11 查询值，只作参考。Rust 的难点不是语法，而是所有权、借用、生命周期和类型系统，必须边学边写。

---

## 0. 快速选择

| 你的情况 | 建议 |
|---|---|
| 零基础，想先跑起来 | **rustlings + The Rust Book** |
| 偏好中文教材 | **sunface/rust-course（Rust 语言圣经）** |
| 喜欢做题 | **rust-by-practice / 100-exercises-to-learn-rust** |
| 有 C++/Java 背景 | **google/comprehensive-rust** |
| 想补设计模式与 API 设计 | **rust-unofficial/patterns + rust-lang/api-guidelines** |
| 想学 unsafe / async / 宏 | **nomicon / async-book / proc-macro-workshop** |
| 想通过项目练手 | **mini-redis / mini-lsm / toydb / blog_os / ratatui** |
| 想读高质量源码 | **ripgrep / serde / clap / tokio / cargo** |

如果只选一条主线：

```text
rustlings
   ↓
The Rust Book（或 Rust 语言圣经）
   ↓
rust-by-practice / 100-exercises
   ↓
comprehensive-rust 补系统性
   ↓
mini-redis / mini-lsm 做项目
```

---

## 1. 入门教材与练习

| 仓库 | 星数 | 许可 | 特点 | 怎么用 |
|---|---:|---|---|---|
| [rust-lang/rustlings](https://github.com/rust-lang/rustlings) | 65.0k | MIT | 官方风格的小练习集，边改编译错误边学语法 | 第一站。安装后按顺序做完，不要只看答案 |
| [rust-lang/book](https://github.com/rust-lang/book) | 18.7k | 未识别 | 官方《The Rust Programming Language》，系统、准确 | 主教材，重点读所有权、结构体、枚举、trait、泛型、生命周期、错误处理 |
| [rust-lang-cn/book-cn](https://github.com/rust-lang-cn/book-cn) | 1.0k | Apache-2.0 | 官方书的中文翻译 | 英文吃力时对照看；翻译可能略滞后 |
| [sunface/rust-course](https://github.com/sunface/rust-course) | 31.2k | 未标许可证 | 中文 Rust 教程“Rust 语言圣经”，内容全面，例子多 | 中文主线教材；仓库未标许可证，适合本地学习，不要直接搬运 |
| [rust-lang/rust-by-example](https://github.com/rust-lang/rust-by-example) | 8.2k | Apache-2.0 | 用可运行示例讲 Rust | 当参考书，遇到语法点查对应示例 |
| [origin-brain/rust-by-practice](https://github.com/origin-brain/rust-by-practice) | 14.8k | CC-BY-4.0 | 每章包含示例、练习、实践，强调把代码改到能编译 | 第二遍练习；适合查漏补缺 |
| [mainmatter/100-exercises-to-learn-rust](https://github.com/mainmatter/100-exercises-to-learn-rust) | 9.7k | 未识别 | 100 道练习的自学课程，从零到能写自己的程序 | 喜欢“做题驱动”就用它；英文为主 |
| [google/comprehensive-rust](https://github.com/google/comprehensive-rust) | 33.7k | Apache-2.0 | Google Android 团队开发的多天 Rust 课程，含 Android、Chromium、裸机、并发深入章节 | 有 C++/Java 背景时非常适合；可配合课堂节奏或自学 |

### 推荐起步命令

```bash
# rustlings
cargo install rustlings
rustlings init
cd rustlings
rustlings
```

```bash
# 新建一个练习项目
cargo new rust-playground
cd rust-playground
cargo run
```

### 阶段验收标准

学完这一层，应该能独立解释和使用：

- [ ] 所有权、借用、可变借用、生命周期
- [ ] 结构体、枚举、模式匹配、`Option` / `Result`
- [ ] trait、泛型、trait bound
- [ ] 错误处理：`?`、自定义错误、`From` 转换
- [ ] 集合：`Vec`、`HashMap`、`BTreeMap`、迭代器
- [ ] 模块、crate、workspace 基础
- [ ] 闭包、迭代器链、`Iterator` trait
- [ ] 测试：`#[test]`、集成测试、文档测试

---

## 2. 进阶语言特性与设计

| 仓库 | 星数 | 许可 | 内容 | 什么时候看 |
|---|---:|---|---|---|
| [rust-unofficial/patterns](https://github.com/rust-unofficial/patterns) | 9.0k | MPL-2.0 | Rust 设计模式、惯用法、反模式 | 能写小项目后，用来改自己的代码结构 |
| [rust-lang/api-guidelines](https://github.com/rust-lang/api-guidelines) | 1.4k | Apache-2.0 | Rust 公共 API 设计准则 | 写库或给别人用的 crate 前看 |
| [rust-lang/nomicon](https://github.com/rust-lang/nomicon) | 2.4k | Apache-2.0 | Rustonomicon，讲 unsafe、内存布局、别名规则 | 基础扎实后再看，不要一开始啃 |
| [rust-lang/async-book](https://github.com/rust-lang/async-book) | 2.2k | MIT | async/await、Future、执行器、Pin | 学完 trait 和所有权后，配合 Tokio 看 |
| [dtolnay/proc-macro-workshop](https://github.com/dtolnay/proc-macro-workshop) | 4.9k | Apache-2.0 | 过程宏练习，从简单 derive 到复杂宏 | 想写 `#[derive(...)]` 或代码生成时看 |
| [rust-unofficial/awesome-rust](https://github.com/rust-unofficial/awesome-rust) | 61.3k | CC0-1.0 | Rust 生态索引 | 当字典查，不要当课程从头读 |

### 推荐顺序

```text
所有权 / trait / 泛型 / 错误处理
        ↓
patterns（设计习惯）
        ↓
api-guidelines（写库）
        ↓
async-book（异步）
        ↓
nomicon（unsafe）
        ↓
proc-macro-workshop（宏）
```

`nomicon` 和 `proc-macro-workshop` 不要提前硬啃。没有实际项目经验，很多规则会变成死记硬背。

---

## 3. 工程化：从“能编译”到“能维护”

| 仓库 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [rust-lang/cargo](https://github.com/rust-lang/cargo) | 15.9k | Apache-2.0 | Rust 包管理和构建工具；先会用 workspace、features、profile，再读源码 |
| [rust-lang/rust-clippy](https://github.com/rust-lang/rust-clippy) | 13.7k | Apache-2.0 | 静态检查，抓常见错误和坏习惯；放进 CI |
| [rust-lang/rustfmt](https://github.com/rust-lang/rustfmt) | 7.1k | Apache-2.0 | 代码格式化；统一风格 |
| [serde-rs/serde](https://github.com/serde-rs/serde) | 11.2k | Apache-2.0 | 序列化/反序列化框架；JSON、TOML、YAML 都常用 |
| [clap-rs/clap](https://github.com/clap-rs/clap) | 17.1k | Apache-2.0 | 命令行参数解析；写 CLI 项目必学 |
| [tokio-rs/tokio](https://github.com/tokio-rs/tokio) | 34.0k | MIT | 异步运行时；学完 async-book 再用 |
| [rust-lang/mdBook](https://github.com/rust-lang/mdBook) | 22.4k | MPL-2.0 | 用 Markdown 生成文档书；适合做项目文档，也可作为中等规模源码阅读对象 |

### 工程化验收标准

从零建一个 Rust 仓库，至少包含：

- [ ] `cargo new` / `cargo workspace`
- [ ] 清晰的模块划分
- [ ] 单元测试 + 集成测试
- [ ] `cargo fmt` + `cargo clippy -- -D warnings`
- [ ] GitHub Actions CI
- [ ] `README.md` 和示例
- [ ] 错误处理方案（`Result`、自定义错误、必要时用 `anyhow` / `thiserror`）
- [ ] 至少一个 benchmark 或简单性能对比

---

## 4. 项目实战：按难度递进

| 项目 | 星数 | 难度 | 能学到什么 |
|---|---:|---|---|
| [ratatui/ratatui](https://github.com/ratatui/ratatui) | 23.6k | 中 | 终端 UI 库；做一个 TUI 工具，练布局、状态管理、事件循环 |
| [tokio-rs/mini-redis](https://github.com/tokio-rs/mini-redis) | 4.8k | 中高 | 用 Tokio 写一个 Redis 子集；练异步、网络协议、并发 |
| [skyzh/mini-lsm](https://github.com/skyzh/mini-lsm) | 4.2k | 高 | 从零写 LSM 存储引擎；练数据库内部结构、WAL、SST、compaction |
| [erikgrinaker/toydb](https://github.com/erikgrinaker/toydb) | 7.3k | 高 | 分布式 SQL 数据库教学项目；练 SQL、事务、Raft、存储 |
| [phil-opp/blog_os](https://github.com/phil-opp/blog_os) | 17.9k | 很高 | 用 Rust 写操作系统；练裸机、内存管理、中断、分页 |
| [rust-embedded/rust-raspberrypi-OS-tutorials](https://github.com/rust-embedded/rust-raspberrypi-OS-tutorials) | 14.8k | 很高 | 树莓派裸机 OS 教程；练 ARM、启动流程、驱动。最后更新 2024，注意工具链版本 |
| [TheAlgorithms/Rust](https://github.com/TheAlgorithms/Rust) | 26.3k | 入门到中 | 算法与数据结构练习；不是 Rust 语言教程，别当主线 |

### 推荐项目顺序

1. **CLI 工具**：`clap` + `serde`，做一个 JSON/TOML 处理工具
2. **TUI 工具**：`ratatui`，做一个日志查看器或任务管理器
3. **mini-redis**：异步网络 + 协议解析
4. **mini-lsm**：存储引擎
5. **blog_os / toydb**：系统方向或数据库方向二选一

每个项目都要有 README、测试和示例。只跟着敲一遍不算完成，要能自己改功能。

---

## 5. 源码阅读：进阶阶段

| 仓库 | 星数 | 看什么 |
|---|---:|---|
| [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep) | 71.1k | CLI 设计、正则、并行目录遍历、性能优化 |
| [serde-rs/serde](https://github.com/serde-rs/serde) | 11.2k | trait 设计、derive 宏、零拷贝、序列化抽象 |
| [clap-rs/clap](https://github.com/clap-rs/clap) | 17.1k | derive API、参数解析、错误提示、文档生成 |
| [tokio-rs/tokio](https://github.com/tokio-rs/tokio) | 34.0k | 异步运行时、调度器、IO driver、任务管理 |
| [rust-lang/cargo](https://github.com/rust-lang/cargo) | 15.9k | 包解析、依赖图、构建编排、workspace |
| [rust-lang/mdBook](https://github.com/rust-lang/mdBook) | 22.4k | 中等规模项目结构、插件机制、Markdown 处理 |

读源码不要从头读到尾。选一个子系统，例如：

- `ripgrep` 的参数解析和并行遍历
- `serde` 的 derive 展开
- `clap` 的 derive 宏
- `tokio` 的 task 调度
- `cargo` 的依赖解析

带着问题读，读完写一篇笔记，最好再提一个 issue 或 PR。

---

## 6. 一条 12 周路线

| 周次 | 任务 | 产出 |
|---|---|---|
| 第 1–2 周 | `rustlings` + The Rust Book 前 10 章 | 做完基础练习，写几个小程序 |
| 第 3–4 周 | The Rust Book 后半 + `rust-course` | 掌握所有权、trait、泛型、生命周期、错误处理 |
| 第 5 周 | `rust-by-practice` 或 `100-exercises` | 查漏补缺，能独立改编译错误 |
| 第 6 周 | `comprehensive-rust` 选读 + `patterns` | 系统补现代 Rust 和设计习惯 |
| 第 7 周 | Cargo + clippy + rustfmt + 测试 + CI | 一个规范的项目骨架 |
| 第 8–9 周 | `async-book` + `mini-redis` | 一个可运行的异步网络项目 |
| 第 10–11 周 | `mini-lsm` 或 `ratatui` 项目 | 第二个完整项目，带测试和 README |
| 第 12 周 | 读 `ripgrep` / `serde` / `tokio` 的一个子系统 | 源码笔记 + 一个改进点 |

---

## 7. 学习原则与避坑

- 不要用 `clone()` 绕过借用检查。先理解所有权，再决定是否克隆。
- 不要一开始学 async、unsafe、宏。先把所有权、trait、泛型、错误处理打牢。
- 不要一上来读 `rustc`、LLVM、Tokio 全部源码。先从 `mdBook`、`mini-redis` 这种规模开始。
- 不要只刷 `TheAlgorithms/Rust`。算法是基本功，但不能替代 Rust 语言和工程能力。
- 每学一个特性，就回头改自己的旧代码，而不是只写示例。
- 每个项目都要有 README、测试、CI；否则只能算“跑通过”。
- `sunface/rust-course` 未标许可证，适合本地学习，不要直接搬运到商业项目或付费课程。
- `rust-raspberrypi-OS-tutorials` 最后更新在 2024 年，裸机工具链变化快，跟着做时注意版本。
- 星数只是参考，选教材要看内容结构、最近提交和 issue 情况。

---

## 8. 最后验收

学完这条路线，目标不是“看过多少教程”，而是拥有一个自己的 Rust 项目：

- [ ] 能用 Cargo 从零构建
- [ ] 有清晰的模块和错误处理
- [ ] 有单元测试、集成测试和 CI
- [ ] 能通过 `cargo clippy -- -D warnings`
- [ ] 有 README、构建步骤和示例
- [ ] 至少完整做过一个异步/网络或存储方向的项目
- [ ] 至少读过并记录过一个开源项目的子系统

这比收藏一堆 Rust 教程更接近真正的系统学习。

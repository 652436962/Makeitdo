# C 系统性学习：GitHub 项目清单

整理日期：2026-12-11

用途：按“入门教材 → 语言与底层 → 工程化 → 项目实战 → 源码阅读”组织一条可执行的 C 学习路径。

> 星数为 2026-12-11 查询值，只作参考。C 的语法不多，难点在指针、内存、未定义行为和工程纪律，必须边学边写。

---

## 0. 快速选择

| 你的情况 | 建议 |
|---|---|
| 零基础，偏好中文 | **Weikezi-AI/CNote** |
| 零基础，能读英文 | **Beej's Guide to C（bgc）** |
| 想练算法和数据结构 | **TheAlgorithms/C** |
| 想通过项目学 C | **BuildYourOwnLisp / db_tutorial** |
| 想学编译器 | **acwj / chibicc** |
| 想学操作系统 | **os-tutorial / mini-arm-os** |
| 嵌入式方向 | **FreeRTOS / Zephyr / RT-Thread / esp-idf** |
| 工程化与测试 | **Unity / Criterion + CMake/Make** |
| 想读高质量源码 | **stb / libuv / jq / redis / curl / git / nginx** |

如果只选一条主线：

```text
CNote 或 Beej's Guide to C
        ↓
指针 / 内存 / 结构体 / 文件 IO / 多文件工程
        ↓
BuildYourOwnLisp
        ↓
db_tutorial
        ↓
acwj 或 os-tutorial
```

---

## 1. 入门教材与基础练习

| 仓库 | 星数 | 许可 | 特点 | 怎么用 |
|---|---:|---|---|---|
| [Weikezi-AI/CNote](https://github.com/Weikezi-AI/CNote) | 3.5k | 未标许可证 | 中文 C 入门教程，配 170 节视频，讲得比较细 | 零基础中文首选；仓库未标许可证，适合本地学习，不要直接搬运 |
| [beejjorgensen/bgc](https://github.com/beejjorgensen/bgc) | 750 | 未识别 | Beej's Guide to C 的源码，免费、现代、讲得清楚 | 英文教材主线；直接看 [beej.us/guide/bgc](https://beej.us/guide/bgc/) 更方便 |
| [TheAlgorithms/C](https://github.com/TheAlgorithms/C) | 22.7k | GPL-3.0 | 大量 C 算法和数据结构实现 | 当题库和参考，不要当语言教材；最后更新在 2024 年 |
| [oz123/awesome-c](https://github.com/oz123/awesome-c) | 11.7k | CC-BY-SA-4.0 | C 框架、库、工具、学习资源索引 | 当字典查，不要从头读 |
| [0voice/introduce_c-cpp_manual](https://github.com/0voice/introduce_c-cpp_manual) | 8.3k | 未标许可证 | 中文 C/C++ 手册和资料合集 | 补充查阅；最后更新在 2024 年，内容偏杂 |

### 阶段验收标准

学完这一层，应该能独立解释和使用：

- [ ] 基本类型、运算符、控制流、函数
- [ ] 指针、数组、指针与数组的关系
- [ ] 字符串、`char *`、`sizeof`、`strlen`
- [ ] 结构体、枚举、`typedef`
- [ ] 动态内存：`malloc` / `calloc` / `realloc` / `free`
- [ ] 文件 IO：`fopen` / `fread` / `fwrite` / `fclose`
- [ ] 预处理器、头文件、多文件编译
- [ ] 常见未定义行为：越界、悬空指针、重复释放、整数溢出

---

## 2. 语言进阶与底层

| 仓库 | 星数 | 许可 | 内容 | 什么时候看 |
|---|---:|---|---|---|
| [beejjorgensen/bgnet](https://github.com/beejjorgensen/bgnet) | 1.3k | 未识别 | Beej's Guide to Network Programming，C 网络编程经典 | 学完指针和结构体后，做 socket 编程时看 |
| [nothings/stb](https://github.com/nothings/stb) | 35.2k | 见仓库 | 一批单文件 C 库：图像、字体、音频、动态数组等 | 学完基础后读源码，学习实用 C 写法 |
| [libuv/libuv](https://github.com/libuv/libuv) | 27.4k | MIT | 跨平台异步 IO 和事件循环库，Node.js 的底层 | 想理解事件循环、非阻塞 IO 时读 |
| [rui314/chibicc](https://github.com/rui314/chibicc) | 12.0k | MIT | 一个小型 C 编译器，代码量相对可控 | 学完 C 基础、想学编译原理时读 |
| [DoctorWkt/acwj](https://github.com/DoctorWkt/acwj) | 13.6k | GPL-3.0 | “A Compiler Writing Journey”，一步步用 C 写编译器 | 比 chibicc 更适合跟着做 |
| [orangeduck/BuildYourOwnLisp](https://github.com/orangeduck/BuildYourOwnLisp) | 3.3k | 书 CC BY-NC-SA / 代码 BSD-3 | 用不到 1000 行 C 写一个 Lisp 解释器 | 第一个中型项目，练解析、递归、内存管理 |
| [cfenollosa/os-tutorial](https://github.com/cfenollosa/os-tutorial) | 30.9k | BSD-3-Clause | 从零写一个 x86 操作系统 | 想学 OS、启动流程、分页、中断时做 |
| [jserv/mini-arm-os](https://github.com/jserv/mini-arm-os) | 1.3k | 见仓库 | 从零写 ARM 裸机 OS | 嵌入式/ARM 方向，比 x86 OS 更贴近开发板 |

### 推荐顺序

```text
C 基础 / 指针 / 内存
        ↓
BuildYourOwnLisp（解析器 + 解释器）
        ↓
db_tutorial（数据库）
        ↓
acwj 或 chibicc（编译器）
        ↓
os-tutorial 或 mini-arm-os（操作系统）
```

不要一上来读 `chibicc` 或 `os-tutorial`。先能独立写几百行 C，再进入这些项目。

---

## 3. 工程化：从“能编译”到“能维护”

| 仓库 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [ThrowTheSwitch/Unity](https://github.com/ThrowTheSwitch/Unity) | 5.5k | MIT | 轻量级 C 单元测试框架，适合嵌入式和裸机项目 |
| [Snaipe/Criterion](https://github.com/Snaipe/Criterion) | 2.3k | MIT | 现代 C/C++ 单元测试框架，支持参数化测试、超时、报告 |
| [libcheck/check](https://github.com/libcheck/check) | 1.2k | LGPL-2.1 | 老牌 C 单元测试框架，很多开源项目在用 |
| [Akagi201/learning-cmake](https://github.com/Akagi201/learning-cmake) | 3.3k | GPL-2.0 | CMake 小例子合集，也适用于 C 项目 |

### 必学工程技能

- [ ] `gcc` / `clang` 编译选项：`-Wall -Wextra -Werror -std=c17`
- [ ] Makefile 或 CMake：多文件、静态库、动态库
- [ ] 头文件保护、`static`、不透明指针
- [ ] 统一错误处理和资源清理（常见 `goto cleanup` 模式）
- [ ] `gdb` 调试、`valgrind` 查内存泄漏
- [ ] AddressSanitizer / UndefinedBehaviorSanitizer
- [ ] 单元测试 + CI
- [ ] `clang-format` 统一代码风格

### 推荐编译选项

```bash
gcc -std=c17 -Wall -Wextra -Werror -g -O0 \
    -fsanitize=address,undefined \
    main.c -o app
```

发布版本再去掉 sanitizer，打开优化：

```bash
gcc -std=c17 -Wall -Wextra -Werror -O2 main.c -o app
```

---

## 4. 项目实战

| 项目 | 星数 | 难度 | 能学到什么 |
|---|---:|---|---|
| [orangeduck/BuildYourOwnLisp](https://github.com/orangeduck/BuildYourOwnLisp) | 3.3k | 中 | 解析器、AST、递归、内存管理、REPL |
| [cstack/db_tutorial](https://github.com/cstack/db_tutorial) | 10.6k | 中高 | 从零写 SQLite 风格数据库：B-Tree、分页、持久化、SQL 解析 |
| [DoctorWkt/acwj](https://github.com/DoctorWkt/acwj) | 13.6k | 高 | 词法分析、语法分析、符号表、代码生成 |
| [rui314/chibicc](https://github.com/rui314/chibicc) | 12.0k | 高 | 一个小型 C 编译器的完整实现 |
| [cfenollosa/os-tutorial](https://github.com/cfenollosa/os-tutorial) | 30.9k | 很高 | 启动扇区、保护模式、分页、中断、内核 |
| [jserv/mini-arm-os](https://github.com/jserv/mini-arm-os) | 1.3k | 很高 | ARM 裸机、异常向量、上下文切换 |
| [TheAlgorithms/C](https://github.com/TheAlgorithms/C) | 22.7k | 入门到中 | 链表、树、图、排序、查找等算法实现 |

### 推荐项目顺序

1. **命令行工具**：实现 `wc`、`grep`、`hexdump` 或一个 JSON 解析器
2. **数据结构**：动态数组、哈希表、链表、红黑树
3. **BuildYourOwnLisp**：解释器
4. **db_tutorial**：数据库
5. **acwj / chibicc**：编译器
6. **os-tutorial / mini-arm-os**：操作系统

### 嵌入式 C 方向

| 仓库 | 星数 | 许可 | 用途 |
|---|---:|---|---|
| [FreeRTOS/FreeRTOS](https://github.com/FreeRTOS/FreeRTOS) | 8.1k | MIT | 经典 RTOS，代码量相对可控，适合学任务调度、队列、信号量 |
| [zephyrproject-rtos/zephyr](https://github.com/zephyrproject-rtos/zephyr) | 17.3k | Apache-2.0 | 大型现代 RTOS，设备模型、驱动、构建系统都很完整 |
| [RT-Thread/rt-thread](https://github.com/RT-Thread/rt-thread) | 12.4k | Apache-2.0 | 国产 RTOS，中文资料多，适合国内嵌入式项目 |
| [espressif/esp-idf](https://github.com/espressif/esp-idf) | 19.7k | Apache-2.0 | ESP32 官方开发框架，学 Wi-Fi/BLE/外设驱动 |
| [libopencm3/libopencm3](https://github.com/libopencm3/libopencm3) | 3.7k | GPL-3.0 | ARM Cortex-M 开源外设库，适合看寄存器级驱动 |

嵌入式方向不要一上来读 Zephyr 全部源码。先选一块开发板，把 GPIO、UART、中断、定时器、RTOS 任务跑通，再读对应子系统。

---

## 5. 源码阅读：进阶阶段

| 仓库 | 星数 | 看什么 |
|---|---:|---|
| [nothings/stb](https://github.com/nothings/stb) | 35.2k | 单文件库设计、宏、数据布局、实用 C 写法 |
| [libuv/libuv](https://github.com/libuv/libuv) | 27.4k | 事件循环、非阻塞 IO、跨平台抽象 |
| [jqlang/jq](https://github.com/jqlang/jq) | 36.7k | JSON 解析、过滤器、命令行工具设计 |
| [redis/redis](https://github.com/redis/redis) | 78.0k | 数据结构、网络模型、持久化、事件循环 |
| [curl/curl](https://github.com/curl/curl) | 43.9k | 协议实现、可移植性、错误处理、API 设计 |
| [git/git](https://github.com/git/git) | 64.7k | 对象存储、索引、命令分发、性能优化 |
| [nginx/nginx](https://github.com/nginx/nginx) | 34.5k | 事件驱动服务器、模块化、内存池 |
| [sqlite/sqlite](https://github.com/sqlite/sqlite) | 11.4k | 数据库引擎、B-Tree、SQL 执行、单文件数据库 |

读源码不要从头读到尾。选一个子系统，例如：

- `stb` 的动态数组或图像加载
- `libuv` 的 event loop
- `jq` 的 JSON parser
- `redis` 的 dict 或事件循环
- `curl` 的 URL 解析
- `git` 的对象存储

带着问题读，读完写笔记，最好再提一个 issue 或 PR。

---

## 6. 一条 12 周路线

| 周次 | 任务 | 产出 |
|---|---|---|
| 第 1–2 周 | CNote 或 Beej's Guide to C：基础语法、指针、数组、字符串 | 每天写小程序，覆盖指针和字符串 |
| 第 3–4 周 | 结构体、动态内存、文件 IO、多文件编译 | 一个带 Makefile 的多文件项目 |
| 第 5 周 | 数据结构：动态数组、链表、哈希表 | 自己实现并写测试 |
| 第 6 周 | Make/CMake + Unity/Criterion + gdb/valgrind/sanitizer | 规范的项目骨架和 CI |
| 第 7–8 周 | BuildYourOwnLisp | 一个可运行的 Lisp 解释器 |
| 第 9–10 周 | db_tutorial | 一个 SQLite 风格的小数据库 |
| 第 11–12 周 | acwj / os-tutorial / 嵌入式 RTOS 三选一 | 一个方向性项目 + 源码笔记 |

---

## 7. 学习原则与避坑

- C 没有类、没有 RAII、没有包管理器，资源管理全靠纪律；写完就要检查 `malloc/free` 是否配对。
- 不要用 `gets`，用 `fgets`；不要假设输入长度，所有缓冲区都要检查边界。
- 打开 `-Wall -Wextra -Werror`，再用 ASan/UBSan；很多“偶尔崩溃”都是未定义行为。
- 不要用“能跑”作为正确标准；C 的未定义行为可能今天正常、换编译器就崩。
- 不要一上来读 Linux 内核、Redis、Nginx 全量源码；先从 `stb`、`libuv`、`jq` 这种规模开始。
- 不要只刷 `TheAlgorithms/C`；算法是基本功，但不能替代工程能力。
- `CNote` 和 `0voice` 都未标许可证，适合本地学习，不要直接搬运到商业项目或付费课程。
- `TheAlgorithms/C` 最后更新在 2024 年；`chibicc` 最后更新在 2023 年，代码仍有学习价值，但要注意工具链变化。
- 嵌入式项目先固定一块板子和一套工具链，不要同时换芯片、RTOS 和 IDE。

---

## 8. 最后验收

学完这条路线，目标不是“看过多少教程”，而是拥有一个自己的 C 项目：

- [ ] 能用 Make 或 CMake 从零构建
- [ ] 有清晰的模块和头文件划分
- [ ] 有单元测试和 CI
- [ ] 能在 ASan/UBSan 下无报错运行
- [ ] 没有明显内存泄漏（valgrind 检查通过）
- [ ] 有 README、构建步骤和示例
- [ ] 至少完整做过一个解释器、数据库、编译器或 OS 方向的项目
- [ ] 至少读过并记录过一个开源 C 项目的子系统

这比收藏一堆 C 教程更接近真正的系统学习。

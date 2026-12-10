# probe-rs 使用说明

> 项目地址：<https://github.com/probe-rs/probe-rs>  
> 官网 / 文档：<https://probe.rs/>  
> 许可：MIT OR Apache-2.0  
> 文档基准：2026-11，官方文档与 master 分支（Cargo 版本 0.32.0）

---

## 1. probe-rs 是什么

probe-rs 是一套用 **Rust** 编写的嵌入式烧录与调试工具集，通过 SWD / JTAG 直接操作芯片的调试接口，完成烧写、复位、内存读写、断点调试和日志输出。

它由几部分组成：

| 组件 | 作用 |
|---|---|
| `probe-rs` | 主命令行工具，烧录、调试、GDB server、DAP server |
| `cargo-flash` | `cargo` 子命令，只负责烧录 |
| `cargo-embed` | `cargo` 子命令，烧录 + RTT 终端 |
| `probe-rs` 库 | 在 Rust 程序里直接控制探针和目标芯片 |
| VS Code 插件 | 基于 Debug Adapter Protocol 的图形化调试 |

几个关键定位：

- **不是只给 Rust 用的。** 官方明确说明：它可以运行任何能编译成目标芯片原生二进制的程序，包括 Ada、C、C++、Rust 或其他语言。
- **不依赖 GDB。** 原生支持烧录、RTT、defmt、DAP 调试；同时也提供 `probe-rs gdb`，供传统 GDB 工具链使用。
- **走调试口，不走 bootloader。** 不通过串口 ISP、USB DFU 或 U-Boot，因此不适合给瑞芯微、全志这类应用处理器烧系统镜像。
- **支持 ARM Cortex-M、RISC-V、Xtensa 三类架构**，内置数百个芯片型号的目标描述。

---

## 2. 能烧录什么程序

### 2.1 语言无关

烧录的是**编译后的机器码**，不是源码。只要工具链能产出目标架构的 ELF / HEX / BIN，就可以用 probe-rs：

- Rust
- C / C++
- Ada
- Zig
- 汇编
- 其他能生成标准目标文件的语言

Rust 的额外优势是生态集成更完整：

- `cargo run` 直接调用 `probe-rs run`
- `defmt` 日志解码
- RTT 终端
- `cargo-flash` / `cargo-embed`

C / C++ 用户同样可以使用：

- 烧录 `.elf` / `.hex` / `.bin`
- 用 `probe-rs gdb` 起 GDB server，再配合 `arm-none-eabi-gdb`、Keil、IAR、CLion 等
- 固件里集成 SEGGER RTT 后，也能用 probe-rs 看 RTT 日志

### 2.2 支持的文件格式

| 格式 | 说明 |
|---|---|
| ELF | 最常用，带地址和符号信息，推荐 |
| Intel HEX | 带地址信息，适合 Keil / IAR / 厂商工具链输出 |
| raw BIN | 纯二进制，必须用 `--base-address` 指定烧录起始地址 |

需要 RTT / defmt 日志或源码级调试时，优先使用 ELF，因为 HEX / BIN 不包含调试符号。

### 2.3 三个容易混淆的命令

| 命令 | 行为 |
|---|---|
| `probe-rs run` | 烧录 + 复位 + 运行，并接收 RTT / defmt 日志 |
| `probe-rs download` | 只把固件写入 Flash，不主动运行 |
| `probe-rs attach` | 不烧录、不复位，直接连接正在运行的目标，适合查看现场状态 |

---

## 3. 安装

### 3.1 官方安装脚本（Linux / macOS，推荐）

```bash
curl --proto '=https' --tlsv1.2 -LsSf \
  https://github.com/probe-rs/probe-rs/releases/latest/download/probe-rs-tools-installer.sh | sh
```

Windows PowerShell：

```powershell
irm https://github.com/probe-rs/probe-rs/releases/latest/download/probe-rs-tools-installer.ps1 | iex
```

### 3.2 用 cargo 安装

```bash
cargo install probe-rs-tools --locked
```

会同时安装 `probe-rs`、`cargo-flash`、`cargo-embed`。

Debian / Ubuntu / Deepin 等系统需要先装依赖：

```bash
sudo apt install -y pkg-config libudev-dev cmake git
```

Fedora / CentOS：

```bash
sudo dnf install libusbx-devel libudev-devel cmake git
```

### 3.3 Linux udev 规则（必须）

默认只有 root 能访问调试探针。安装 udev 规则后普通用户也能用：

```bash
sudo curl -L https://probe.rs/files/69-probe-rs.rules \
  -o /etc/udev/rules.d/69-probe-rs.rules

sudo udevadm control --reload
sudo udevadm trigger
```

如果仍然提示权限不足，把当前用户加入 `plugdev` 组：

```bash
sudo groupadd --system plugdev
sudo usermod -a -G plugdev $USER
```

重新登录后生效。

### 3.4 安装命令补全

```bash
probe-rs complete install
```

### 3.5 验证安装

```bash
probe-rs --version
probe-rs list
```

`probe-rs list` 能列出已连接的探针即表示安装和权限都正常。

---

## 4. 快速开始

### 4.1 查看探针和芯片

```bash
# 列出已连接的调试探针
probe-rs list

# 列出所有受支持的芯片系列和型号
probe-rs chip list

# 查看某个芯片的详细信息（Flash/RAM 地址、容量等）
probe-rs chip info STM32F407VGTx
```

芯片名必须和 `probe-rs chip list` 中的名称完全一致。

### 4.2 烧录并运行

```bash
probe-rs run --chip STM32F407VGTx firmware.elf
```

`run` 会完成：

1. 连接探针
2. 烧写 Flash
3. 复位并运行
4. 在当前终端显示 RTT / defmt 日志

### 4.3 只烧录

```bash
# ELF
probe-rs download --chip nRF52840_xxAA app.elf

# Intel HEX
probe-rs download --chip nRF52840_xxAA app.hex

# raw BIN，必须指定基地址
probe-rs download --chip RP2040 --base-address 0x10000000 app.bin
```

### 4.4 擦除、校验、复位

```bash
probe-rs erase  --chip STM32F407VGTx
probe-rs verify --chip STM32F407VGTx firmware.elf
probe-rs reset  --chip STM32F407VGTx
```

### 4.5 连接正在运行的目标

```bash
probe-rs attach --chip STM32F407VGTx
```

不烧录、不复位，适合排查已经跑飞或需要保留现场的程序。

### 4.6 给 C / C++ 用 GDB

终端 1，启动 GDB server（默认监听 `localhost:1337`）：

```bash
probe-rs gdb --chip STM32F407VGTx
```

终端 2，用任意 ARM GDB 连接：

```bash
arm-none-eabi-gdb firmware.elf
```

```gdb
target remote :1337
load
monitor reset
continue
```

### 4.7 查看目标信息

```bash
probe-rs info
```

会连接探针并自动识别芯片，显示芯片型号、核心、内存布局、探针信息等。

注意：`info` 会自动探测芯片，传入的 `--chip` 会被忽略。

---

## 5. 与 Cargo 集成

在项目的 `.cargo/config.toml` 中加入：

```toml
[target.thumbv7em-none-eabihf]
runner = "probe-rs run --chip STM32F407VGTx"
```

之后直接：

```bash
cargo run
```

等价于编译、烧录、复位、显示 RTT / defmt 日志。

也可以使用独立的 cargo 子命令：

```bash
cargo flash --chip STM32F407VGTx
cargo embed --chip STM32F407VGTx
```

- `cargo flash`：只烧录
- `cargo embed`：烧录并打开 RTT 终端，支持多通道

---

## 6. 支持的调试探针

| 探针 | 说明 |
|---|---|
| CMSIS-DAP / DAPLink | 所有符合 CMSIS-DAP 标准的探针都支持 |
| ST-Link | V2 固件 ≥ 2.26，V3 固件 ≥ 3.2 |
| SEGGER J-Link | 支持，但速度不如官方 J-Link 工具 |
| FTDI 系列 | FT232H、FT2232C/D/H、FT4232H；ESP-Prog、Olimex ARM-USB 等 |
| ESP32 内置 USB-JTAG | ESP32-C3（rev 0.3+）、C6、H2、S3 等 |
| Glasgow Interface Explorer | 需先用 Glasgow 工具配置引脚和电压 |
| Linux GPIO 模拟 SWD | `linuxgpiod`，仅 Linux，速率较低 |
| Linux SPI 模拟 SWD | `linuxspidevswd`，仅 Linux，速率可到 MHz 级 |

Windows 上 J-Link 和 FTDI 需要把驱动切换为通用 WinUSB（可用 J-Link Configurator 或 Zadig），切换后官方工具可能无法再使用同一探针。

---

## 7. 支持的芯片

内置目标描述按系列组织，当前仓库有 260 多个 target 描述文件，每个文件覆盖一个芯片系列。以下为常见系列，**具体型号以 `probe-rs chip list` 为准**。

### 7.1 ARM Cortex-M

**ST STM32**

- C0、C5
- F0、F1、F2、F3、F4、F7
- G0、G4
- H5、H7、H7RS
- L0、L1、L4、L5
- U0、U3、U5
- WB、WB0、WBA、WL
- N6

**Nordic**

- nRF51、nRF52、nRF53、nRF54L、nRF91

**Raspberry Pi**

- RP2040、RP235x

**NXP**

- LPC 系列
- MCX A / N 系列
- i.MX RT 系列
- S32K 系列

**Microchip**

- SAM D / E 系列
- PIC32CX 系列

**Silicon Labs**

- EFM32、EFR32 系列

**TI**

- MSPM0、MSP432
- CC13xx / CC26xx、CC23xx / CC27xx
- Tiva C、TMS570

**Renesas**

- RA0、RA2、RA4、RA6、RA8 系列

**Infineon**

- XMC1000、XMC4000
- PSOC 6、PSOC C3、PSOC E84
- TLE987x、TLE988x / TLE989x

**国产 / 兼容 MCU**

- GD32：F/E/C/H 系列、GD32VF103
- AT32F4
- CH32F、CH32L、CH32H、CH32X0
- HC32、PY32、N32、CW32、HK32、AIR32
- CIU32、CH570 / CH572 等

### 7.2 RISC-V

- WCH：CH32V003、CH32V00x、CH32V1、CH32V2 / CH32V3、CH32X0
- GigaDevice：GD32VF103
- Espressif：ESP32-C2、C3、C5、C6、C61、H2、H4、P4
- HPMicro：HPM5300
- SiFive：FE310、FU740
- Nuclei EvalSoC、OpenTitan
- SiFli：SF32LB52 / SF32LB58
- VORAGO：VA108xx / VA416xx

### 7.3 Xtensa

- ESP32
- ESP32-S2
- ESP32-S3

> Xtensa 目标只支持 JTAG，不支持 SWD。

### 7.4 少量 Cortex-A / R

- BCM2711 / BCM2712（树莓派 4 / 5）
- Zynq7000
- i.MX7ULP

这些目标主要用于裸机或底层调试，不是通用 Linux 调试器。

### 7.5 ESP32 系列专项

| 芯片 | 调试方式 |
|---|---|
| ESP32、ESP32-S2 | 需要外部 JTAG 探针（如 ESP-Prog） |
| ESP32-C3（rev 0.3+） | 可用芯片内置 USB-JTAG |
| ESP32-C6、H2、S3 | 可用芯片内置 USB-JTAG |
| ESP32-C2、C5、C61、H4、P4 | 以对应 target 和硬件调试接口为准 |

使用内置 USB-JTAG 时，开发板上通常有两个 USB 口：标 `USB` 的口用于 JTAG，标 `UART` 的口用于串口。

### 7.6 不支持或不在范围内的芯片

- AVR / Arduino Uno（ATmega328P 等）
- 8051
- 8 位 PIC
- ESP8266
- 没有 SWD / JTAG 调试接口的芯片
- 瑞芯微、全志等应用处理器（烧系统镜像请用 `rkdeveloptool`、`openixcli`、USB FEL 等）

---

## 8. 常用命令速查

| 命令 | 作用 |
|---|---|
| `probe-rs list` | 列出已连接的探针 |
| `probe-rs info` | 自动识别并查看探针和目标信息 |
| `probe-rs chip list` | 列出所有支持的芯片 |
| `probe-rs chip info <芯片>` | 查看芯片内存布局等 |
| `probe-rs run --chip <芯片> app.elf` | 烧录、复位、运行并显示日志 |
| `probe-rs download --chip <芯片> app.elf` | 只烧录 |
| `probe-rs download --chip <芯片> --base-address 0x... app.bin` | 烧录 raw BIN |
| `probe-rs verify --chip <芯片> app.elf` | 校验 Flash 内容 |
| `probe-rs erase --chip <芯片>` | 擦除 Flash |
| `probe-rs reset --chip <芯片>` | 复位目标 |
| `probe-rs attach --chip <芯片>` | 连接运行中的目标，不烧录不复位 |
| `probe-rs gdb --chip <芯片>` | 启动 GDB server，默认 `localhost:1337` |
| `probe-rs dap-server` | 启动 DAP server，供编辑器调试（默认 stdio，可加 `--port`） |
| `probe-rs serve` | 启动远程服务（需 `remote` feature） |
| `probe-rs complete install` | 安装 shell 补全 |

探针 / 连接相关参数（适用于 `run`、`download`、`attach`、`reset` 等命令）：

```bash
--probe <vid:pid:serial>      # 指定探针
--protocol swd|jtag           # 指定协议
--speed <kHz>                 # 指定 SWD/JTAG 速率
--connect-under-reset         # 复位状态下连接，适合跑飞的芯片
```

示例：

```bash
probe-rs run --chip STM32F407VGTx \
  --protocol swd --speed 1000 \
  --connect-under-reset firmware.elf
```

---

## 9. 限制与注意事项

1. **不是 bootloader 工具**
   probe-rs 通过 SWD / JTAG 直接访问芯片，不经过串口 ISP、USB DFU、U-Boot。芯片没有调试口就无法使用。

2. **需要目标描述和 Flash 算法**
   不在内置列表里的芯片，需要从 CMSIS-Pack 提取 target，或自己编写 flash algorithm。官方提供模板和自动测试框架。

3. **读保护会阻止连接**
   STM32 的 RDP、nRF 的 APPROTECT 等会使调试口不可用，需要先解锁或整片擦除。部分芯片解锁会清空全部 Flash。

4. **外置 Flash 支持有限**
   QSPI / 外部 Flash 的烧写取决于 target 描述和 flash loader，不是所有板子都能直接烧外置存储。

5. **Xtensa 只支持 JTAG**
   ESP32、ESP32-S2、ESP32-S3 不能用 SWD；ESP32 和 S2 还需要外部 JTAG 探针。

6. **RISC-V 体验因厂商而异**
   CH32V、GD32VF103 等有 target 描述，但断点、异常栈回溯、RTT 的成熟度不如 ARM。遇到问题可回退厂商官方工具（如 WCH-LinkE）。

7. **Windows 驱动冲突**
   J-Link、FTDI 切到 WinUSB 后，官方 J-Link / FTDI 工具可能无法使用同一探针，建议专用探针专用驱动。

8. **Linux 权限**
   必须安装 udev 规则，否则普通用户会遇到 `Permission denied` 或找不到设备。

9. **Infineon 设备有已知限制**
   官方文档单独列出了 Infineon 设备的限制，使用 PSOC / XMC / TLE 系列前建议先阅读。

---

## 10. 常见问题排查

### `probe-rs list` 看不到探针

- 换一根支持数据传输的 USB 线
- 确认探针固件版本（ST-Link V2 ≥ 2.26，V3 ≥ 3.2）
- Linux 检查 udev 规则和 `plugdev` 组
- Windows 检查设备管理器，必要时用 Zadig 安装 WinUSB
- 关掉可能占用探针的 IDE、OpenOCD、pyOCD、厂商工具

### `Permission denied` / `Failed to open probe`

```bash
sudo curl -L https://probe.rs/files/69-probe-rs.rules \
  -o /etc/udev/rules.d/69-probe-rs.rules
sudo udevadm control --reload
sudo udevadm trigger
```

然后重新插拔探针并重新登录。

### `chip not found` / 芯片名错误

```bash
probe-rs chip list | less
probe-rs chip info <完整型号>
```

必须使用列表中的完整名称，例如 `STM32F407VGTx`、`nRF52840_xxAA`、`RP2040`。

### 连接失败或目标跑飞

```bash
probe-rs run --chip <芯片> --connect-under-reset firmware.elf
```

必要时降低速率：

```bash
probe-rs run --chip <芯片> --speed 1000 firmware.elf
```

### 烧录成功但不运行

- 确认链接脚本的 Flash / RAM 地址与芯片一致
- 确认复位向量和启动文件正确
- 用 `probe-rs verify` 校验写入内容
- 检查是否有读保护、看门狗或时钟初始化问题

### ESP32 内置 USB-JTAG 无法识别

- 确认使用的是标 `USB` 的口，不是 `UART` 口
- ESP32-C3 需要 revision 0.3 及以上
- Windows 下如提示 `Could not find DeviceInterfaceGUIDs in registry`，用 Zadig 重装 WinUSB 驱动
- ESP32 / ESP32-S2 没有内置 USB-JTAG，需要外接 ESP-Prog 等探针

### RTT / defmt 没有输出

- 固件必须初始化 RTT 控制块；defmt 需要 Rust 侧正确配置
- 使用 ELF 而不是 HEX / BIN
- 确认 `probe-rs run` 没有被 `--connect-under-reset` 等参数影响
- 检查 RTT 缓冲区是否被固件覆盖或未启用

---

## 11. 参考链接

- 项目仓库：<https://github.com/probe-rs/probe-rs>
- 官网：<https://probe.rs/>
- 支持芯片查询：<https://probe.rs/targets>
- 安装文档：<https://probe.rs/docs/getting-started/installation/>
- 探针配置：<https://probe.rs/docs/getting-started/probe-setup/>
- CLI 文档：<https://probe.rs/docs/tools/probe-rs/>
- 调试器文档：<https://probe.rs/docs/tools/debugger/>
- CMSIS-Pack 与自定义 target：<https://probe.rs/docs/knowledge-base/cmsis-packs/>
- Infineon 已知限制：<https://probe.rs/docs/knowledge-base/infineon-known-limitations/>
- 故障排查：<https://probe.rs/docs/knowledge-base/troubleshooting/>
- Rust on ESP Book（probe-rs 章节）：<https://docs.espressif.com/projects/rust/book/getting-started/tooling/probe-rs.html>
- udev 规则文件：<https://probe.rs/files/69-probe-rs.rules>

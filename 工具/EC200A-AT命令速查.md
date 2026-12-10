# 移远 EC200A AT 命令速查（LTE Standard(A) 系列）

> 官方手册：`Quectel_LTE_Standard(A)系列_AT命令手册_V1.2.pdf`（与本文件同目录，206 页，适用 EC200A/EC200M/EC600M/EC800M/EG915N/EG950A 等）
> 手册在线地址：<https://forumschinese.quectel.com/uploads/short-url/5wnv1rfcZE9dpFGgmUup5Mkh2vb.pdf>
> 官网资料页：<https://www.quectel.com.cn/product/ec200a-series>
> 整理日期：2026-11-13

---

## 1. 基本信息

EC200A 是移远 LTE Cat.4 模组，AT 命令遵循 3GPP TS 27.007/27.005 + 移远扩展（Q 系列）。

**串口入口**（Linux 下 USB 枚举出 `/dev/ttyUSB0~3`，需要 option 驱动 `2c7c:0904`）：

| 端口 | 用途 |
|---|---|
| ttyUSB0~1 | 诊断/私有协议 |
| ttyUSB2 | 一般为 AT 命令口（以实测为准） |
| ttyUSB3 | ppp 拨号数据口 |

访问方式：`picocom -b 115200 /dev/ttyUSB2`（见本目录 picocom 使用说明），命令以回车结尾，返回 `OK` / `ERROR` / `+CME ERROR: <err>`。

**命令语法速记**：`AT+XXX=?` 测试（查取值范围）、`AT+XXX?` 查询当前值、`AT+XXX=<p>` 设置。

## 2. 通用命令

| 命令 | 作用 | 示例/备注 |
|---|---|---|
| `ATI` | 查询模组 ID 信息 | 返回 Manufacturer/Model/Revision |
| `AT+CGMR` | 固件版本 | 选固件升级包时用 |
| `AT+GSN` / `AT+CGSN` | 查询 IMEI | 15 位数字 |
| `AT&F` | 恢复出厂设置 | |
| `AT&W` | 保存当前配置 | |
| `ATZ` | 从用户配置文件还原 | |
| `ATE0` | 关回显（脚本里常用） | `ATE1` 开回显 |
| `AT+CFUN=<n>` | 功能模式 | `0` 最低功能（飞行）、`1` 全功能、`4` 飞行模式；改后 `AT+CFUN=1,1` 重启 |
| `AT+CMEE=<n>` | 错误码格式 | `1` 数字 CME ERROR，`2` 文字描述 |
| `AT+CSCS=<chs>` | TE 字符集 | 短信常用 `AT+CSCS="UCS2"` |

## 3. 网络与状态

| 命令 | 作用 | 示例/备注 |
|---|---|---|
| `AT+CSQ` | 信号强度 | `+CSQ: <rssi>,<ber>`；rssi 0–31：0 ≤ -113 dBm，31 ≥ -51 dBm，`99` 未知；一般 ≥15 可用 |
| `AT+QNWINFO` | 网络信息 | 返回制式（"FDD LTE"等）、频段、运营商 |
| `AT+COPS?` | 当前运营商 | `AT+COPS=?` 扫描全部运营商 |
| `AT+CREG?` | CS 域注册状态 | `<stat>`：0 未注册、1 已注册本地、2 搜索中、3 拒绝、4 未知、5 漫游 |
| `AT+CEREG?` | EPS(4G) 注册状态 | 同上 |
| `AT+CGREG?` | PS(GPRS) 注册状态 | 同上 |
| `AT+CEER` | 上一次错误原因 | 排查注册/挂断失败 |
| `AT+QLTS` | 网络同步时间 | |
| `AT+CTZU=1` | 自动更新时区 | |

## 4. (U)SIM 卡

| 命令 | 作用 | 备注 |
|---|---|---|
| `AT+CPIN?` | 查 SIM 状态 | `READY` 正常；`SIM PIN` 需 `AT+CPIN=xxxx` |
| `AT+CIMI` | 查 IMSI | |
| `AT+QCCID` | 查 ICCID | |
| `AT+QSIMDET=1,1` | 热插拔检测（使能+高电平插入） | 需硬件支持 USIM_DET 引脚 |
| `AT+QSIMSTAT=1` | 插拔状态 URC 上报 | |
| `AT+QINISTAT` | SIM 初始化进度 | |

## 5. 拨号上网（重点）

### 5.1 USB 网卡方式（ECM/RNDIS，推荐）

```at
AT+QCFG="usbnet",1        // 0=ECM(默认) 1=RNDIS 2=ECM+RNDIS混合
AT+CFUN=1,1               // 重启生效
AT+QCFG="nat",1           // 网卡 NAT 工作模式（默认 1）
AT+QNETDEVCTL=1,1,1       // 手动拨号：PDP 索引1、开始连接、开URC
AT+QNETDEVCTL?            // +QNETDEVCTL: 1,1,1,1  最后一位1=已连接
```

主机侧 `usb0` 起 DHCP（`udhcpc -i usb0`）即可上网。注意 EC200A 的 QuecPython 固件 + ECM 大流量下载有稳定性问题反馈（论坛 2025-10 案例），常规固件正常。

**AT+QNETDEVCTL 参数**（`AT+QNETDEVCTL=<type>,<cid>[,<URC_en>]`，查询多返回一个 `<state>`）：

| 参数 | 枚举值 | 含义 |
|---|---|---|
| `<type>` | 0 | 断开网卡连接 |
| | 1 | 仅连接网卡一次（手动拨号） |
| | 3 | 自动连接网卡（掉线自动重拨；此模式下参数自动保存） |
| `<cid>` | 1~15 | PDP 上下文索引（对应 `AT+CGDCONT` 定义的上下文号，一般用 1） |
| `<URC_en>` | 0 / 1 | 关闭 / 开启 URC `+QNETDEVSTATUS: <status>` 上报 |
| `<status>`（URC 与查询返回里） | 0 / 1 | 网卡与网络断开 / 已连接 |

> 例：`AT+QNETDEVCTL=3,1,1` = 开机自动拨号、走 PDP1、上报连接状态 URC；命令立即生效，最大响应时间 2 秒。

### 5.2 PPP 方式

```at
AT+CGDCONT=1,"IP","CMNET"   // 定义 PDP（移动 CMNET / 联通 3GNET / 电信 CTNET）
AT+CGATT=1                  // PS 域附着
AT+CGACT=1,1                // 激活 PDP
AT+CGPADDR                  // 查分配到的 IP
AT+QPPPDROP                 // 终止 PPP 连接
```

### 5.3 流量统计

```at
AT+QGDCNT?              // 查询累计上下行流量（字节）
AT+QGDCNT=0,0           // 清零
AT+QAUGDCNT=1           // 自动保存流量统计（掉电不丢）
```

## 6. 常用 AT+QCFG 扩展项

| 键 | 作用 | 取值 |
|---|---|---|
| `"usbnet"` | USB 网卡类型 | 0 ECM / 1 RNDIS / 2 混合 |
| `"nat"` | 网卡 NAT 模式 | 0 关 / 1 开 |
| `"nwscanmode"` | 网络制式 | 0 自动 / 1 GSM / 3 LTE（2 为 WCDMA） |
| `"nwscanseq"` | 搜索顺序 | 如 `030103` 先 LTE |
| `"servicedomain"` | 服务域 | 0 CS only / 1 CS+PS / 2 PS only |
| `"band"` | 频段掩码 | 位图 |
| `"airplanecontrol"` | W_DISABLE# 引脚控制飞行模式 | 0/1 |
| `"ims"` | IMS(VoLTE) 功能 | 0/1 |

> 注意：EC200A 暂不支持 URC 缓存 `AT+QCFG="urc/cache"`；多数 QCFG 修改后需 `AT+CFUN=1,1` 重启生效。

## 7. 短信（文本模式）

```at
AT+CMGF=1                    // 1=文本模式
AT+CSCS="UCS2"               // 中文短信用 UCS2
AT+CSCA="+8613800xxxxxx"     // 短信中心（一般 SIM 自动带）
AT+CMGS="10086"              // 发送：出现 > 后输内容，Ctrl+Z(0x1A) 结束
AT+CNMI=2,1                  // 新短信直接上报到终端（URC +CMT）
AT+CMGR=<idx>                // 读单条
AT+CMGL="ALL"                // 列出全部
AT+CMGD=<idx>                // 删除
AT+CPMS="SM","SM","SM"       // 存储位置：SM=SIM卡，ME=模组
```

## 8. 硬件相关

| 命令 | 作用 | 备注 |
|---|---|---|
| `AT+QPOWD=1` | 正常关机 | 输出 `POWERED DOWN` 后才可断电；`0` 立即关机 |
| `AT+CCLK?` | RTC 时间 | 格式 `"yy/MM/dd,hh:mm:ss±zz"` |
| `AT+QSCLK=1` | 使能睡眠模式 | 需配合 DTR |
| `AT+CBC` | 电池电压/电量 | |
| `AT+QADC=0` | 读 ADC 值 | |
| `+++` | 数据模式→命令模式 | 前后各静默 1 秒，`ATO` 返回数据模式 |
| `AT+IPR=115200` | 固定波特率 | 支持 0（自适应）及多种速率 |
| `AT+IFC=2,2` | 硬件流控 RTS/CTS | 默认 2,2 |

## 9. 网络故障分析与解决办法

### 9.1 故障定位流程（自上而下逐级排查）

```
AT 口无响应 ──→ 查串口/波特率/端口选择（见 §9.2）
     ↓ OK
AT+CPIN? 不是 READY ──→ SIM 链路问题（见 §9.3）
     ↓ READY
AT+CSQ 信号差（<10）──→ 天线/位置问题（见 §9.4）
     ↓ 信号正常
AT+CEREG? <stat>=2/3 ──→ 注不上网（见 §9.5）
     ↓ <stat>=1/5
AT+CGACT / AT+QNETDEVCTL 失败 ──→ 拨号失败（见 §9.6）
     ↓ 拨号成功
主机侧仍不通 ──→ USB 网卡/驱动问题（见 §9.7）
     ↓ 能通
频繁掉线 ──→ 休眠/心跳问题（见 §9.8）
```

### 9.2 AT 口无响应

| 检查项 | 命令/动作 | 说明 |
|---|---|---|
| 端口选对没有 | `ls -l /dev/ttyUSB*` | EC200A 枚举 4 个口，AT 口一般是 ttyUSB2/3；写进 ttyUSB0（诊断口）无响应 |
| USB 枚举 | `lsusb \| grep 2c7c` | 应看到 `2c7c:0904`；看不到查供电（峰值 2A，供电不足会反复掉枚举） |
| 波特率 | `AT+IPR?` | 默认 115200；若被改过且忘了，用 `AT+IPR=0` 自适应模式兜底 |
| ModemManager 抢占 | `sudo systemctl stop ModemManager` | 桌面系统必查 |
| 驱动 | `dmesg \| grep -i option` | 需 option 驱动认出 2c7c:0904，内核太老用手册《Linux USB Serial Option Driver》补 id |

### 9.3 SIM 相关故障

| 现象 | 排查 | 解决 |
|---|---|---|
| `+CPIN: SIM not inserted` | `AT+QCCID` 读 ICCID | 查卡座接触/卡方向；确认硬件用了 `AT+QSIMDET=1,1` 热插拔检测时 DET 引脚电平是否匹配（1=高电平插入有效，0=低电平） |
| `+CPIN: SIM PIN` | `AT+QPINC` 查剩余次数 | `AT+CPIN=<pin>` 解锁；锁死需 PUK（重试耗尽后只能找运营商） |
| `+CME ERROR: 13`（SIM failure） | 换卡交叉验证 | 卡损坏或卡槽供电异常；EC200A 支持 1.8V/3V 卡，检查 VDD 电平 |
| SIM 时好时坏 | `AT+QSIMSTAT=1` 开插拔 URC 观察 | 卡座虚焊/弹片压力不足，硬件问题 |

### 9.4 信号差

- `AT+CSQ`：rssi ≥20 良好，10–20 一般，≤10 弱信号，99 未知。**`99` 时先怀疑天线没接/天线断，而不是搜网问题**。
- `AT+QNWINFO` 看当前制式和频段，确认运营商在该区域有覆盖。
- 弱信号对策：换高增益外置天线、移到窗边/楼顶、`AT+QCFG="nwscanseq"` 锁定更强制式（弱 LTE 场景可锁 GSM：`AT+QCFG="nwscanmode",1`）。
- 天线安装检查：分集/主集别接反，IPEX 座子要听到"咔哒"。

### 9.5 注不上网（CEREG <stat>=2/3）

1. **看原因码**：`AT+CEER`（注册失败原因），配合 `AT+CMEE=2` 让报错显示文字。
2. **恢复搜网默认值**（最常见的"调乱了"场景）：
   ```at
   AT+QCFG="nwscanmode",0      // 自动搜网（可能被锁成 GSM/LTE）
   AT+QCFG="nwscanseq",020103  // 顺序改回自动
   AT+QCFG="servicedomain",1   // CS+PS（被锁成 PS-only 会影响注册）
   AT+CFUN=1,1                 // 重启生效
   ```
3. **手动锁网验证**：`AT+COPS=1,2,"46000",7`（锁移动 LTE；46001 联通/46011 电信），锁得上说明自动搜网逻辑问题，锁不上查覆盖。
4. **卡欠费/停机**：注册状态正常但 PS 域附不上，`AT+CGATT?` 返回 0 且 `AT+CGATT=1` 报错，典型欠费表现。
5. **漫游被禁**：境外/虚商卡检查 `AT+QCFG="roamserviceex"`。
6. **飞线/静电锁死**：以上全无效时 `AT+CFUN=0` → 等 5 秒 → `AT+CFUN=1` 冷重启协议栈，再不行断电重启（注意等 `POWERED DOWN`）。

### 9.6 已注册但拨号失败（PDP/激活阶段）

```at
AT+CGDCONT?                  // 1. 核对 APN
AT+CGDCONT=1,"IP","cmnet"    // 移动cmnet 联通3gnet 电信ctnet；物联卡APN问运营商
AT+CGATT?                    // 2. PS 域必须先附着（1）
AT+CGACT=1,1                 // 3. 手动激活看报错
AT+CGPADDR                   // 4. 拿到 IP 即成功
```

常见报错对照：

| 报错 | 原因 | 解决 |
|---|---|---|
| `+CME ERROR: 27/28/29` | APN 错 / 未知 PDP / 鉴权失败 | 核对 APN 三要素（APN/用户名/密码），物联卡常需鉴权：`AT+QICSGP=1,1,"apn","user","pwd",1` |
| `AT+CGACT` 返回 `ERROR` 但无 CME | 未附着或欠费 | 先 `AT+CGATT=1`；附不上查欠费 |
| `+CME ERROR: 103/106` | IP 会话未建立/网络拒绝 | 换 APN 或确认卡类型（专网卡不能访问公网） |

### 9.7 拨号成功但主机不通（USB 网卡场景）

1. **模组侧确认已连接**：`AT+QNETDEVCTL?` 返回末位 `1` 才是已连接；是 0 就 `AT+QNETDEVCTL=1,1,1` 重拨。
2. **主机拿到 IP 没有**：`ip addr show usb0`。没 IP → `udhcpc -i usb0`（busybox）或 `dhclient usb0`。
3. **usb0 没出现**：
   - 驱动没认出：`dmesg | grep -iE "ecm|rndis|qmi"`。ECM 需要 `cdc_ether`，RNDIS 需要 `rndis_host`，内核太老需移远 Gobinet/qmi_wwan 驱动。
   - 模式和驱动不匹配：`AT+QCFG="usbnet"` 查当前值（0=ECM/1=RNDIS），换一种模式 + `AT+CFUN=1,1` 重启常能解决。
4. **有 IP 但不通**：`ping <模组分到的网关IP>` 通而 ping 8.8.8.8 不通 → 模组 NAT/路由问题，检查 `AT+QCFG="nat",1`；ping IP 通而域名不通 → 主机 DNS 没配，`udhcpc` 默认会写 resolv.conf。
5. **QuecPython 固件注意**：QPY 固件 + ECM 大流量下载有模块复位的历史 bug，用常规 OpenCPU/标准 AT 固件，或升级最新版固件。

### 9.8 频繁掉线

| 原因 | 判断 | 解决 |
|---|---|---|
| 模组进睡眠没醒 | 掉线时 AT 口无响应 | `AT+QSCLK=0` 关睡眠，或保证 DTR 拉高；排查主机是否误拉 DTR |
| 弱信号切换 | 掉线前后 `AT+CSQ` 波动大 | 见 §9.4 改善信号 |
| 运营商空闲回收 | 长时间无数据后断 | 应用层加心跳（TCP keepalive 或私有心跳包，<60s 间隔） |
| 供电不足发射瞬间掉压 | 掉线伴随 USB 断开重枚举（dmesg 可见） | 加大电源储能电容，供电按峰值 2A 设计 |
| 流量耗尽 | `AT+QGDCNT?` 流量异常增长 | 物联卡查余额；顺手 `AT+QAUGDCNT=1` 掉电保存统计 |

### 9.9 常用 CME ERROR 速查

| 码 | 含义 | 码 | 含义 |
|---|---|---|---|
| 3 | 操作不允许（欠费/功能未开常见） | 13 | SIM 卡故障 |
| 4 | 操作不支持 | 10 | SIM 未插入 |
| 11 | SIM 需 PIN | 100 | 未知错误 |
| 27 | APN 错误 | 103 | IP 会话未建立 |
| 28 | 无效 PDP 地址 | 106 | 网络拒绝（IP 未分配） |

> 完整表见 PDF 第 12.5 章（CME，p187）/ 12.6 章（CMS 短信类，p189）/ 12.9 章（CEER 扩展原因，p199）。日常调试建议先 `AT+CMEE=2` 直接看文字。

## 10. 手册章节索引（PDF 页码）

| 章节 | 内容 | 页码 |
|---|---|---|
| 1 | 引言（语法、端口、URC） | 12 |
| 2 | 通用命令（ATI/CFUN/CMEE…） | 16 |
| 3 | 串口控制（IFC/IPR） | 35 |
| 4 | 状态控制（QCFG/QINDCFG） | 39 |
| 5 | (U)SIM 卡命令 | 66 |
| 6 | 网络服务（COPS/CSQ/QNWINFO…） | 81 |
| 7 | 呼叫相关 | 95 |
| 8 | 电话本 | 107 |
| 9 | 短消息 | 114 |
| 10 | 分组域（拨号/QNETDEVCTL/QGDCNT） | 143 |
| 11 | 硬件相关（QPOWD/CCLK/睡眠） | 175 |
| 12 | 附录（CME/CMS 错误码、URC 汇总） | 180 |

---

## 11. 用 microcom 发 AT 命令

`microcom` 是 busybox 内置的多功能命令（本机无独立版，嵌入式板上基本都是 busybox 自带），比 picocom 更轻量，适合板子上临时发 AT：

```bash
# 用法：microcom [-d 延迟ms] [-t 超时ms] [-s 波特率] [-X] /dev/ttyUSBx
busybox microcom -s 115200 /dev/ttyUSB2
```

- `-s 115200`：设置串口波特率（EC200A 默认 115200）
- `-t 5000`：终端和串口都静默 5 秒后自动退出（脚本里很有用，交互时不加）
- `-X`：禁用 NUL 和 Ctrl-X 的特殊含义（透传二进制数据时加）
- `-d 100`：每个字节发送前等 TTY 输出最多 100ms（老板子驱动不稳时加）

交互示例：

```
$ busybox microcom -s 115200 /dev/ttyUSB2
ATI
Quectel
EC200A
Revision: EC200ACNLAR01A08M16_...

OK
```

**退出方式**：按 `Ctrl-X` 后 1 秒内再按 `x`（这是 busybox microcom 的转义序列；加了 `-X` 参数后 Ctrl-X 失效，只能靠 `-t` 超时退出）。

> 对比 picocom：picocom 退出是 `Ctrl-A Ctrl-X`，且本机已有独立版（见同目录 picocom 使用说明）。桌面调试用 picocom，板上用 busybox microcom。

## 12. 纯 Shell 发 AT 命令

不装任何工具，直接把 `/dev/ttyUSBx` 当文件读写。命令必须以 `\r`（CR）结尾，不是 `\n`。

### 12.1 基础准备（先设串口，只做一次）

```bash
stty -F /dev/ttyUSB2 115200 raw -echo -crtscts
```

### 12.2 发命令 + 收响应（两条命令）

```bash
cat /dev/ttyUSB2 &                # 先挂后台读响应
echo -e 'ATI\r' > /dev/ttyUSB2    # 再发命令，\r 结尾
# 看完输出后：kill %1
```

### 12.3 一次性查询（单行版）

```bash
printf 'AT+CSQ\r' > /dev/ttyUSB2 & timeout 2 cat /dev/ttyUSB2
```

### 12.4 交互透传（装了 socat 时）

```bash
socat - /dev/ttyUSB2,b115200,raw,echo=0,crtscts=0   # Ctrl-C 退出
```

### 12.5 注意事项

- **选对 AT 口**：EC200A USB 枚举出 ttyUSB0~3，AT 口一般是最末一个（实测确认），写错口（如 PPP 数据口）不会有响应。
- **ModemManager 抢占**：桌面 Linux 的 ModemManager 会自动打开串口干扰 AT 交互，调试前先停掉：
  ```bash
  sudo systemctl stop ModemManager
  ```
- **端口互斥**：一个串口同一时间只能被一个进程打开读写，microcom 和后台 cat 不要同时用。

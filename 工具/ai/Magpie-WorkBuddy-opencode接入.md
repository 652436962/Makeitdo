# Magpie × WorkBuddy × opencode 接入文档

> 更新日期：2026-11-27（15:40 复核）  
> 机器：lechi-PC（Linux / Deepin）  
> 账号：WorkBuddy 国内版，个人 Free plan（昵称 `freeor🤔`）

---

## 1. 当前状态

| 项目 | 状态 |
| --- | --- |
| Magpie | 0.1.4936，二进制 `~/Documents/appimage/magpie-linux-amd64` |
| 网关地址 | `http://127.0.0.1:3425/v1`（仅本机） |
| 插件 | `@magpie-community/opencode-workbuddy-auth@0.2.42` |
| 登录 | 国内版 `workbuddy` 已登录（浏览器 OAuth） |
| 模型 | WorkBuddy 全部 **17 个**模型已出现在 opencode |
| opencode 默认模型 | `magpie/workbuddy/hy4flash-free`（免费） |
| 免费过滤 `free_only` | **关**（全部模型可用，除免费模型外会消耗积分） |
| 自动签到 | 开，每天 **09:00**（今天已领 +100） |
| 开机自启 | 开（托盘模式，`Exec` 指向当前二进制路径） |
| 额度 | 500 / 500 credits（Free plan）+ 额外 **145.05** / 1950，合计 645.05 / 2450；周一 23:59 重置 |
| 当日用量 | 134K tokens · 68 次调用 · ≈$0.052 · 7.65 credits（复核时点） |

---

## 2. 架构

```text
opencode  ──OpenAI 兼容请求──▶  Magpie 网关 127.0.0.1:3425/v1
                                    │
                                    │  workbuddy 插件（登录 / 续期 / 签到 / 免费过滤）
                                    ▼
                               copilot.tencent.com/v2  （WorkBuddy 国内版）
```

- opencode 只认识 Magpie 这一个 provider（`magpie`），模型 ID 形如 `workbuddy/<model>`。
- WorkBuddy 账号的登录、续期、签到都在 Magpie 插件里做，opencode 不接触账号凭据。
- Magpie 同时兼容 OpenAI Chat / Anthropic Messages / Gemini 协议；opencode 走 OpenAI 兼容。

---

## 3. 从零复现步骤

Magpie 不在 PATH 里，下文用变量代替：

```bash
M=~/Documents/appimage/magpie-linux-amd64
```

### 3.1 安装插件

```bash
$M plugin add workbuddy
```

安装后插件提供两组 provider：

- `workbuddy` —— WorkBuddy 国内版，`https://copilot.tencent.com/v2`，17 个模型，有每日签到。
- `workbuddy-ai` —— WorkBuddy 国际版，`https://www.workbuddy.ai/v2`，16 个模型，无签到。

### 3.2 登录 workbuddy（国内版）

```bash
$M plugin login workbuddy
```

三种方式：

1. `WorkBuddy account (browser)` —— 浏览器授权（**当前使用**）
2. `WorkBuddy desktop's sign-in` —— 读取桌面版登录态
3. `WorkBuddy API key` —— 用 `www.workbuddy.cn/profile/keys` 的 Key

> 注意：WorkBuddy 5.6+ 桌面版把登录态加密了，Magpie 读不了（报 “keeps its sign-in encrypted”），所以本机走的是浏览器 OAuth。授权完成后终端会显示 `✓ signed in to WorkBuddy`。

### 3.3 接入 opencode

```bash
$M opencode workbuddy/hy4flash-free        # 默认模型
$M opencode small workbuddy/hy4flash-free  # 轻量任务 / 会话标题
```

Magpie 会写入 `~/.config/opencode/opencode.json`：

```json
{
  "model": "magpie/workbuddy/hy4flash-free",
  "agents": {
    "title": { "model": "magpie/workbuddy/hy4flash-free" }
  },
  "providers": {
    "magpie": {
      "name": "magpie",
      "package": "aisdk:@ai-sdk/openai-compatible",
      "settings": {
        "apiKey": "magpie",
        "baseURL": "http://127.0.0.1:3425/v1"
      }
    }
  }
}
```

> 该文件里还有 MCP 配置和 GitHub Token，属于敏感文件，不要公开分享。

### 3.4 验证

```bash
# 网关模型列表（应返回 17 个 workbuddy/*）
curl -s --noproxy '*' http://127.0.0.1:3425/v1/models \
  -H 'Authorization: Bearer magpie'

# opencode 看到的模型
opencode models | grep workbuddy

# 实际跑一次
opencode run -m magpie/workbuddy/hy4flash-free "只回复 OK"
```

---

## 4. 免费模型与全部模型

### 4.1 开关

插件选项 `free_only`：

```bash
# 只暴露免费模型（推荐日常使用，防止误扣积分）
$M plugin options workbuddy '{"free_only":true}'

# 暴露全部模型（当前状态）
$M plugin options workbuddy '{"free_only":false}'
```

**重要：用 CLI 改完必须重载插件，网关才会生效。**

```bash
$M plugin off workbuddy && $M plugin on workbuddy
```

> 实测：只改选项不重载时，网关仍返回旧的 17 个模型；重载后才按 `free_only` 过滤。

`free_only` 的作用：

- 打开时：`/v1/models` 只列免费模型；对计费模型的请求在网关处直接 404 拒绝，不发送、不扣积分。
- 关闭时：全部模型可见、可用，计费模型消耗账号 credits。

另一个选项 `hide_dsh`（当前 **开**）：隐藏 DeepSeek Harness 的名称（模型改名展示），不影响可用性。

### 4.2 模型清单

| 模型 ID | 名称 | 上下文 | 最大输出 | 计费（rate） |
| --- | --- | ---: | ---: | ---: |
| `workbuddy/auto` | Auto（自动路由） | 256K | 32K | 0 |
| `workbuddy/hy4std` | Hy4 | 960K | 64K | 0.29 |
| `workbuddy/hy4flash-free` | Hy4 flash（免费） | 960K | 64K | **0（免费）** |
| `workbuddy/hy4flash` | Hy4 flash | 960K | 64K | 0.03 |
| `workbuddy/deepseek-v4.1-flash` | DeepSeek-V4.1-Flash | 1M | 128K | 0.11 |
| `workbuddy/deepseek-v4-pro` | DeepSeek-V4-Pro | 1M | 128K | 0.51 |
| `workbuddy/glm-5.4` | GLM-5.4 | 1M | 32K | 0.69 |
| `workbuddy/glm-5.3` | GLM-5.3 | 1M | 64K | 0.69 |
| `workbuddy/glm-5.3-flash` | GLM-5.3-Flash | 1M | 131K | 0.08 |
| `workbuddy/glm-5.2` | GLM-5.2 | 1M | 64K | 0.79 |
| `workbuddy/kimi-k3.1-pro` | Kimi-K3.1-Pro | 1M | 32K | 0.97 |
| `workbuddy/kimi-k3-1` | Kimi-K3 | 1M | 32K | 1.62 |
| `workbuddy/kimi-k2.8-preview` | Kimi-K2.8-Preview | 1M | 64K | 0.77 |
| `workbuddy/minimax-m3.1-flash` | MiniMax-M3.1-Flash | 1M | 128K | 0.08 |
| `workbuddy/mimo-v2.6-pro` | Xiaomi MiMo-V2.6-Pro | 1M | 128K | 0.13 |
| `workbuddy/space-bunny` | Space-Bunny | 1M | 128K | 0.08 |
| `workbuddy/step-5-preview` | Step-5-Preview | 1M | 64K | 0.33 |

> rate 是插件展示的计费倍率，单位为 0 表示免费；实际扣费以 `magpie usage` 为准。  
> 全部模型都支持工具调用；`auto` 由 WorkBuddy 侧路由，具体落到哪个模型由服务端决定。

### 4.3 国际版 workbuddy-ai（可选）

国际版有 16 个模型（GPT-5.5、GPT-5.3-Codex、Gemini 3.1 Pro、GLM-5.3、Kimi-K3、MiniMax-M3 等），但**本机尚未登录**，因此还没出现在 opencode。

```bash
$M plugin login workbuddy-ai
```

登录方式：浏览器授权，或填 `www.workbuddy.ai/profile/keys` 的 API Key。登录并重载插件后，这 16 个模型会自动出现在 opencode 的模型列表里。

---

## 5. 命令速查

```bash
M=~/Documents/appimage/magpie-linux-amd64

# 模型
$M models                       # 全部可用模型
$M models workbuddy             # 只看 WorkBuddy
opencode models | grep workbuddy

# opencode
$M opencode                              # 查看当前配置
$M opencode workbuddy/glm-5.3            # 改默认模型
$M opencode small workbuddy/hy4flash-free
$M opencode default                      # 移除 Magpie，恢复 opencode 原配置

# 账号 / 额度 / 签到
$M accounts
$M quota workbuddy
$M accounts checkin                      # 立即签到
$M settings set workbuddyCheckin on|off
$M settings set checkinAt 09:00

# 网关 / 日志 / 状态
$M status
$M healthcheck
$M log -n 100
$M usage today

# 插件
$M plugin list
$M plugin off workbuddy && $M plugin on workbuddy   # 重载（改选项后必做）
$M plugin options workbuddy                          # 查看当前选项
```

---

## 6. 自动签到

### 6.1 配置

```bash
$M settings set workbuddyCheckin on     # 打开 WorkBuddy 每日签到
$M settings set checkinAt 09:00         # 每天 09:00（本机时区）
```

- `checkinAt` 格式：`HH:MM`，也可写 `09:00+08:00` 指定时区。
- 每个账号每天只签一次；今天手动执行返回 `✓ checked in today +100 · already`，说明已领过 +100。
- 只有国内版 `workbuddy` 有签到接口（`/v2/billing/meter/daily-checkin`）；国际版 `workbuddy-ai` 没有。
- 签到给的是 **额外积分（extra credits）**，与免费模型 `hy4flash-free` 互不影响。

### 6.2 前提

签到由 Magpie 调度，**到点时 Magpie 必须在运行**：

- 已设置开机自启（托盘模式）：`$M autostart on`
- 自启项：`~/.config/autostart/magpie.desktop`，其中 `Exec` 写死了当前二进制路径。**如果移动了二进制，需要重新执行 `autostart on`。**
- 如果 09:00 时电脑没开或网关没运行，这一次可能错过；开机后执行 `$M accounts checkin` 补领。

---

## 7. 常见问题

**Q1：opencode 报 404 / model not found，提示 “not available while Free models only is on”**  
说明 `free_only` 开着，选了计费模型。要么换 `workbuddy/hy4flash-free`，要么关闭过滤：

```bash
$M plugin options workbuddy '{"free_only":false}'
$M plugin off workbuddy && $M plugin on workbuddy
```

**Q2：改了 `plugin options` 但模型列表没变化**  
必须重载插件：`$M plugin off workbuddy && $M plugin on workbuddy`。网关在启动时读取选项，CLI 改完不会自动热加载。

**Q3：桌面版登录态读不了**  
WorkBuddy 5.6+ 加密了登录文件（`workbuddy-desktop.info`），Magpie 无法解密。改用浏览器 OAuth 或 API Key。

**Q4：opencode 连不上 / 请求超时**  
确认网关在跑：

```bash
$M status
$M healthcheck
```

网关只在 `127.0.0.1:3425` 监听；如果设备开了全局代理，确保 `127.0.0.1` 在 `NO_PROXY` 里。

**Q5：积分消耗怎么看**  
`$M usage today`、`$M usage --csv`、`$M quota workbuddy`。opencode 的会话也可以在 `$M sessions` 里看到花费。

**Q6：想加其他厂商（DeepSeek、Kimi、Claude 等）**  
用 `$M provider add <preset> <key>` 或对应插件的 `plugin login`，加完后它们会自动出现在 opencode 的模型列表里，无需再改 opencode 配置。

---

## 8. 回滚 / 卸载

```bash
# 让 opencode 脱离 Magpie（恢复 Magpie 接管前的配置）
$M opencode default

# 手动恢复配置备份
cp ~/.config/opencode/opencode.json.bak-magpie-20261127-144843 \
   ~/.config/opencode/opencode.json

# 移除插件
$M plugin rm workbuddy

# 完全卸载 Magpie（先断开所有 agent）
$M uninstall --yes
```

Magpie 接管前已备份：`~/.config/opencode/opencode.json.bak-magpie-20261127-144843`。

---

## 9. 安全说明

- Magpie 网关只监听 `127.0.0.1`，不要随意用 `--lan` 暴露到局域网；对外提供服务时用 `gateway-key` 管理密钥与限额。
- opencode 配置里的 `apiKey: "magpie"` 只是本地网关的占位 Key，不是真实凭据。
- WorkBuddy 的 access/refresh token 保存在 Magpie 自己的 `plugin-auth.json`（权限 0600），不在 opencode 配置里。
- `~/.config/opencode/opencode.json` 同时含 MCP 的 GitHub Token，务必当作敏感文件管理，不要提交到公开仓库。

---

## 10. 验证记录（2026-11-27）

- `magpie plugin login workbuddy` → `✓ signed in to WorkBuddy`，账号 `freeor🤔`。
- `curl http://127.0.0.1:3425/v1/models` → 17 个 `workbuddy/*` 模型。
- `opencode models | grep workbuddy` → 17 个 `magpie/workbuddy/*`。
- `opencode run -m magpie/workbuddy/hy4flash-free "只回复两个字：OK"` → 输出 `OK`，退出码 0。
- `free_only` 开启时请求 `workbuddy/glm-5.3` → HTTP 404，提示计费模型被拒；关闭后恢复可用。
- `magpie accounts checkin` → `✓ WorkBuddy freeor🤔 checked in today +100 · already`。

### 复核记录（2026-11-27 15:40）

- 网关运行中：`magpie 0.1.4936 · 127.0.0.1:3425`（pid 2605005，托盘模式）。
- 插件仍为 `@magpie-community/opencode-workbuddy-auth@0.2.42`（运行时 Bun 1.4.2 → 1.4.5 已自动升级）。
- `/v1/models` 复查 → 仍是 17 个 `workbuddy/*`；`free_only` 仍为关，`hide_dsh` 为开。
- 额度复查：500 / 500 + 额外 145.05 / 1950（当日已消耗 7.65 credits，全部来自 OpenCode 的 64 次调用）。
- opencode 默认模型仍为 `magpie/workbuddy/hy4flash-free`，title agent 同。
- 签到今天已由 09:00 定时任务领取（+100）。

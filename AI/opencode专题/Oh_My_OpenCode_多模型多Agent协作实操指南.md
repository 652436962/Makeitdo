# Oh-My-OpenCode 多模型 +多 Agent 协作实操指南

> **原文链接**：[https://www.xmsumi.com/detail/2308](https://www.xmsumi.com/detail/2308)


在前一篇文章里，我已经分享了 OpenCode 的多模型接入配置实操。

[把 OpenCode 的多模型Agent用明白，OpenCode 的模型配置指南](https://www.xmsumi.com/detail/2275)

多模型配置成功之后，接下来才是重头线了：

都知道 OpenCode + Oh-My-OpenCode 的最强组合，这里面最重要的原因其实就是 Oh-My-OpenCode 支持 多 Agent 协作的能力。

这篇文章主要分享Oh-My-OpenCode的Agent 实际使用的实操指南

### 什么是 Oh-My-OpenCode？

Oh-My-OpenCode 是一个运行在 OpenCode 之上的插件，用来增强 OpenCode 的 Agent 能力，主要做几件事：

- 支持多个 Agent 分工协作
- 支持异步SubAgent 并行执行
- 内置一套 Agent、工具和模型组合
- 与 Claude Code 的使用方式保持兼容

装上之后，**让 OpenCode 支持多 Agent 协作，而不是只做单轮对话**，可以同时调度多个 Agent 参与同一个任务。

### 安装前准备

#### 确认 OpenCode 已安装

如果你还没安装 OpenCode，可以先按前面的教程。

[OpenCode 快速入门最佳实践](https://www.xmsumi.com/detail/2268)

[手把手教你快速入门OpenCode + GLM-4.7 + Oh-My-Opencode + Skills 安装配置与高效使用指南](https://www.xmsumi.com/detail/2252)

![](https://www.xmsumi.com/storage/picture/20260116/16375330b177f22371e5b6a490204185.png)

#### 准备至少一个模型

Oh-My-OpenCode 不限制模型来源，但在安装和使用过程中，至少需要一个可用的模型

最多能多个，这样不同的任务可以调度不同的模型。

我的常用搭配：

- 日常任务：GLM-4.7（智谱官方订阅量大不受限）
- 关键时刻：GPT-5.2/Claude-4.5（如果是接口，省着点用）
- 视觉 / 前端：Gemini（消耗不大，可以接受）

#### 安装 Oh-My-OpenCode

最简单的方式是使用交互式安装命令：

```
bunx oh-my-opencode install
```

如果系统中没有 bunx，或者遇到路径问题，

![](https://www.xmsumi.com/storage/picture/20260116/16420773f4d3cc87ae922f5c09605258.png)

可以用：

```
npx oh-my-opencode install
```

![](https://www.xmsumi.com/storage/picture/20260116/164210c9efda46f33f9b194c5d700804.png)

安装过程中，终端会让你选择：

- 启用哪些模型（Claude / ChatGPT / Gemini）
- 是否开启 Agent 相关能力
- 登录和授权方式

按提示一步步完成即可。

#### 安装完成后如何确认是否生效

安装结束后，我做的第一件事是检查配置文件：

```
cat ~/.config/opencode/opencode.json
```

重点看两点：

- 是否出现 oh-my-opencode 相关配置
- 是否有新增的 Agent 或插件字段

如果这里已经写入，说明插件已经被 OpenCode 加载。

### Oh-My-OpenCode Agent 的模型分工

| Agent | 模型 | 用途 |
|---|---|---|
| Sisyphus | GLM-4.7 | 日常开发 |
| librarian | GLM-4.7 | 代码研究、外部搜索 |
| Oracle | GPT-5.2 | 架构和复杂问题 |
| explore | Gemini 3 Flash | 代码库快速搜索 |
| frontend-ui-ux-engineer | Gemini 3 Pro | UI / UX |
| document-writer | GLM-4.7 | 文档写作 |
| multimodal-looker | Gemini 3 Pro | 多模态分析 |

下面是我在用的一份配置示例：

```
{
  "$schema": "https://raw.githubusercontent.com/code-yeongyu/oh-my-opencode/master/assets/oh-my-opencode.schema.json",
  "agents": {
    "Sisyphus": {
      "model": "zhipuai-coding-plan/glm-4.7",
      "comment": "主协调器，日常开发"
    },
    "librarian": {
      "model": "zhipuai-coding-plan/glm-4.7",
      "comment": "代码研究、外部搜索"
    },
    "explore": {
      "model": "google/antigravity-gemini-3-flash",
      "comment": "代码库快速搜索"
    },
    "oracle": {
      "model": "openai/gpt-5-2 (high)",
      "comment": "架构和复杂问题"
    },
    "frontend-ui-ux-engineer": {
      "model": "google/antigravity-gemini-3-pro-high",
      "comment": "UI、UX前端相关任务"
    },
    "document-writer": {
      "model": "zhipuai-coding-plan/glm-4.7",
      "comment": "文档写作"
    },
    "multimodal-looker": {
      "model": "google/antigravity-gemini-3-pro-high",
      "comment": "视觉内容分析"
    }
  }
}
```

配置成功就是这样的

![](https://www.xmsumi.com/storage/picture/20260116/1642161236c1878a9d1fccc76ca08545.png)

#### 如何调用agents？

直接@调用特定Agents

```
@oracle 请先设计整体微服务架构图和数据库 schema
@librarian 请搜索项目中所有与支付相关的代码，总结现有逻辑和潜在风险
@frontend-ui-ux-engineer 请实现一个现代的响应式侧边栏，支持折叠和动态路由
```

### 总结

为什么很多用过 OpenCode + Oh-My-OpenCode 都说强？

因为真正拉开效率差距的，并不是模型本身，而是把它们组织起来。

当不同 Agent 各自负责擅长的任务，OpenCode 才不再只是一个对话工具，而是变成了一套可协作、可扩展的工作方式。

多模型只是基础，多 Agent 才是关键。

我建了一个AI开发交流群，欢迎一起讨论创意和AI开发

![](https://www.xmsumi.com/storage/picture/20260116/150548798eeac6596bc1467d37106771.png)


---

*原文链接：[https://www.xmsumi.com/detail/2308](https://www.xmsumi.com/detail/2308)*

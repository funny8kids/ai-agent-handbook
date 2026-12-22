---
tags: [frontier, models, agents, 2026]
type: index
status: published
updated: 2026-12-22
review_by: 2027-03-22
---

# 18 2026 前沿 · 本章导读

{% hint style="info" %}
**一句话**：2026 年的竞争焦点已从「单模型分数」转向「模型 + 托管 harness + 沙箱 + 企业治理」；本章保留 2026-09 的模型地图，并用两篇 Q4 专题补齐 10–12 月的代际变化（GPT-6.3 Astra、Claude Fable 5.2 / Opus 5.6、Gemini 4 系列、MCP 2026-07-28、A2A 1.0）。
{% endhint %}

## 为什么要单独开这一章

01–17 章讲的是**原理与工程骨架**（循环、协议、记忆、评估、基础设施）。这些骨架稳定，但**模型名、产品名、基准代际**每季度都在换。把易变的前沿内容集中在本章，正文知识页只需链接过来，不必整本追改。

写这一章起于 2026-09-12，下表随前沿补记（最近一次 2026-12-22）：

| 时间 | 事件 | 对 Agent 工程的含义 |
|---|---|---|
| 2026-07-24 | Claude Opus 5 | 长时程 Agent 的 Opus 档 |
| 2026-08-27 | Anthropic Model Hardware Standard 研究预览 | Agent 安全操作实体设备的共享规范 |
| 2026-09-01 | Claude Fable 5.1 / Mythos 5.1 | 编码与知识工作新前沿；缓存读降价 |
| 2026-09-09 | **GPT-6 Astra** | computer use / 浏览 / 科研 / 网安 SOTA |
| 2026-09-10 | **OpenAI Agents API** 公测 | 托管 Codex harness：压缩、tool search、子 Agent |
| 2026-09-10 | GPT-Live-1 API | 实时语音 Agent 运行时 |
| 2026-09-15 | **TypeSafe AI 发布 Jev（System One 模型）** | 不生成文字、只输出带置信度的类型化决策；Agent 的高频判定节点从此不必再用贵模型抽检 |
| 2026-10-13 | Gemini 4 Argon 全面开放 | 1M 上下文旗舰进入 API；长时程任务与工具链并行推进 |
| 2026-11-09 | Claude Fable 5.2 / Mythos 5.2 | 同底模双防护档；价格降到 $8/$40，长任务成本继续下探 |
| 2026-11-10 | Gemini 4 Carbon 正式开放 | 面向长时程、网安、科研与复杂知识工作；引入价 $2/$10 |
| 2026-12-11 | **GPT-6.3 Astra** | 代码、视觉设计与音视频理解升级；persistent mode 可连续工作数小时 |
| 2026-12-14 | DeepSeek V4.1 Flash 1214 | MIT 权重、1M 上下文、并行工具调用与后台 Computer Use |
| 2026-12-15 | Gemini Decision 2 · Nemotron 3.5 Decision 8B | 「不生成文本、直接打分」的决策模型形成闭源 API 与开放权重两条路线 |
| 2026-12-18 | Gemini Helium · OpenAI Agents SDK 0.28.0 | 高频与子 Agent 继续压价；SDK 内建可选 A2A 客户端与本地 MCP 逐 Agent 审批 |
| 2026-12-21 | Claude Opus 5.6 / Sonnet 5.6 | 长时程编码与视觉空间升级；Sonnet 5.6 成为 claude.ai 免费档默认 |

## 本章地图

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F0EAFB","primaryBorderColor":"#6D28D9","primaryTextColor":"#1F2937","secondaryColor":"#DFD0F7","tertiaryColor":"#F9F6FD","lineColor":"#AF89EA","actorBkg":"#F3EEFC","actorBorder":"#6D28D9","actorTextColor":"#1F2937","signalColor":"#9969E4","noteBkgColor":"#E5D8F8","noteBorderColor":"#6D28D9","noteTextColor":"#1F2937","labelBoxBkgColor":"#F0EAFB","labelBoxBorderColor":"#6D28D9"}}}%%
flowchart LR
  A[18 前沿] --> B[模型<br/>GPT-6 Astra<br/>Claude Fable/Opus]
  A --> C[运行时<br/>Agents API<br/>Claude Agent SDK]
  A --> D[分类学<br/>模型原生<br/>vs 自建 harness]
  A --> E[产品<br/>通用 Agent<br/>/语音 Agent]
  A --> F[协议栈<br/>MCP+A2A+AG-UI<br/>+agents.md/Skills]
```

*《图：五个平铺分支无先后（模型、运行时、分类学、产品、协议栈），但「模型原生 vs 自建 harness」的分叉决定前两项怎么选》*

| 页面 | 读完你能 |
|---|---|
| [2026 前沿模型地图](frontier-models-2026.md) | 说清 Astra / Fable 5.1 / Opus 5 各自强在哪、价格与安全档位 |
| [OpenAI Agents API](openai-agents-api.md) | 用一次 API call 起托管 Agent，并理解压缩 / tool search / 子 Agent |
| [Claude Agent SDK](claude-agent-sdk.md) | 分清 Agent SDK / CLI / Client SDK / Managed Agents |
| [模型原生 vs 自建 Harness](model-native-vs-harness.md) | 判断你的场景该买托管 harness 还是自己写循环 |
| [System One 决策模型：Jev](system-one-decision-models.md) | 判断哪些高频判定该从贵模型搬走，以及怎么给它标阈值 |
| [通用 Agent 产品](../12-applications/general-agent-products.md) | 看懂 Manus 类「通用助理」与编程 Agent 的差异 |
| [实时语音 Agent](../12-applications/voice-agent.md) | 理解语音 Agent 的延迟预算与工具打断模型 |
| [2026 协议栈](protocol-stack-2026.md) | 把 MCP / A2A / AG-UI / agents.md / Skills 放进同一张图 |
| [Computer Use 2026](computer-use-2026.md) | 分清桌面操作型 Agent 的 partial / strict 口径与企业闸门 |
| [评估 2026](eval-2026.md) | 用「读榜五问」拆解任何一条 2026 榜单数字 |
| [2026 Q4 AI 技术雷达](q4-2026-ai-radar.md) | 说清 10–12 月模型分层、决策模型、价格锚点与四条工程判断 |
| [Agent 协议与运行时 2026 Q4](agent-runtime-protocols-q4-2026.md) | 讲清 MCP 无状态化、A2A 1.0、审批与会话续期，以及超时后为何不能盲目重试 |

## 与旧章的关系

- 模型原理仍在 [03 LLM 基础](../03-llm/README.md)
- 工具协议主体仍在 [05 工具调用与协议](../05-tool-protocol/README.md)
- 框架对比仍在 [09 框架与生态](../09-frameworks/README.md)
- 评估方法仍在 [10 评估、安全与对齐](../10-evaluation-safety/README.md)，**2026 基准代际**见本章 [评估 2026](eval-2026.md) 与第 10 章更新页

## 参考资料

- [GPT-6 Astra](https://openai.com/index/gpt-6-astra/)（OpenAI, 2026-09-09）
- [Introducing the Agents API](https://openai.com/index/introducing-the-agents-api/)（OpenAI, 2026-09-10）
- [Claude Fable 5.1 and Mythos 5.1](https://www.anthropic.com/claude-fable-and-mythos-5-1)（Anthropic, 2026-09）
- [Claude Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)
- [Terminal-Bench 4.0](https://www.tbench.ai/)
- [GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/)（OpenAI，2026-12-11）
- [Claude Opus 5.6 and Sonnet 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)（Anthropic，2026-12-21）
- [The 2026-07-28 MCP Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/)（MCP，2026-07-28）
- [OpenAI Agents SDK v0.28.0](https://github.com/openai/openai-agents-python/releases/tag/v0.28.0)（OpenAI，2026-12-18）

## 读完能做到

- [ ] 说清 Astra / Fable 5.1 / Opus 5 各自强在哪个场景，以及 Fable 与 Mythos 的防护档位差别
- [ ] 看到任何 2026 榜单数字，先问五件事：任务集版本、harness、effort、防护是否开启、成本
- [ ] 用「循环是否产品差异化」的决策流程，判断自己的场景该买托管 harness 还是自己写循环，并说出各自的代价
- [ ] 分清 Agent SDK / CLI / Client SDK / Managed Agents 四种形态的边界，说明为什么 SDK ≠ 再包一层 Messages API
- [ ] 把 MCP / A2A / AG-UI / agents.md 放进同一张协议栈图的四层，各说一句解决什么问题
- [ ] 用「每成功任务成本」公式比较旗舰、日常与高频三档模型，并说明为什么单价不是成本
- [ ] 面对一次超时调用，按「结果未知 → 查询状态 → 重检审批 → 重试或补偿」的顺序恢复，而不是直接重放

## 章末自测

1. **回忆**：2026 协议栈的四个层分别是什么协议、各解决什么？（提示：见 protocol-stack-2026.md）
2. **应用**：一家创业公司要在两周内上线编码助手，无特殊合规要求。按本章决策流程该选托管 harness 还是自研循环？主要代价是什么？（提示：见 model-native-vs-harness.md）
3. **判断**：有人说「Agents API 不过是 chat.completions 套一层壳，不值得用」。按本章对托管 harness 的定义，这句话漏掉了哪些开箱能力？（提示：见 openai-agents-api.md）

## 本章术语速查

前沿章的名词换得比模型版本号还快，先把产品代号背后这几个通用名词钉住，再看半年内的任何新闻都不至于迷路。

| 英文术语 | 中文 | 白话一句话 |
|---|---|---|
| Harness | 执行框架 | 套在模型外面的循环、工具和上下文管理整车；2026 年的竞争有一半挪到了这条车上。 |
| Managed Harness | 托管执行框架 | 厂商把模型和车身一起接单，压缩、tool search、子 Agent 全开箱自带；代价是循环这层差异化让给了别人。 |
| Model-native | 模型原生 | 模型自己把用工具的本事练进权重里，你精心搭的外挂循环一天天被掏空——买托管与否赌的就是这个趋势。 |
| Computer Use | 电脑操作 | 模型直接看屏幕动鼠标键盘，2026 年已是旗舰模型的标配履历项。 |
| Tool Search | 工具检索 | 工具太多不必全塞进提示词，让模型先搜出要用的那几个再加载，省下大段上下文。 |
| Compaction | 压缩 | 对话长到快撑爆窗口时，托管端自动把旧段落摘要折叠，腾出地方接着跑。 |
| Subagent | 子 Agent | 把「去查资料」外包给另一个自带上下文的 Agent，它只回传结论，不拿过程弄脏主对话。 |
| MCP | 模型上下文协议 | 协议栈里的工具接入层：工具和数据来源用什么插口怼上模型。 |
| A2A | Agent 间协议 | 管两家不同框架的 Agent 互相派活、交接进度。 |
| AG-UI | Agent 前端协议 | 管 Agent 那头把流式状态、中断确认推送到页面上，前端不用自己瞎猜后端在干嘛。 |
| agents.md | 项目规则文件 | 放在仓库里的「员工手册」，Agent 进来先读它，按项目规矩干活。 |
| Effort | 推理投入档位 | 拧这一轮模型肯花多少算力想问题的旋钮；比榜单分数先对齐它，不然就是拿散步的成绩比马拉松。 |


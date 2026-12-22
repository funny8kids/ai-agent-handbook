---
tags: [protocols, mcp, a2a, runtime, frontier]
type: knowledge
status: published
updated: 2026-12-22
review_by: 2027-03-22
---

# Agent 协议与运行时 2026 Q4：MCP 无状态化、A2A 1.0 与审批闸门

{% hint style="info" %}
**一句话**：协议竞争已经从「能不能连上」进入「出故障时敢不敢重试、谁能批准」——MCP `2026-07-28` 把核心改成无状态，A2A 1.0 / v1.0.1 固化任务生命周期，OpenAI Agents SDK `0.28.0` 把可选 A2A 客户端、本地 MCP 逐 Agent 审批与会话续期放进 SDK。数据截点 **2026-12-22（UTC）**。
{% endhint %}

![Agent 协议与运行时治理：A2A 负责跨 Agent 任务，MCP 负责工具接入，治理层负责审批、幂等与恢复](../.gitbook/assets/18-agent-protocol-governance.svg)

*《图：左侧 A2A 与中间 MCP 各管一段，右侧治理层把审批、幂等和 trace 串起来；底部一行说明「超时不是失败，先查任务状态再决定重试或补偿」》*

## 先看结论

- **MCP `2026-07-28` 是协议核心的大改版**：取消协议级会话与初始化握手，每个请求自带足够信息，客户端可选 `server/discover` 预取能力；远程 Server 可以像普通无状态 HTTP 服务一样放在轮询负载均衡后面。**2025-06-18 及更早的 `initialize` 写法属于旧版范式**，新 Server 要按新规范声明版本。
- **A2A 1.0 已在 2026-03-12 发布，v1.0.1 于 2026-05-28 更新**：Agent Card 负责发现，Task 负责有状态的任务生命周期，Message / Artifact 负责沟通与交付；跨组织、跨框架才值得上 A2A，进程内子 Agent 仍用 harness 原生机制。
- **OpenAI Agents SDK `0.28.0`（2026-12-18）把互操作与审批做成内建项**：新增可选类型化 A2A 客户端；本地 MCP 支持逐 Agent 审批；Streamable HTTP 会话过期可显式选择续期；恢复运行时重新核对 shell / patch 工具审批。
- **「丢失回执」比「调用失败」更危险**：超时只说明结果未知。对非幂等动作盲目重试，可能造成重复扣款、重复发信或重复部署。正确顺序是**查任务状态 / 幂等键 → 对账 → 再决定重试、补偿或人工接管**。
- **上下文互操作仍是方向，不是现成标准**：2026-12-07 的 Interoperable Context 联名信把 MCP、AGENTS.md、Agent Skills、Agent Plugins 列为起点，同时明确对话历史、记忆与个性化可以留在平台内部；信中**没有新规范、时间表或治理机构**，不要把它当成已经生效的协议。

## Q4 协议栈状态表

| 层 | Q4 状态 | 对工程的含义 | 一手来源 |
|---|---|---|---|
| 工具与数据：MCP | 规范版本 `2026-07-28`；无状态核心、可选 `server/discover`、`Mcp-Method` / `Mcp-Name` 路由头、Tasks 扩展 | 远程工具服务可按无状态 HTTP 扩容；网关能按请求头路由与审计，客户端不再依赖粘性会话 | [规范发布说明](https://blog.modelcontextprotocol.io/posts/2026-07-28/) · [变更日志](https://modelcontextprotocol.io/specification/2026-07-28/changelog) |
| Agent 互操作：A2A | 1.0（03-12）→ v1.0.1（05-28）；SDK 侧出现可选 A2A 客户端 | 用 Task 状态而不是「聊天消息」做远程委派；超时后可凭 Task id 查询，不重复创建任务 | [A2A 仓库](https://github.com/a2aproject/A2A) · [v1.0.1](https://github.com/a2aproject/A2A/releases/tag/v1.0.1) |
| 上下文与技能 | Interoperable Context 联名信（12-07）点名 MCP、AGENTS.md、Agent Skills、Agent Plugins | 把提示、技能与知识做成可版本化工件；跨平台迁移仍要逐项验证兼容性 | [联名信](https://interoperable-context.org/letter) |
| 运行时治理 | OpenAI Agents SDK 0.28.0（12-18）；Anthropic API 12-09 增加异步工具，并给 Managed Agents 自定义工具加上 `auto` / `always_ask` 权限策略 | 审批属于运行时状态，不属于提示词；恢复运行、续期会话与重试都要重新检查权限 | [SDK 发行说明](https://github.com/openai/openai-agents-python/releases/tag/v0.28.0) · [Anthropic 发行说明](https://platform.claude.com/docs/en/release-notes/overview) |

## MCP 2026-07-28 到底改了什么

旧版 MCP 像一条有状态的会话：先 `initialize` 协商版本与能力，再在同一个连接或会话里连续调用。新版把「每个请求」变成自描述单元，协议本身不再要求服务端记住初始化状态。对比如下：

| 维度 | 旧范式（如 `2025-06-18`） | `2026-07-28` 无状态核心 |
|---|---|---|
| 开始方式 | 必须 `initialize` 握手并建立会话 | 每个请求自描述；可选 `server/discover` 预取版本与能力 |
| 负载均衡 | 往往需要粘性会话或共享会话存储 | 任意请求可落到普通轮询后的任意实例 |
| 网关路由 | 多半解析 JSON-RPC 消息体 | 可用 `Mcp-Method`、`Mcp-Name` HTTP 头路由与授权 |
| 长任务 | 依赖连接或自建轮询 | 规范扩展到 Tasks、进度通知与事件订阅等模式 |
| 列表结果 | 每次重新拉取 | 列表结果可按规范缓存，降低重复发现成本 |

{% hint style="warning" %}
**迁移提醒**：本书旧版 [MCP 专章](../05-tool-protocol/mcp.md) 里的 `initialize` 报文示例描述的是 2025 年旧范式，用来理解历史可以，不能直接当成 2026-07-28 新 Server 的模板。上线前核对三件事：`protocolVersion` 是否为新版、是否实现 `server/discover`、HTTP 头的 `Mcp-Method` / `Mcp-Name` 是否与请求体一致。
{% endhint %}

## A2A 1.0：任务状态比「再发一条消息」可靠

A2A 的核心对象不是聊天记录，而是 **Task**。调用方先读 Agent Card 判断能委托什么，再创建 Task；远程 Agent 在 `working`、`input-required`、`auth-required` 等状态之间流转，最后落到 `completed`、`failed`、`canceled` 或 `rejected`。这使「超时后怎么办」有据可查：凭 Task id 查询状态与产物，而不是重新发一遍相同请求。

OpenAI Agents SDK 0.28.0 的发行说明写着新增 **optional typed A2A client for Python agents**；这降低了把 A2A 接进 Python 编排层的门槛，但不改变边界判断：同一进程里能直接调用的子 Agent，不需要绕一圈 A2A；只有跨团队、跨厂商、跨信任域的委派，才值得承担网络、认证、幂等与审计成本。

## 核心机制：为什么超时后不能盲目重试

设一次超时调用的真实结果未知概率为 $$u$$，盲目重试 $$r$$ 次，且在结果未知时重试会重复执行副作用的概率为 $$q$$。至少发生一次重复副作用的概率是：

$$
P_{\text{dup}}=1-(1-uq)^r
$$

当结果几乎肯定未知（$$u\to 1$$）且动作非幂等（$$q\to 1$$）时，重试越多，重复副作用越接近必然发生。若改用「先查询、确认未执行才重试」的策略，则重复执行的概率被压到只有服务端幂等失效的残余项。

因此，可靠运行时要区分三种状态：

| 状态 | 含义 | 正确动作 |
|---|---|---|
| `failed` | 服务端明确返回失败，且未产生副作用 | 可重试；优先带同一个幂等键 |
| `outcome_unknown` | 超时、断连或回执丢失，不知道是否已执行 | 查 Task / 业务单状态 / 对账；**禁止直接重放** |
| `input_required` / `auth_required` | 任务需要更多信息或授权 | 走人工审批或补权流程，再恢复同一个 Task |

## 分步演示：一次「超时」的正确恢复

{% stepper %}
{% step %}
#### 第 1 步：发出前先留身份证

创建 A2A Task 或调用有副作用的工具前，写入幂等键、业务单号、发起 Agent 与审批记录。把 Task id / tool call id 存进 trace；没有身份证的请求，超时后无法判断是否已执行。
{% endstep %}

{% step %}
#### 第 2 步：超时后把状态标成「结果未知」

网络超时、连接重置、流断在半路，都不等于服务端失败。运行时把调用标为 `outcome_unknown`，暂停自动重试；若任务有预算上限，同时冻结该分支的新增花费。
{% endstep %}

{% step %}
#### 第 3 步：查状态，而不是直接重发

A2A 用 Task id 查询状态与 Artifact；普通 HTTP 工具用业务查询接口或幂等键回查。若已完成，直接复用结果；若明确失败且无副作用，进入重试；若查不到，继续人工或对账流程。
{% endstep %}

{% step %}
#### 第 4 步：恢复前重查审批

SDK 0.28.0 的修复项包含「恢复运行时重新核对 shell 与 patch 工具审批」。原因很直白：暂停期间工具、工作区或策略可能已变化。恢复不是「接着上次的授权继续跑」，而是重新验证当前上下文。
{% endstep %}

{% step %}
#### 第 5 步：会话续期与失败调用分开

Streamable HTTP 会话过期时，可以显式开启「后续请求续期会话」，但不要把「续期」做成「重放上一次失败调用」。续期解决后续通信，失败调用的重试仍须回到第 2–4 步的状态判断。
{% endstep %}
{% endstepper %}

## 四种故障，四种动作（点标签切换）

{% tabs %}
{% tab title="超时，但 Task 已完成" %}
按 Task id 取回 Artifact，标记原调用为 `recovered`。不要再次创建 Task，也不要覆盖已有产物。把这次「先查后取」记进 trace，作为恢复策略的正样本。
{% endtab %}

{% tab title="会话过期" %}
使用显式开启的过期会话续期能力，让**后续请求**建立新会话；上一次失败调用是否重试，仍要看它是否幂等、是否有回执。续期不是重试的替代品。
{% endtab %}

{% tab title="审批已变化" %}
恢复运行时重新检查工具审批与权限策略；如果审批人、工具版本或工作区变了，重新请求批准。把审批记录绑定到具体的调用参数哈希，避免「一次批准，处处复用」。
{% endtab %}

{% tab title="输入或授权不足" %}
A2A 的 `input-required` / `auth-required` 是任务状态，不是错误。保留同一个 Task，补信息或走授权流程后再继续；必要时转人工，不要另起一个相似任务让两边同时执行。
{% endtab %}
{% endtabs %}

## 一份编排层治理契约

下面 JSON 是**编排层策略示例**，不是某一家 SDK 的原始 schema；字段用于说明恢复与审批应保存哪些状态。

```json
{
  "run_id": "run_20261222_0042",
  "task_id": "a2a_task_7f3a9c",
  "idempotency_key": "invoice-2026-12-0042",
  "protocol": {
    "mcp_version": "2026-07-28",
    "a2a_version": "1.0",
    "a2a_client": "optional_typed_client"
  },
  "approval": {
    "scope": "per_agent",
    "local_mcp_tools": "require_approval",
    "resume_policy": "recheck_shell_and_patch_tools",
    "approved_by": "ops_lead",
    "approval_hash": "sha256:replace-with-call-argument-hash"
  },
  "recovery": {
    "state_on_timeout": "outcome_unknown",
    "renew_expired_session": true,
    "replay_failed_call": false,
    "before_retry": ["query_task_status", "check_idempotency_key"]
  },
  "audit": {
    "trace_id": "trace_91be",
    "model": "gpt-6.3-astra",
    "effort": "medium",
    "tool_call_hash": "sha256:replace-with-tool-call-hash",
    "cost_usd": 1.84
  }
}
```

## 工程检查表

1. **协议版本进清单**：每个 MCP Server 与 A2A 对端记录支持的版本；升级 `2026-07-28` 时验证发现接口与请求头一致性。
2. **审批逐 Agent、逐调用**：不要把审批放进系统提示让模型自觉遵守；高危工具没有有效审批就拒绝执行。
3. **超时先进未知态**：所有副作用工具都要有幂等键或状态查询接口，否则不允许自动重试。
4. **会话续期与失败重试分离**：续期只修后续通信；失败调用的重放仍需幂等与回执判断。
5. **恢复时重新验权**：检查工具版本、工作区、审批人和策略是否变化；恢复的 run 不是旧的权限快照。
6. **外部内容只当数据**：来自 A2A 对方、网页、邮件与工具返回的文字，不得直接升级为系统指令；提示注入防护见 [提示注入](../10-evaluation-safety/prompt-injection.md)。
7. **可观测性留全链路**：记录模型、effort、工具调用哈希、审批人、重试与补偿；没有 trace，就无法区分失败、未知与重复。

## 常见误区

- **「MCP 无状态 = 不需要认证」**：无状态只是把会话状态移出协议核心；OAuth、受众绑定、最小权限与请求头校验仍要做，而且头与消息体不一致会成为新的攻击面。
- **「接了 A2A 就自动互操作」**：A2A 统一任务与消息格式，不统一业务语义、验收标准与信任策略；跨组织仍需合同式的输入输出约定。
- **「超时重试是工程最佳实践」**：对读操作通常安全，对扣款、发信、部署等副作用动作，盲目重试是把网络问题升级成业务事故。
- **「SDK 新功能等于默认安全」**：逐 Agent 审批、会话续期、恢复重检都需要显式配置与测试；默认值不会替你定义哪些动作不可逆。
- **「联名信已经是标准」**：Interoperable Context 是方向承诺，没有新规范与时间表；真正可实现的仍是 MCP、A2A、AGENTS.md 与 Skills 的现有版本。

## 参考资料

- [The 2026-07-28 MCP Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/)（Model Context Protocol Blog，2026-07-28）
- [MCP 2026-07-28 Key Changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog)（Model Context Protocol）
- [A2A v1.0.1](https://github.com/a2aproject/A2A/releases/tag/v1.0.1) · [A2A 官方仓库](https://github.com/a2aproject/A2A)（a2aproject，2026-05-28）
- [OpenAI Agents SDK v0.28.0](https://github.com/openai/openai-agents-python/releases/tag/v0.28.0)（OpenAI，2026-12-18）
- [Interoperable Context letter](https://interoperable-context.org/letter)（OpenAI / Microsoft / NVIDIA / Notion，2026-12-07）
- [Linux Foundation Announces the Formation of the Agentic AI Foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation)
- [Anthropic Platform release notes](https://platform.claude.com/docs/en/release-notes/overview)

## 相关知识点

- [2026 Q4 AI 技术雷达：模型分层、决策模型与 Agent 治理](q4-2026-ai-radar.md)
- [2026 协议栈：MCP · A2A · AG-UI · Skills](protocol-stack-2026.md)
- [MCP：Model Context Protocol](../05-tool-protocol/mcp.md)
- [A2A：Agent-to-Agent](../05-tool-protocol/a2a.md)
- [工具权限与沙箱](../05-tool-protocol/tool-permission-sandbox.md)
- [持久化执行与 Agent 运行时](../16-ai-infrastructure/agent-runtime-durable-execution.md)

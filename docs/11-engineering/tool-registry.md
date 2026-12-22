---
tags: [engineering, tooling]
type: knowledge
status: published
updated: 2026-09-24
review_by: 2027-12-22
---

# 工具注册中心

{% hint style="info" %}
**一句话**：工具注册中心是 Agent 的「能力目录」：统一注册、版本管理、鉴权注入、健康检查与使用统计——工具一多，这里就是治理枢纽。
{% endhint %}

## 先看结论

- 注册中心管五件事：目录（有哪些工具）、schema（怎么调）、鉴权（谁能调）、健康（可用性）、用量（谁在用、用多少）
- 工具即版本化资产：schema 变更走 review + 回归，破坏性变更升 major 版本
- MCP 把「注册」分布化了，但企业仍需一层「内部目录」：审批、分级、统计
- 描述质量要监控：工具选择错误率高的工具，先修 description 而不是换模型

## 核心机制

### 1. 为什么需要中心：选择准确率随工具数下降

工具注册不是「建个数组」，而是把工具当**可治理资产**。原因在 [工具选择与路由](../07-planning/tool-selection-routing.md) 已经说明：模型的选择准确率随可见工具数上升而下降，且每个 schema 都在每一轮占用上下文。注册中心是唯一能同时掌握「有哪些工具、谁在用、效果如何」的地方。

$$
\begin{aligned}
\text{治理能力}=\;&\text{目录完整性}\times\text{元数据质量}\\
&\times\;\text{用量可见性}
\end{aligned}
$$

缺任何一项，工具面就会随团队扩张而腐烂：重复工具、无人维护工具、过时 schema 混在一起，模型选择准确率自然下滑。

### 2. 注册中心管五件事

| 职责 | 具体内容 | 不做会怎样 |
|---|---|---|
| 目录 | 有哪些工具、归属哪个域 | 重复与影子工具 |
| Schema | 参数定义、版本 | 调用失败率上升 |
| 鉴权 | 哪个 Agent/租户能调 | 越权调用 |
| 健康 | 可用性、超时、错误率 | 死工具被反复调用 |
| 用量 | 调用量、成功率、成本 | 无法判断去留与优化 |

**用量数据是决策依据**：某工具调用量高但成功率低 → 优先修它的 description 或实现；90 天零调用 → 下线，别让模型的选择面持续腐烂。

### 3. 版本化：把 schema 当 API 契约

工具 schema 就是对外契约，应遵守与 API 相同的版本纪律：

$$
\begin{aligned}
&\text{schema 变更}\;\Longrightarrow\\
&\begin{cases}
\text{兼容变更（加可选字段）} \to \text{升 minor，跑回归}\\
\text{破坏变更（改必填/删字段）} \to \text{升 major，通知订阅方}
\end{cases}
\end{aligned}
$$

破坏性变更必须走回归，且回归集应包含「工具选择正确率」用例——因为**改一句 description 就可能让某条路径的选择率骤降**。

## 注册中心架构

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F9E9FB","primaryBorderColor":"#C026D3","primaryTextColor":"#1F2937","secondaryColor":"#F1CFF5","tertiaryColor":"#FCF6FD","lineColor":"#DC88E7","actorBkg":"#FAEEFB","actorBorder":"#C026D3","actorTextColor":"#1F2937","signalColor":"#D367E0","noteBkgColor":"#F4D8F7","noteBorderColor":"#C026D3","noteTextColor":"#1F2937","labelBoxBkgColor":"#F9E9FB","labelBoxBorderColor":"#C026D3"}}}%%
flowchart TB
  DEV[工具开发者] --> REG[(注册中心<br/>目录/schema/版本)]
  REG -- 审批上线 --> GOV[治理层<br/>分级/鉴权/配额]
  GOV --> AG1[Agent A<br/>按角色订阅工具集]
  GOV --> AG2[Agent B]
  AG1 -- 调用统计回流 --> REG
```

*《图：注册中心的工具要过治理层的审批、分级、鉴权、配额才发给 Agent；调用统计再回流注册中心，据此决定哪些工具下线》*

## 注册表最小实现

注册中心对外的全部状态，就是下面这张表：每个工具一条目，`schema` 描述怎么调、`risk` 描述多危险、`version` 是契约版本、`owner`/`sla_ms` 供治理与统计用。新增一个工具 = 往表里加一条，不改任何执行层代码。

```json
{
  "tools": {
    "get_weather": {
      "description": "查询指定城市的实时天气",
      "schema": {
        "type": "object",
        "properties": { "city": { "type": "string" } },
        "required": ["city"]
      },
      "risk": "low",
      "version": "1.0.0",
      "owner": "platform-team",
      "sla_ms": 800
    },
    "refund": {
      "description": "对订单执行退款",
      "schema": {
        "type": "object",
        "properties": {
          "order_id": { "type": "string" },
          "amount": { "type": "number" }
        },
        "required": ["order_id", "amount"]
      },
      "risk": "high",
      "version": "1.0.0",
      "owner": "payments-team",
      "sla_ms": 1500
    }
  }
}
```

`risk` 缺省是 `low`、`version` 缺省 `1.0.0`——和原来那段 `@tool(name, description, schema, risk="low", version="1.0.0")` 注册器的默认值一致。区别只在于：注册器把这五个字段写进 `TOOLS[name]` 这个字典，而这张 JSON 表把同一批字段暴露给治理层读。`refund` 特意标了 `risk:"high"`，退款是真花钱的写操作，必须走审批。

{% hint style="tip" %}
**元数据不是注释，是决策输入**：给每个条目挂上 `owner` / `risk` / `version` / `sla_ms` 才谈得上治理。经验阈值——90 天零调用的工具直接下线或归档，别让它继续稀释模型选择面；调用量高但成功率低的（`refund` 类尤其危险）优先修 `description` 或实现，而不是急着换模型。缺了用量可见性，工具面就会随团队扩张腐烂成重复工具 + 影子工具一堆。
{% endhint %}

## 执行管道如何按 risk 分派

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F9E9FB","primaryBorderColor":"#C026D3","primaryTextColor":"#1F2937","secondaryColor":"#F1CFF5","tertiaryColor":"#FCF6FD","lineColor":"#DC88E7","actorBkg":"#FAEEFB","actorBorder":"#C026D3","actorTextColor":"#1F2937","signalColor":"#D367E0","noteBkgColor":"#F4D8F7","noteBorderColor":"#C026D3","noteTextColor":"#1F2937","labelBoxBkgColor":"#F9E9FB","labelBoxBorderColor":"#C026D3"}}}%%
flowchart TD
  A["调用：name + args + caller"] --> B{"注册表里有这个工具吗？"}
  B -->|"查不到"| X["拒：影子权限，告警"]
  B -->|"命中"| C["按 version 的 schema 校验参数"]
  C -->|"不合规"| Y["回填具体不匹配字段"]
  C -->|"通过"| D{"caller 有权调吗？"}
  D -->|"无权"| Z["拒：越权调用"]
  D -->|"有权"| E{"risk 级？"}
  E -->|"low"| F["直接执行"]
  E -->|"high"| G["进审批队列等人批"]
  F --> H["结果回模型 + 统计回流注册表"]
  G --> H
```

*《图：一次调用的四道闸——查得到、schema 合、有权调、再按 risk 决定是否审批；无论走哪条，统计都回流注册表，据此判断工具去留》*

{% stepper %}
{% step %}

#### 第 1 步：调用带着身份进来

执行管道收到 `refund` + `{order_id, amount}` + `caller=agent_A`。注意身份（哪个 Agent/租户在调）必须一并传入——鉴权要按调用方判，而不是写死在工具代码里。
{% endstep %}

{% step %}

#### 第 2 步：查注册表取条目，查不到直接拒

拿 `refund` 去表里查，命中就取回它的 `schema`/`risk`/`version`/`owner`。查不到就是「影子工具」——很可能是某个第三方 MCP Server 悄悄塞进来的能力，目录外一律视为影子权限并告警。
{% endstep %}

{% step %}

#### 第 3 步：按条目 `version` 的 schema 校验参数

用 `version:"1.0.0"` 那份 schema 验 `order_id` 是 string、`amount` 是 number、两个必填都在。参数不合规就回填具体哪个字段错了，让模型改——而不是把脏参数喂进真正扣款的函数。
{% endstep %}

{% step %}

#### 第 4 步：鉴权按调用方判，可配置

查 `agent_A` 是否有权调 `refund`。策略存在注册中心（按 Agent/租户配），而不是硬编码进工具——每接一个新 Agent 改一遍工具代码是维护噩梦。
{% endstep %}

{% step %}

#### 第 5 步：按 `risk` 决定是否审批

`risk:"low"` 直接执行；`risk:"high"`（如 `refund`）挂起进审批队列，等人核对 `amount` 与 `order_id` 后才放行，驳回则回填拒绝原因。**风险级在注册时声明**，执行层只读这个字段决定走向，无需为某个工具改代码。
{% endstep %}

{% step %}

#### 第 6 步：执行完统计回流

结果回给模型，同时把调用量、成功率、耗时回流注册表。这正是治理闭环的数据来源：某工具 90 天零调用 → 下线；高频但成功率低 → 优先修它的 `description`，而不是急着换模型。
{% endstep %}
{% endstepper %}

## 一个工具条目的四种收场（点标签切换）

{% tabs %}
{% tab title="risk=low 直接执行" %}
`get_weather` 走完查表、校验、鉴权后，第 5 步见 `risk:"low"` 直接执行，`sla_ms:800` 内返回，不进审批。低风险高频工具就该这样：把审批留给真正花钱/改状态的操作，别把每一次只读查询都卡给人批。
{% endtab %}

{% tab title="risk=high 触发审批" %}
`refund` 标了 `risk:"high"`，第 5 步挂起：把 `order_id` 与 `amount` 摊给人看，批了才扣款、拒了就回填拒绝原因。因为是注册时声明的风险级，退款工具的实现和执行管道完全解耦——加审批策略不动工具代码。
{% endtab %}

{% tab title="未注册（影子权限）" %}
`name` 不在注册表里（比如接了个第三方 Server 后多出来的发消息工具）→ 第 2 步查不到，直接拒并告警。MCP 接入的工具同样要先登记进目录、过分级与统计，否则等于把一条没人管的通道暴露给模型。
{% endtab %}

{% tab title="schema 版本不符" %}
调用方还在按旧契约传 `amount` 为 string，而 `version:1.0.0` 要求 number → 第 3 步校验失败，回填「字段类型不匹配」的原文。破坏性变更（改必填/删字段）必须升 major 并通知订阅方、跑回归——否则它会静默打断所有旧调用方。
{% endtab %}
{% endtabs %}

关键点：**风险级在注册时声明**，执行管道据此决定是否审批。这样「治理策略」与「工具实现」解耦——新增工具不需要改执行层代码（见 [权限控制与沙箱隔离](../10-evaluation-safety/permission-sandbox.md)）。

## 源码案例

- **DeepSeek Harness：作用域注册表**（[仓库](https://github.com/deepseek-ai/deepseek-harness)）：工具注册按 Agent 作用域隔离，执行走受控管道；工具 schema 在每步 `preStep` 动态组装进请求——「注册 → 治理 → 注入」三层清晰分层
- **Claude Code 的工具治理面**（逆向分析，[架构深拆](https://gist.github.com/yanchuk/0c47dd351c2805236e44ec3935e9095d)）：内置工具 + MCP 工具统一进权限管道；工具延迟加载由注册层控制「模型可见性」；工具变更直接影响上下文预算——**工具注册即上下文工程**
- **OpenAI Agents SDK**（[文档](https://openai.github.io/openai-agents-python/)）：装饰器自动从函数签名与 docstring 生成 schema——注册体验的标杆，docstring 即工具描述

## 最佳实践

- 每个工具带元数据：owner、risk 级、SLA、用量上限
- schema 变更走 CI 回归：跑「工具选择正确率」评估集
- 死工具清理：90 天零调用的工具下线或归档
- 目录外工具视为「影子权限」：MCP 接入的工具同样要进分级与统计

## 常见误区

- ❌ 工具注册 = 建个数组：没有版本与统计的工具面无法治理，出了问题不知道谁的锅
- ❌ 鉴权写死在工具代码里：鉴权策略要可配置（按 Agent/租户），否则每接一个新 Agent 就要改一遍工具代码
- ❌ MCP 接入绕过治理：第三方 Server 的工具同样要进分级与统计
- ❌ 只看调用量不看成功率：高频低成功率的工具是最该优先修的
- ❌ 不做版本管理：破坏性 schema 变更会静默打断所有调用方

## 小练习

盘点你项目的全部工具：做成注册表（名称/owner/风险级/版本/月调用量/成功率），找出三个「无主」工具并决定去留，再指出哪一个最该先修 description。

## 参考资料

- [Anthropic: Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)
- [OpenAI Agents SDK 文档](https://openai.github.io/openai-agents-python/)
- [MCP 规范官网（工具注册与发现的协议层）](https://modelcontextprotocol.io)

## 相关知识点

- [Tool Use](../05-tool-protocol/tool-use.md)
- [MCP](../05-tool-protocol/mcp.md)
- [工具选择与路由](../07-planning/tool-selection-routing.md)


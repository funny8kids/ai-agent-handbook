---
tags: [basics]
type: index
status: published
updated: 2026-12-22
review_by: 2027-12-22
---

# 标签索引

{% hint style="info" %}
**一句话**：全书统一的标签全集。给页面打标签时从这里取，保证检索一致。
{% endhint %}

## 标签全集

| 标签 | 含义 | 代表页面 |
|---|---|---|
| `basics` | 基础概念 | [什么是 AI Agent](../02-agent-basics/what-is-agent.md) |
| `agent` | Agent 原理与设计 | [感知—规划—行动循环](../02-agent-basics/perception-planning-action.md) |
| `llm` | 大语言模型 | [LLM 是什么](../03-llm/what-is-llm.md) |
| `prompt` | 提示词与推理模式 | [ReAct](../04-prompt-reasoning/react.md) |
| `tooling` | 工具调用与执行 | [Function Calling](../05-tool-protocol/function-calling.md) |
| `mcp` | MCP 协议相关 | [MCP](../05-tool-protocol/mcp.md) |
| `multi-agent` | 多智能体协作 | [监督者模式](../08-multi-agent/supervisor-pattern.md) |
| `memory` | 记忆机制 | [记忆类型](../06-memory-rag/memory-types.md) |
| `rag` | 检索增强生成 | [RAG 基础](../06-memory-rag/rag-basics.md) |
| `planning` | 规划与任务分解 | [Plan-and-Execute](../07-planning/plan-and-execute.md) |
| `framework` | 框架与生态 | [LangGraph](../09-frameworks/langgraph.md) |
| `evaluation` | 评估与基准 | [SWE-bench](../13-resources/benchmarks/swe-bench.md) |
| `safety` | 安全与对齐 | [提示注入](../10-evaluation-safety/prompt-injection.md) |
| `engineering` | 工程化与可观测 | [缓存与成本优化](../11-engineering/caching-cost-optimization.md) |
| `infrastructure` | AI 基础设施（推理/沙箱/网关/运行时） | [推理服务化](../16-ai-infrastructure/inference-serving.md) |
| `embodied-ai` | 具身智能与机器人 | [VLA 模型架构](../17-embodied-ai/vla-models.md) |
| `data` | 数据采集与治理 | [数据引擎](../17-embodied-ai/data-engine.md) |
| `cost` | 成本与容量 | [推理经济学与部署形态](../16-ai-infrastructure/inference-economics-deployment.md) |
| `application` | 应用案例 | [编程 Agent](../12-applications/coding-agent.md) |
| `frontier` | 2026 前沿与代际追踪 | [前沿模型地图](../18-frontier-2026/frontier-models-2026.md) |
| `models` | 前沿模型地图与代际对比 | [2026 Q4 AI 技术雷达](../18-frontier-2026/q4-2026-ai-radar.md) |
| `pricing` | 模型定价、成本与选型口径 | [2026 Q4 AI 技术雷达](../18-frontier-2026/q4-2026-ai-radar.md) |
| `protocols` | Agent 协议栈与互操作 | [Agent 协议与运行时 2026 Q4](../18-frontier-2026/agent-runtime-protocols-q4-2026.md) |
| `a2a` | Agent-to-Agent 协议 | [A2A：Agent-to-Agent](../05-tool-protocol/a2a.md) |
| `runtime` | Agent 运行时、恢复与治理 | [Agent 协议与运行时 2026 Q4](../18-frontier-2026/agent-runtime-protocols-q4-2026.md) |
| `agents-api` | OpenAI Agents API / 托管 harness | [Agents API](../18-frontier-2026/openai-agents-api.md) |
| `computer-use` | 桌面/浏览器代办 | [Computer Use 2026](../18-frontier-2026/computer-use-2026.md) |
| `voice` | 实时语音 Agent | [语音 Agent](../12-applications/voice-agent.md) |
| `resource` | 资源收录 | [资源库说明](../13-resources/README.md) |
| `beginner` | 入门难度 | [AI、ML、DL 的关系](../01-ai-basics/ai-ml-dl.md) |
| `advanced` | 进阶难度 | [RLHF、DPO 与对齐](../03-llm/rlhf-dpo-alignment.md) |
| `interview` | 大厂面试真题（LLM/AI 岗） | [面试真题章导读](../20-interview/README.md) |
| `system-design` | 面试系统设计题 | [系统设计真题](../20-interview/system-design.md) |
| `career` | 求职方法与面试策略 | [项目深挖与行为面真题](../20-interview/behavioral-project.md) |
| `transition` | 转岗与岗位分档准备 | [岗位分档与转岗真题](../20-interview/career-tracks.md) |
| `multimodal` | 图文与视频多模态 | [多模态与视觉语言真题](../20-interview/multimodal-vision.md) |
| `research` | 研究岗开放题与实验设计 | [前沿与研究岗真题](../20-interview/frontier-research.md) |

## 使用规范

- 每页 2–5 个标签，写在 frontmatter 的 `tags` 字段
- 全小写英文、连字符分隔，不要自创同义标签（如不要同时用 `agent` 和 `agents`）
- 新标签先在本页登记再使用

## 相关知识点

- [资源总表](resources-index.md)
- [知识点模板](../14-templates/knowledge-template.md)


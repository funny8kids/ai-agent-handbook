---
tags: [embodied-ai, agent, index]
type: index
status: published
updated: 2026-09-29
review_by: 2027-12-22
---

# 17 具身智能 · 本章导读

{% hint style="info" %}
**一句话**：具身智能（Embodied AI）是把「会想的大脑」接进「会动的身体」——难点不在让模型说出步骤，而在把 5Hz 的语义决策变成 50–1000Hz 的电机指令，同时还能承受真实世界的噪声、磨损与安全事故。
{% endhint %}

## 先看结论

- **LLM Agent 与机器人 Agent 是同一套循环的两种实现**：感知 → 规划 → 行动 → 观测反馈。差别在于机器人的「工具调用」不可回滚（杯子已经掉了），奖励信号延迟且昂贵，一次失败要人工复位。
- **控制频率决定架构**：VLM 级推理只有 5–10Hz，电机控制需要 50Hz–1kHz。所以现代方案基本都是**双系统 / 快慢分层**：慢系统给意图，快系统出动作，靠 action chunking 或残差策略把频率断层补上。
- **数据是最大瓶颈，不是模型结构**：机器人轨迹比文本贵 4–6 个数量级。整个领域在争的其实是四条数据路线的成本曲线：遥操作、手持/无机器人采集、仿真合成、人类视频。
- **仿真解决「量」，真机解决「对不对」**：sim-to-real 的差距来自接触、摩擦、延迟、相机曝光与标定；域随机化能把策略「训 robust」，但无法保证真机指标可外推。
- **安全是硬件属性，不是软件承诺**：力矩限制、功率与力限制（PFL）、急停回路、速度与安全层（SSL）、工作空间围栏——任何「模型更小心了」都不构成安全论证。

## 核心问题：把 5Hz 决策接到 kHz 电机

本章所有页面都围着这一个断层转——语义只有几赫兹、控制要上千赫兹，中间靠动作分块与异步重规划补上；而真实世界的反馈不可回滚，一次失败就要人工复位。

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F8EEE6","primaryBorderColor":"#B45309","primaryTextColor":"#1F2937","secondaryColor":"#EFD9C9","tertiaryColor":"#FCF8F5","lineColor":"#D6A078","actorBkg":"#F9F1EB","actorBorder":"#B45309","actorTextColor":"#1F2937","signalColor":"#CB8753","noteBkgColor":"#F2E0D3","noteBorderColor":"#B45309","noteTextColor":"#1F2937","labelBoxBkgColor":"#F8EEE6","labelBoxBorderColor":"#B45309"}}}%%
flowchart TB
  GOAL[自然语言目标] --> SLOW[语义决策 · 慢系统<br/>VLM / VLA 约 5–10Hz]
  SLOW --> BRIDGE[频率断层补偿<br/>action chunking ·<br/>异步重规划 · 残差]
  BRIDGE --> FAST[实时控制 · 快系统<br/>50Hz–1kHz ·<br/>WBC / 伺服]
  FAST --> MOTOR[电机 → 真实世界]
  MOTOR -- 观测 · 不可回滚 --> SLOW
  MOTOR -. 失败需人工复位 .-> SLOW
```

## 本章地图

| 页面 | 回答什么问题 |
|---|---|
| [什么是具身智能](what-is-embodied-ai.md) | 定义、与 LLM Agent 的异同、莫拉维克悖论、三代技术范式 |
| [机器人基础模型谱系](robot-foundation-models.md) | RT-2 → OpenVLA → π0 → GR00T / Helix / GO-1 / Gemini Robotics：能力与代价对比 |
| [VLA 模型架构](vla-models.md) | 视觉编码、语言条件、动作头（离散 token vs 扩散 vs flow matching） |
| [动作表示与分层控制](action-representation-control.md) | 动作空间怎么设计、控制频率怎么对齐、慢脑快脑如何协同 |
| [数据引擎](data-engine.md) | 遥操作、UMI、众包、视频、仿真合成、飞轮与配比 |
| [仿真与 Sim-to-Real](simulation-sim2real.md) | Isaac Lab / MuJoCo / Genesis、域随机化、real2sim、接触仿真陷阱 |
| [世界模型与视频预训练](world-models-video.md) | 用视频学物理常识：Genie / V-JEPA / Cosmos 类，能替代真机数据吗 |
| [灵巧操作](manipulation.md) | 抓取、可操作物品推理、触觉、灵巧手、接触丰富任务 |
| [人形与腿足运动](humanoid-locomotion.md) | RL 运动控制、全身控制、遥操数据学步态、人形到底解决什么 |
| [评估与基准](evaluation-benchmarks.md) | LIBERO / CALVIN / SimplerEnv / BEHAVIOR、真机评测协议、成功率怎么报 |
| [硬件、实时与安全](hardware-realtime-safety.md) | 传感器、边缘算力、ROS 2 / EtherCAT、急停与力限制 |
| [把 Agent 接进机器人](agent-to-robot-bridge.md) | 任务规划层 + 技能库 + ROS 2 桥接，含可跑的最小代码 |

## 动态图示

| 图示 | 说明 |
|---|---|
| [VLA 感知—决策—行动回路](../.gitbook/assets/17-vla-loop.svg) | 帧进入、慢系统出意图、快系统出动作块，两条时钟怎么对齐 |
| [Action Chunking 与异步执行](../.gitbook/assets/17-action-chunking.svg) | 5Hz 推理为什么能驱动 50Hz 控制：滚动地「预取」未来动作 |
| [域随机化与 Sim-to-Real](../.gitbook/assets/17-sim2real-domain-randomization.svg) | 随机化「训练时的分布」而不是「调一个最像真的场景」 |

## 阅读建议

- **软件工程师转过来**：[什么是具身智能](what-is-embodied-ai.md) → [VLA 模型架构](vla-models.md) → [把 Agent 接进机器人](agent-to-robot-bridge.md)，然后照 [仿真与 Sim-to-Real](simulation-sim2real.md) 装个仿真器跑通一次
- **算法方向**：[数据引擎](data-engine.md) 与 [世界模型](world-models-video.md) 是当前最活跃的战线
- **做产品/做集成**：[硬件、实时与安全](hardware-realtime-safety.md) → [评估与基准](evaluation-benchmarks.md)（先定义怎么验收，再谈模型能力）
- 与 [16 AI 基础设施](../16-ai-infrastructure/README.md) 的连接：机器人是「延迟预算最苛刻的推理客户端」——同一套量化/分层/降级思路，只是单位从「毫秒体验」变成「毫秒不掉杯子」

## 相关知识点

- [多模态模型](../03-llm/multimodal.md)
- [Agent 核心组件](../02-agent-basics/core-components.md)
- [Computer Use / Browser Use](../05-tool-protocol/computer-use-browser-use.md)
- [游戏 Agent](../12-applications/game-agent.md)

## 读完能做到

- [ ] 解释 VLA 为什么一次推理必须输出一段动作块（action chunk），并说清 chunk 长短在流畅与反应之间的取舍
- [ ] 给自己的窄任务估「需要几条演示」，对照五条数据路线的成本曲线决定要不要建采集工厂
- [ ] 指出 sim-to-real 差距的主要来源（接触、摩擦、延迟、标定），并设计域随机化覆盖哪些参数、范围按什么定
- [ ] 为 LLM 接机器人设计接口：技能原语 + 物体 ID + 可判定返回值，并说明为什么 `move_arm(x,y,z)` 是错的
- [ ] 报机器人成功率时主动带上试验次数与置信区间，能区分 per-attempt / 允许重试 / user-facing 三种口径

## 章末自测

1. **回忆**：三种动作头（离散 token / 扩散 / flow matching）各自的「债」分别是什么？（提示：见 vla-models.md）
2. **应用**：有人想用纯仿真训练的策略直接上真机折叠杂乱桌面上的毛巾。按本章对莫拉维克悖论和接触仿真困境的说法，你会先指出哪些坑、怎么补数据？（提示：见 simulation-sim2real.md 与 what-is-embodied-ai.md）
3. **判断**：一篇报告写「成功率 90%（18/20，允许重试）」，这个数字至少有哪三类问题？（提示：见 evaluation-benchmarks.md）

## 本章术语速查

机器人行的词来自三个江湖——控制论、深度学习和机械车间，先把每个词按回它自己的场景里摸一遍。

| 英文术语 | 中文 | 白话一句话 |
|---|---|---|
| Embodied AI | 具身智能 | 给模型一副身体，让它和真实物理世界打交道——杯子掉了就是真掉了，撤销键按不回来。 |
| VLA | 视觉-语言-动作模型 | 眼睛看、脑子想、手干活串成一张网：图像加指令进，电机命令出。 |
| Action Chunking | 动作分块 | 慢脑子一次别只给一个动作，而是吐一小段动作序列，快系统照着慢慢分发，5Hz 的脑子就这样带起了 500Hz 的手。 |
| Diffusion Policy | 扩散策略 | 从一团随机动作出发反复去噪，雕出最像样的那个；「同一件东西有好几种拿法」它最擅长。 |
| Flow Matching | 流匹配 | 学「把这团噪声往哪个方向推能变成正确动作」的替身练法，输出顺滑、训练更省。 |
| Teleoperation | 遥操作 | 人握着操纵杆带着真机器人干活攒演示，数据最真，贵在最烧人。 |
| Sim-to-Real | 仿真到真机 | 仿真里练一万次，上真机照样被摩擦、接触和相机标定挨个教育。 |
| Domain Randomization | 域随机化 | 训练时把光照、纹理、摩擦系数统统搅乱，真机来了——权当不过是见过的分布里又一个样本。 |
| Moravec's Paradox | 莫拉维克悖论 | 人觉得难的机器觉得简单，人觉得简单的——比如捏起一个鸡蛋——机器觉得最难。 |
| Whole-Body Control (WBC) | 全身控制 | 人形机器人一边挪手一边不摔的统筹方程，所有关节一起解。 |
| Power and Force Limit (PFL) | 功率与力限制 | 写在硬件里的规矩而非软件里的承诺：撞到人手就建不起力，程序疯了也白搭。 |
| ROS 2 | 机器人操作系统 | 机器人界的安卓：传感器、控制、消息传递共用一套地基，换个机身不用重学一遍。 |


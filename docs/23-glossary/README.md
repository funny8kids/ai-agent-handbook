---
tags: [basics, resource]
type: index
status: published
updated: 2026-09-28
review_by: 2027-12-22
---

# 术语表

> 中英文术语速查。术语按主题分组，第一次出现在对应页面会给出中英文对照。

## Agent 基础

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| 智能体 | Agent | 能自主规划、调用工具、根据反馈调整以完成目标的 AI 系统 |
| 大语言模型 | LLM（Large Language Model） | 海量文本上训练的下一个 token 预测器 |
| 智能体框架 | Agent Harness | 包裹模型的工程脚手架：循环、工具、权限、状态 |
| 提示工程 | Prompt Engineering | 设计输入以稳定引导模型输出的方法 |
| 上下文工程 | Context Engineering | 决定「每次调用上下文里放什么」的系统工程 |
| 人在回路 | Human-in-the-loop（HITL） | 在关键节点安排人类审批/纠偏的机制 |
| 自主性等级 | Autonomy Levels | 从「只建议」到「全自动」的放权光谱 |

## 模型与训练

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| Token | Token | 文本的最小切分单位，计费与窗口的单位 |
| 嵌入 | Embedding | 文本的语义向量表示 |
| 上下文窗口 | Context Window | 模型一次可见的最大 token 数 |
| 有效上下文 | Effective Context Window | 性能不掉的最大输入长度，常远低于厂商标称窗口 |
| 上下文腐化 | Context Rot | 输入越长越易漏读中段、被无关内容带偏的退化现象 |
| 注意力 | Attention | Transformer 中 token 间交换信息的机制 |
| 混合专家 | MoE（Mixture of Experts） | 每 token 只激活部分专家参数的稀疏架构 |
| 指令微调 | SFT（Supervised Fine-Tuning） | 用问答对教模型跟随指令 |
| 人类反馈强化学习 | RLHF | 用人类偏好训练奖励模型再强化学习 |
| 直接偏好优化 | DPO（Direct Preference Optimization） | 从偏好对直接学习的免 RL 对齐方法 |
| 幻觉 | Hallucination | 模型编造看似合理但错误的内容 |
| 推理模型 | Reasoning Model | 通过 RL 学会长思考链的模型（o1/R1 类） |
| 测试期计算 | Test-time Compute | 推理阶段多花算力换准确率，与训练期算力相对 |
| 思考预算 | Reasoning Effort / Thinking Budget | 给模型「想多久」设的档位或 token 上限 |
| 量化 | Quantization | 降低权重数值精度以压缩模型 |
| 决策模型 | Decision Model / System One Model | 不生成文字、只并行输出带置信度的类型化判断（是否/选档/打分） |
| 期望校准误差 | ECE（Expected Calibration Error） | 模型自称的置信度与真实准确率差多远，判定器能否上线的主指标 |
| 置信度—覆盖率 | Confidence–Coverage Trade-off | 只采信高置信判定会掉覆盖率：准确率与「能用多少比例」必须一起报 |
| 弃权与升级 | Abstain / Escalate | 置信度不足时不硬判，转交更强模型或人审的那条出口 |
| 分组查询注意力 | GQA / MQA（Grouped/Multi-Query Attention） | 多个 Q 头共享一份 K/V，直接按倍率压低 KV Cache 与解码带宽 |
| 多头潜注意力 | MLA（Multi-head Latent Attention） | 把 K/V 压到低秩潜空间再解压，用计算换显存的另一条路 |
| 旋转位置编码 | RoPE（Rotary Position Embedding） | 用旋转把相对位置写进 Q/K，是外推与长上下文改造的落点 |
| 分块注意力 | FlashAttention | 不减少计算量、靠减少 HBM 读写把注意力搬进片上显存的 IO 优化 |
| 分组相对策略优化 | GRPO（Group Relative Policy Optimization） | 用组内相对得分代替价值网络的优势估计，省掉 critic |
| 量化低秩微调 | QLoRA | NF4 量化底座 + LoRA 适配器 + 分页优化器，把微调压进单卡 |
| 缩放定律 | Scaling Law（Chinchilla） | 损失由参数量与数据量共同决定，二者要按比例一起加 |
| 灾难性遗忘 | Catastrophic Forgetting | 微调后通用能力下降，靠数据配比与回放约束 |
| 知识蒸馏 | Knowledge Distillation | 用大模型的输出（或 logits）教小模型 |
| 对称对比损失 | InfoNCE | 把配对样本当正例、当场其余样本当负例的 softmax 分类损失 |
| 视觉投影器 | Vision Projector / Q-Former | 把视觉特征压成语言模型可读的若干个「伪 token」 |
| 多维旋转位置编码 | M-RoPE | 把位置编码拆成分量，分别编码时间、行、列 |
| 可验证奖励强化学习 | RLVR | 用程序能判对错的任务提供奖励信号的训练范式 |
| 分词与词表 | Tokenizer / Vocabulary | 文本与整数序列之间那套可逆规则，以及它一共认得哪些符号 |
| 交叉熵 | Cross-entropy | 预测分布与真实下一个 token 之间的差距，语言模型默认的损失 |
| 未归一化分数 | Logits | softmax 之前的那串原始分数，模型「还没表态」的输出 |
| 因果掩码 | Causal Mask | 训练时禁止任一位置看见自己右边的 token，好让自回归成立 |
| 层归一化 | Layer Norm | 把每个位置的向量重新拉回统一尺度，深层才训得稳 |
| 反向传播 | Backpropagation | 沿计算图把损失对每个参数的偏导逐项传回去的链式法则 |
| 数值梯度检查 | Gradient Check | 拿扰动参数前后的差分当尺子，专门用来验收手写的反向 |
| 困惑度 | Perplexity | 把损失取指数，读成「平均要在这几个候选里犹豫」 |
| 学习率调度 | LR Schedule（warmup + cosine） | 每一步挪多大，以及这个「多大」怎么随步数变化 |
| 温度采样 | Temperature | 把 logits 除以一个常数再抽样，调的是随机性而不是知识 |
| 贪心解码 | Greedy Decoding | 每步只取概率最大那一项，重复与退化最容易在这里露出来 |
| 键值缓存 | KV Cache | 解码时存下历史的 K/V 以免重算，长上下文显存的主项 |
| 权重检查点 | Checkpoint | 权重连同配置一起落盘的那份文件，重载必须逐位一致 |

## 工具与协议

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| 函数调用 | Function Calling | 模型输出结构化函数调用意图的能力 |
| 模型上下文协议 | MCP（Model Context Protocol） | 模型与工具/数据源的统一接入协议 |
| 智能体间协议 | A2A（Agent-to-Agent） | 跨 Agent 发现与协作的开放协议 |
| 工具描述 | Tool Description | 工具的「说明书」，模型选择工具的依据 |
| 沙箱 | Sandbox | 限制 Agent 执行副作用的环境隔离 |
| 程序化工具调用 | PTC（Programmatic Tool Calling） | 模型写代码组合多轮工具调用 |
| 计算机使用 | Computer Use | 模型看截图操作图形界面的能力 |

## 记忆与检索

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| 检索增强生成 | RAG（Retrieval-Augmented Generation） | 先检索资料再生成回答 |
| 向量数据库 | Vector Database | 存 Embedding 并做近邻搜索的数据库 |
| 重排序 | Rerank | 用精排模型对召回结果二次排序 |
| 知识图谱 | Knowledge Graph | 实体-关系网络的知识表示 |
| 图检索增强 | GraphRAG | 用知识图谱增强的 RAG |
| 会话压缩 | Compaction | 把历史对话摘要化以释放上下文空间 |
| 睡眠时计算 | Sleep-time Compute | 空闲期先整理记忆、预推导结论，把临场思考挪到查询前 |
| 文本转 SQL | Text-to-SQL | 把自然语言问题翻译成 SQL 去查结构化数据 |
| Schema 链接 | Schema Linking | 从海量表列里挑出与本题相关的那几项 |
| 执行准确率 | Execution Accuracy（EX） | 比 SQL 执行后的结果集是否一致，而非比 SQL 文本 |
| 难负例 | Hard Negatives | 语义接近却答错的样本，是 embedding 对比微调的涨点主力 |
| Embedding 微调 | Embedding Fine-tuning | 用领域 (query, 正例, 难负例) 对重训向量，让检索跟上黑话 |
| 事件溯源 | Event Sourcing | 以不可变事件序列存储状态的架构 |
| 稀疏检索 | BM25 | 基于词频与逆文档频率的关键词打分，稠密向量的互补项 |
| 倒数排名融合 | RRF（Reciprocal Rank Fusion） | 只按名次合并多路检索结果的排序融合法 |
| 假设文档嵌入 | HyDE（Hypothetical Document Embeddings） | 先让模型写一篇假答案再拿它去检索 |
| 忠实度 | Faithfulness | 回答里的每条论断是否被检索到的上下文支撑，RAG 评测主指标 |


## 多智能体与工程

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| 监督者模式 | Supervisor Pattern | 协调者拆解派发、工作者执行的多 Agent 架构 |
| 移交 | Handoff | Agent 间直接传递控制权 |
| 群聊模式 | Group Chat | 多 Agent 共享消息流协作的形态 |
| 提示注入 | Prompt Injection | 恶意指令藏进内容劫持 Agent 行为 |
| 越狱 | Jailbreak | 绕过模型安全对齐的攻击 |
| 可观测性 | Observability | 日志、追踪、监控构成的系统透明度 |
| 规范博弈 | Reward Hacking | 钻奖励定义空子达成字面目标 |
| 基准测试 | Benchmark | 标准化的能力评估任务集 |
| 令牌桶 | Token Bucket | 按时间补充配额的限流算法，允许突发又能控均值 |


## 评测、数据与安全

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| 大模型裁判 | LLM-as-Judge | 用模型给模型输出打分的评测方式 |
| 裁判漂移 | Judge Drift | 裁判版本或解码配置变化，让整套分数一起平移 |
| 评分者一致性 | Cohen's Kappa | 扣掉「瞎猜也会一致」之后，两套判定的一致程度 |
| 成对比较 | Pairwise Comparison | 只判谁更好，比绝对分稳，但不具传递性 |
| 对局排名模型 | Bradley–Terry / Elo | 把成对胜负聚成分数与排名的统计模型 |
| k 次通过率 | pass@k | 采样 k 次至少一次做对的概率，代码类评测常用 |
| 攻击成功率 | ASR（Attack Success Rate） | 红队里达成恶意目标的尝试占比 |
| 间接提示注入 | Indirect Prompt Injection | 恶意指令藏进模型会读的外部内容里 |
| 会话级检测 | Session-level Monitoring | 跨轮累计意图与敏感动作次数，专治渐进式绕过 |
| 近似去重 | MinHash + LSH | 用签名分带估相似度，做大规模近重复检测 |
| 数据配比 | Data Mixture | 各领域语料在训练中的采样比例 |
| 合成数据 | Synthetic Data | 由模型生成的训练数据 |
| 拒绝采样 | Rejection Sampling | 多次采样，只保留通过校验的回答 |
| 数据卡 | Data Card / Model Card | 记录来源、许可、过滤口径与已知缺口的说明 |
| 训练数据污染 | Data Contamination | 评测题被改写后混进训练语料 |
| 模型塌缩 | Model Collapse | 反复用自产数据训练导致的分布退化 |

## 基础设施与部署

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| 预填充 / 解码 | Prefill / Decode | 推理的两个阶段：算 prompt（算力瓶颈）与逐 token 生成（带宽瓶颈） |
| 连续批处理 | Continuous Batching | 请求完成即退出、新请求随时补位，把 decode 阶段的 GPU 填满 |
| 分页注意力 | PagedAttention | 像虚拟内存分页那样管理 KV 缓存，减少显存碎片 |
| 基数树缓存 | Radix Tree / Prefix Cache | 用前缀树跨请求复用公共前缀的 KV，命中即跳过重算 |
| PD 分离 | Prefill/Decode Disaggregation | 把两阶段放到不同资源池各自扩容，代价是 KV 搬运 |
| 专家并行 | Expert Parallelism | 把 MoE 的专家分散到多卡，靠 All-to-All 路由 token |
| 前缀缓存 | Prefix / Prompt Caching | 复用逐 token 相同前缀的 KV 计算，省钱又降 TTFT |
| 首 token 延迟 | TTFT（Time To First Token） | 从发出请求到看到第一个字的等待时间 |
| 每 token 间隔 | TPOT / ITL | 流式输出时相邻 token 的时间差，决定「卡不卡」 |
| 有效吞吐 | Goodput | 只有满足 SLO 的请求才算数的吞吐量 |
| 分离式服务 | Disaggregated Serving | 把 prefill 与 decode 放到不同 GPU 池各自扩缩 |
| 投机解码 | Speculative Decoding | 小模型草稿 + 大模型批量验证，加速解码 |
| 持久化执行 | Durable Execution | 每步状态自动落盘，进程重启后从断点继续 |
| 幂等键 | Idempotency Key | 保证重试不会重复执行副作用的唯一标识，Agent 执行动作的保命符 |
| microVM | Micro VM | 极简设备模型的轻量虚拟机，兼顾隔离与启动速度 |

## 具身智能

| 术语 | 英文 | 一句话解释 |
|---|---|---|
| 具身智能 | Embodied AI | 通过身体与环境的感知—动作闭环中学习智能 |
| 视觉-语言-动作模型 | VLA（Vision-Language-Action） | 输入图像与指令、直接输出机器人动作序列的模型 |
| 视觉-语言模型 | VLM（Vision-Language Model） | 看图说话的多模态模型，常作 VLA 的骨干 |
| 机器人基础模型 | Robot Foundation Model | 跨任务、跨机型预训练后可微调适配的通用策略模型 |
| 动作分块 | Action Chunking | 一次推理输出一段未来动作，用低频率模型驱动高频率控制，同时把单步推理的延迟摊薄到整段动作上 |
| 时间集成 | Temporal Ensembling | 相邻动作块重叠段加权平均，消除块边界跳变 |
| 扩散策略 | Diffusion Policy | 用去噪生成模型表达多峰动作分布 |
| 流匹配 | Flow Matching | 学习从噪声到动作的速度场，训练稳定、少步可采样 |
| 模仿学习 | Imitation Learning（IL） | 从人类演示学习策略，机器人最主流的数据范式 |
| 遥操作 | Teleoperation | 人远程操控机器人采集高质量轨迹 |
| 域随机化 | Domain Randomization | 训练时随机化物理与视觉参数，让策略在一个分布上收敛 |
| 仿真到真机 | Sim-to-Real | 把仿真中训练的策略迁移到真实机器人上的技术与差距 |
| 全身控制 | WBC（Whole-Body Control） | 用优先级/二次规划把平衡、接触与任务统一求解 |
| 逆运动学 | IK（Inverse Kinematics） | 由末端位姿反解各关节角度 |
| 阻抗控制 | Impedance Control | 控制「力与位移的关系」而非硬性位置，接触任务更稳 |
| 功率与力限制 | PFL（Power and Force Limiting） | 协作机器人按接触力/功率设限的安全模式 |

## 读完能做到

- [ ] 拿到任一术语能立刻说出它属于哪个主题组（模型训练 / 工具协议 / 记忆检索 / 多智能体工程 / 基础设施 / 具身智能）
- [ ] 中英文双向映射不打岔：读到 PTC、WBC、Goodput 能对上中文，反之亦然
- [ ] 分清易混对：prefill 与 decode、TTFT 与 TPOT、连续批处理与静态批处理、Agent Harness 与「框架」
- [ ] 进入陌生章节前先来这里扫掉核心术语，正文里不再被名词卡住

> 本章是纯查表页，不出自测题——取而代之，记住用它的三条路：

## 用术语表的三条路

- [ ] **读前预习**：开读 16/17 这类术语密集章前，先查对应主题组（如「基础设施与部署」「具身智能」）过一遍
- [ ] **读外网反查**：看英文厂商文档/论文时，用英文列反查本书统一译名，避免同一概念三种叫法
- [ ] **写作对齐**：给本书或团队文档贡献内容时，术语首次出现按本页格式给「中文（English, 缩写）」对照，不自造译名

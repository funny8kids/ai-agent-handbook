---
tags: [embodied-ai, data, advanced]
type: knowledge
status: published
updated: 2026-09-23
review_by: 2027-12-22
---

# 数据引擎：机器人数据从哪来

{% hint style="info" %}
**一句话**：具身智能的护城河不是模型结构，而是「单位成本能买到多少条有效轨迹」——遥操作质量高但贵，免机器人采集便宜但分布不同，仿真便宜又可扩展但有 sim-to-real 差距，人类视频量大却没有动作标签。
  **难度**： 进阶
{% endhint %}

## 先看结论

- **五条来源，按「每条轨迹成本 / 可用性」取舍**：真机遥操作、手持夹爪采集（UMI 类）、仿真合成、人类视频（伪标签）、失败/纠正数据回流。成熟团队是四条混用，并显式管配比。
- **模仿学习的经验规律：数据量比模型大小更早触顶**。窄任务几十到几百条演示就能学会（ACT 的原始设置是每任务约 50 条）；跨场景泛化要上万条量级。先估「你需要多少个任务 × 每任务多少条」再决定建不建采集工厂。
- **质量在采集时决定，不在训练时补救**：一次成功演示里夹爪抖动、复位、语言指令含糊，都会成为策略的上限。要有「可入库」标准与自动质检。
- **标注/切分与真值动作是一等公民**：视频要能对齐时间戳、切子任务、生成语言描述（自动 + 抽样人审）；仿真数据必须带噪声与延迟，否则真机不可用。
- **数据飞轮的关键是「采集—标注—训练—评估—上线」的周期长度**，不是单次数据量。

## 来源对照

| 来源 | 单位成本 | 动作真值 | 分布真实度 | 规模上限 | 主要坑 |
|---|---|---|---|---|---|
| 真机遥操作（主从臂 / VR / 手柄） | 高（人工小时） | ✅ 直接可得 | ✅ 高 | 中（需人力工厂） | 操作员习惯偏置、疲劳导致质量漂移 |
| 手持夹爪（UMI 类）、无机器人 | 低-中 | ⚠ 近似（运动学重定向） |  中（视角/动力学不同） | 高 | 人手 vs 夹爪可达性差异、缺力信息 |
| 仿真合成（Isaac Lab / MuJoCo / Genesis） | 极低（算力换） | ✅ 完美 | ❌ 低（需随机化） | 极高 | 接触与软体不真实、任务由人工设计 |
| 人类视频（Ego4D、Epic-Kitchens、YouTube） | 极低 | ❌ 需推断（latent action / 逆动力学） |  语义高、动力学弱 | 极大 | 无本体感受，视角与机器人完全不同 |
| 真机部署回流（失败 + 人工纠正） | 中 | ✅ | ✅ 最高 | 与部署量成正比 | 需要在线标注与隐私处理，最容易被忽略 |
| 合成视频 / 世界模型生成（DreamGen 类） | 低-中 | ⚠ 伪标签 |  中 | 高 | 物理一致性不足，易学「幻觉动作」 |

## 来源汇聚与数据飞轮

五条来源在「质检 → 配比 → 训练」处汇成一条前向通路，再把部署失败样本回流成闭环——飞轮的迭代速度取决于这一圈多长。

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F8EEE6","primaryBorderColor":"#B45309","primaryTextColor":"#1F2937","secondaryColor":"#EFD9C9","tertiaryColor":"#FCF8F5","lineColor":"#D6A078","actorBkg":"#F9F1EB","actorBorder":"#B45309","actorTextColor":"#1F2937","signalColor":"#CB8753","noteBkgColor":"#F2E0D3","noteBorderColor":"#B45309","noteTextColor":"#1F2937","labelBoxBkgColor":"#F8EEE6","labelBoxBorderColor":"#B45309"}}}%%
flowchart TD
  T[真机遥操作<br/>质量高 · 单位成本贵] --> Q[自动质检<br/>成功判定 · 抖动 · 丢帧]
  U[手持夹爪 UMI<br/>便宜 · 动作近似] --> Q
  S[仿真合成<br/>可扩 · 有 sim-to-real 差] --> Q
  V[人类视频<br/>海量 · 无动作真值] --> Q
  R[部署失败 + 纠正回流<br/>分布最真实] --> Q
  Q --> ISO[隔离区<br/>不合格 → 失败样本]
  Q --> MIX[配比混合<br/>真机 : 仿真 : 视频]
  MIX --> TR[表征预训练 + 动作微调]
  TR --> EV[评估] --> DEP[上线部署]
  DEP -- 失败回流 --> R
```

## 采集与治理清单

**采集前**

1. 任务定义写成「可判定成功」的形式：目标状态 + 时限 + 允许重试次数（否则后面所有统计都没意义，见 [评估与基准](evaluation-benchmarks.md)）
2. 场景/物体多样性矩阵：桌面纹理 × 光照 × 物体类别 × 位姿范围 × 干扰物，先设计再采
3. 每条轨迹记录：多相机（含时间戳）、本体状态、动作、语音/文字指令、操作员、失败原因标签

**入库前自动质检**

「可入库」不是一句口号，而是一组每条轨迹都要过的机器判据。下面这份质检契约把采集端的成功标准写死成数据：任何一条不过就进隔离区（不删，留作失败样本），全部通过才允许进配比池。

```json
{
  "accept_if_all_pass": true,
  "gate": {
    "frames_gap_ms_max": { "op": "<", "value": 60, "catch": "丢帧" },
    "action_jerk_p99": { "op": "<", "ref": "spec.jerk_limit", "catch": "夹爪抖动" },
    "success_flag": { "op": "==", "value": true, "catch": "只看真成功" },
    "static_ratio": { "op": "<", "value": 0.35, "catch": "操作员走神的长静止" },
    "steps": { "op": "between", "low_ref": "spec.min_steps", "high_ref": "spec.max_steps", "catch": "太短/太长" },
    "language": { "op": "not_in", "value": ["", "做一下那个"], "catch": "指令含糊/缺失" },
    "camera_pose_variance": { "op": ">", "ref": "spec.thresh", "catch": "相机被撞到" }
  },
  "on_fail": "quarantine（保留为失败样本，不删）"
}
```

每条判据都对应一类「训练时才会爆」的脏数据：**`frames_gap_ms_max < 60`** 卡多相机时间戳断层；**`action_jerk_p99 < spec.jerk_limit`** 卡操作员手抖（抖动会教出抽搐策略）；**`success_flag is True`** 强调「只认成功标志、不认看起来成功」；**`static_ratio < 0.35`** 剔掉超过三分之一时间静止的走神片段；**`steps` 落在 `[min_steps, max_steps]`** 防截断；**`language` 非空且不是「做一下那个」**——语言条件一旦含糊，指令-动作对齐就废了；**`camera_pose_variance > spec.thresh`** 抓相机被碰歪的片段。不合格的进隔离区而不是删掉，因为失败样本正是恢复训练最好的燃料。

## 分步演示：一条 episode 从采集到入库

{% stepper %}
{% step %}

#### 第 1 步：采集——按可判定的任务定义录

遥操作按「目标状态 + 时限 + 允许重试次数」的任务规范执行，同步录多相机（含时间戳）、本体状态、动作、语音/文字指令、操作员 ID 与失败原因标签。ACT 的原始设置是每任务约 50 条演示，先跑通「50 条学会一个任务」再谈规模化。
{% endstep %}

{% step %}

#### 第 2 步：自动质检——过上面那份 gate

episode 落盘即跑 `accept_if_all_pass` 的七条判据：丢帧、抖动、成功标志、静止比、步数、语言、相机位姿逐条比对。任何一条不过打 `quality_flag` 并进隔离区，通过的才往清洗走。质量在这一步决定，不靠训练时补救。
{% endstep %}

{% step %}

#### 第 3 步：清洗与事件标注

按 `ts` 把动作与观测一一对齐（同频或显式插值规则，50Hz 控制/50fps 采集），把 `slip / 复位 / 人工接管` 逐条标成 `events`。这些事件不是噪声，是失败恢复监督信号的唯一来源；语言描述自动生成后再抽样人审。
{% endstep %}

{% step %}

#### 第 4 步：配比——按来源定混合比

清洗后的轨迹进配比池，按「真机 : 仿真 : 人类视频/合成」约 `5 : 3 : 2` 起步（无定式，必须用自己的评估集校准）。人类视频多喂表征预训练，真机数据喂动作对齐微调；仿真数据入库前要先加噪声与延迟，否则真机不可用。
{% endstep %}

{% step %}

#### 第 5 步：入库——数据版本绑死模型版本

配比后的数据集打版本，与「训练版本 = 模型版本」三件套绑定，否则半年后没人说得清哪版数据训出这版策略。上线后新产生的失败与纠正样本回流到第 1 步的采集端，飞轮的迭代速度取决于这一圈多长——能一周跑一轮，进步就明显快过季度性大数据集。
{% endstep %}
{% endstepper %}

**训练侧的消费方式**

- **配比是第一超参**：机器人真机 : 仿真 : 人类视频/合成，常见起点约 `5 : 3 : 2`（无定式，须用你自己的评估集校准）。人类视频多用于「表征预训练」，真机数据用于「动作对齐微调」。
- **跨机型对齐**：URDF 差异导致关节数/动作维度不同 → 统一到末端 + 夹爪的动作空间，或用掩码 + 形态 token（RT-X/GR00T 系思路）。
- **数据版本 = 训练版本 = 模型版本**：三件套必须绑定；否则「哪一版数据训出这版策略」会在半年后无人可考。

## 一个能直接抄的 episode schema

```json
{
  "episode_id": "2026-09-10/task-cup-sink/ep-000132",
  "robot": "franka-duo-arm@urdf-sha:8ac1",
  "task": {"instruction": "把蓝色杯子放进水槽", "success_criteria": "杯子在水槽内且夹爪释放"},
  "fps": 50, "control_hz": 50, "latency_ms": 42,
  "obs": {
    "cam_top":    {"path": "s3://emb/ep-132/top.mp4", "ts": "ts.npy"},
    "cam_wrist":  {"path": "s3://emb/ep-132/wrist.mp4", "ts": "ts.npy"},
    "state":      "s3://emb/ep-132/proprio.parquet",
    "wrench":     "s3://emb/ep-132/ft.parquet"
  },
  "action": {"path": "s3://emb/ep-132/action.parquet", "space": "ee_delta_xyz+6d+gripper"},
  "operator": {"id": "op-07", "quality_flag": "normal"},
  "events": [{"t": 41.2, "type": "slip", "action": "regrasp"}],
  "provenance": {"source": "teleop", "license": "internal-research"}
}
```

对齐要点：所有观测带 `ts`，动作与观测一一对应（同频或显式插值规则）， slip/复位/接管都作为事件记录——它们是失败恢复训练最好的燃料。

## 工程现场笔记

- **公开数据集是「起点」不是「答案」**：Open X-Embodiment（跨机构多机型、百万轨迹量级）、DROID（多实验室 Franka 遥操、数万条量级）、BridgeData V2、AgiBot World、RoboMIND、CALVIN/LIBERO 演示集。用它们做预训练/表征，用你自己的真机数据做适配——这是目前最常见、也最容易见效的组合。
- **ALOHA / Mobile ALOHA 的启示是「硬件为数据服务」**：低成本主从双臂 + 50 条演示就能学复杂任务，说明「采集设备便宜、任务定义清晰」比「机器人先进」更重要。
- **UMI 类手持采集的关键是「规模化后的一致性」**：夹具、相机标定、鱼眼畸变处理必须固定，否则 100 人的众包数据 = 100 种分布。
- **遥操作工厂的组织成本 > 技术成本**：排班、任务轮换、质量抽检、培训曲线。做规划时把它当人力项目，不是当算法项目。
- **飞轮的自动化程度决定迭代速度**：「部署 → 失败样本自动入库 → 夜间重训 → 仿真 + 小批真机评估 → 灰度」这条链路如果能一周跑一轮，模型进步会明显快于「季度性大数据集」。

## 常见误区

- ❌ 「先采 10 万条再说」：任务设计粗糙的 10 万条，不如精心设计的 5000 条。先跑通「50 条学会一个任务」，再谈规模化
- ❌ 忽略失败数据：策略只见过成功轨迹，遇到偏差就不会恢复；失败 + 人工纠正样本是恢复能力的唯一来源
- ❌ 仿真数据不加噪：完美状态 + 零延迟训出的策略，在真机上因估计误差与延迟直接失稳
- ❌ 语言标注随便写：同一动作五花八门的说法 → 语言条件失效。要有指令规范（动作 + 物体 + 目标 + 约束）
- ❌ 用「数据条数」而非「小时数 × 自由度 × 视角数」谈规模：一条双臂 50Hz 60 秒的轨迹和一帧静止的单目 5 秒轨迹不是一回事

## 小练习

给你的目标任务做一张「数据预算表」：任务数 × 每任务演示条数 × 每条秒数 = 采集小时数；再按操作员效率（如 8 条/小时）折算成人天。然后回答两个问题：① 哪些任务可以用仿真批量生成？② 哪些必须真机（因为接触/柔性/安全）？通常你会发现必须真机的任务比想象中少。

## 参考资料

- [Open X-Embodiment](https://arxiv.org/abs/2310.08864)、[DROID](https://droid-dataset.github.io/)、[AgiBot World](https://github.com/OpenDriveLab/AgiBot-World)、[UMI](https://github.com/real-stanford/universal_manipulation_interface)、[LeRobot 数据集规范](https://github.com/huggingface/lerobot)

## 相关知识点

- [仿真与 Sim-to-Real](simulation-sim2real.md)
- [世界模型与视频预训练](world-models-video.md)
- [数据与检索基础设施](../16-ai-infrastructure/data-vector-storage.md)
- [训练与微调基础设施](../16-ai-infrastructure/training-finetune-infra.md)
- [数据集资源区](../13-resources/datasets/README.md)

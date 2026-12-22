---
tags: [embodied-ai, engineering, safety]
type: knowledge
status: published
updated: 2026-09-29
review_by: 2027-12-22
---

# 硬件、实时与安全

{% hint style="info" %}
**一句话**：模型给你能力，硬件与安全层给你「能进现场」的资格——延迟预算、算力预算、传感冗余、力与速度限制、急停回路，这五项决定机器人是产品还是展品。
  **难度**： 进阶
{% endhint %}

## 先看结论

- **延迟预算是硬约束，必须写成数字**：`相机曝光 → 感知 → 策略 → 控制 → 电机响应` 端到端预算（接触类任务常要求 <50–100ms 反馈环），拆开分配到每一段，超预算就往下推或换更小模型。
- **算力决定架构，不是喜好**：板载（Jetson Orin 级、消费级 GPU、NPU）能放得下多大的 VLM，直接决定你是「本地全栈」还是「本地快策略 + 云端慢思考」。
- **实时控制必须在实时线程**：策略推理可以抖（有动作块兜着），底层伺服不能抖。跑 Linux 要做 PREEMPT_RT / 隔离 CPU / 关频率调节，控制总线用 EtherCAT 一类确定性链路。
- **安全是分层冗余，不是单层正确**：硬件急停（Category 0/1）、力矩与速度限幅、安全控制器/监控单元、软件安全层（速度-分离监控 SSL）、工作空间围栏——任何一层失效时，另一层还能停。
- **传感冗余不是奢侈品**：纯视觉没有直接力反馈，纯编码器不知道物体是否真被抓起。急停按钮、接触检测、状态灯、声音告警都是「运维能不能信你」的一部分。

## ⏱ 延迟预算示例（50Hz 闭环、夹爪柔顺抓取）

| 阶段 | 预算 | 实现 | 超支后果 |
|---|---|---|---|
| 相机曝光 + 传输 | 10–20ms | 硬触发、GMSL/USB3 驱动直连、避免 ISP 长管线 | 观测滞后，抓移动物失败 |
| 感知/编码 | 5–25ms | 量化视觉塔、缓存特征、多相机共享骨干 | 帧率下降 → 抖动 |
| 慢系统（VLM 意图） | 100–200ms | 异步、5–10Hz、结果给快系统 | 不阻塞控制，但意图过期 |
| 快系统（动作专家） | 3–15ms | 小模型 + 少量去噪步 + 图优化 | 动作块断流 → 空转或跳变 |
| 控制层（IK/阻抗） | 0.2–1ms | 实时线程、预计算、无动态内存分配 | 关节抖、超调 |
| 总线 + 驱动器 | 0.5–2ms | EtherCAT DC 同步、看门狗 | 掉帧 → 突然停或突然动 |
| 机械响应 | 5–20ms | 力矩带宽、减速度能力 | 实际轨迹与命令不符 |

> 💡 **提示**：这张表要贴在项目看板上。「我们把模型从 7B 换成 3B 让 TTFT 从 260ms 降到 90ms」这种话，在有预算表的项目里是例行公事，在没有的项目里是玄学争论。

## 算力形态与部署模式

| 模式 | 延迟 | 断网可用 | 适合 |
|---|---|---|---|
| 全部板载（小 VLM + 小策略） | 最稳（无网络抖动） | ✅ | 高动态、安全敏感、量产产品 |
| 板载快策略 + 云端慢系统 | 慢系统 100–400ms，靠动作块兜 | ⚠ 降级：本地缓存技能继续执行 | 需要强语义的场景（家庭、零售） |
| 全部云端（边缘服务器池） | 局域网 5–30ms | ❌ | 固定工位、多台机器人共享算力 |
| 端侧 + 基站双活 | 低 | ✅ | 医疗/工业等不允许断的场合 |

**板载常见配置**（量级参考，具体看代际）：NVIDIA Jetson Orin 系列（数瓦到数十瓦，INT8/FP16 推理）、消费级移动 GPU、NPU/加速器。工程要点是**功耗-散热-算力**三角：持续推理下会热降频，热降频后控制频率掉，机器人行为就变了——必须在高温工况下重测端到端延迟与成功率。

## 安全层：怎么落到软件与硬件

一次动作命令从模型到电机，要依次穿过下面这些闸门；急停与看门狗走独立安全回路，绕过策略进程直达执行器——这正是「分层冗余，任一失效另一层还能停」的落地形态。

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F8EEE6","primaryBorderColor":"#B45309","primaryTextColor":"#1F2937","secondaryColor":"#EFD9C9","tertiaryColor":"#FCF8F5","lineColor":"#D6A078","actorBkg":"#F9F1EB","actorBorder":"#B45309","actorTextColor":"#1F2937","signalColor":"#CB8753","noteBkgColor":"#F2E0D3","noteBorderColor":"#B45309","noteTextColor":"#1F2937","labelBoxBkgColor":"#F8EEE6","labelBoxBorderColor":"#B45309"}}}%%
flowchart TB
  SW[软件安全层←策略输出<br/>限幅·PFL·SSL·软限位] --> RT[实时控制线程<br/>IK·阻抗<br/>零动态内存]
  RT --> BUS[EtherCAT 总线<br/>DC 同步+看门狗]
  BUS --> MOT[电机/驱动器<br/>力矩限幅]
  STOP[急停按钮<br/>Cat0/Cat1] -. 安全回路 .-> MOT
  WDG[心跳/指令丢失] -.-> FAULT[已知安全态<br/>放负载·抱闸]
  SW -. 拒绝/降级 .-> FAULT
```

*《图：安全边界——策略/模型输出必须先过软件安全层才进实时线程；急停与心跳丢失走的是不经软件的独立回路》*

安全监控不是「一个函数」，而是一串闸门：每条命令依次过幅度、速率、力/功率、人机距离、软限位、自碰撞六关，任一关不过就拒或降级。下面这份 JSON 是安全层读的那份规格：`reason` 是枚举、阈值是数据。策略与监控都读同一份，才不会出现「模型以为能到、控制器拒绝执行」。

```json
{
  "safety_spec": {
    "max_step_m": 0.05,
    "max_tcp_vel_mps": 0.25,
    "force_n": 30,
    "min_sep_m_at_1mps": 0.5,
    "joint_soft_limit_margin_deg": 5,
    "estop_category": [0, 1],
    "watchdog_timeout_ms": 100
  },
  "state_fields": ["tcp_pos", "joint_pos", "ext_wrench", "gripper_loaded", "human_nearest_point"],
  "cmd_fields": ["pos", "is_contact_phase"],
  "reject_reason": ["step_too_large", "vel_limit", "force_limit", "sep_violation", "soft_limit", "self_collision", "comms_lost"],
  "degrade_action": {
    "step_too_large": "scale_to(max_step_m)",
    "vel_limit": "clamp_vel(max_tcp_vel)",
    "force_limit_off_contact": "stop(category=1, 受控停止保留动力)",
    "sep_violation": "slow_down_or_stop(human_nearest_point)",
    "soft_limit": "project_inward(cmd)",
    "self_collision": "reject",
    "comms_lost": "known_safe_state(放负载·抱闸)"
  }
}
```

字段含义直接对上六条闸门：`step_too_large` 是单步位移 `‖cmd.pos − state.tcp_pos‖` 超过 `max_step_m`（示例 0.05m），处理是 `scale_to` 缩放而不是丢掉；`vel_limit` 是 `(cmd.pos − last.pos)/dt` 超 `max_tcp_vel_mps`，`clamp_vel` 限速；`force_limit` 对应 ISO/TS 15066 的功率与力限制 PFL——`ext_wrench.norm() > force_n` 且**不在接触相位**（`is_contact_phase=false`）才受控停，接触相位允许超限（否则插拔做不了）；`sep_violation` 是速度-分离监控 SSL，`min_sep` 随人速增大；`soft_limit` 从 URDF 读关节限位留 5° 余量；`self_collision` 直接拒。

### 一个 50Hz 控制周期（分步演示）

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F8EEE6","primaryBorderColor":"#B45309","primaryTextColor":"#1F2937","secondaryColor":"#EFD9C9","tertiaryColor":"#FCF8F5","lineColor":"#D6A078","actorBkg":"#F9F1EB","actorBorder":"#B45309","actorTextColor":"#1F2937","signalColor":"#CB8753","noteBkgColor":"#F2E0D3","noteBorderColor":"#B45309","noteTextColor":"#1F2937","labelBoxBkgColor":"#F8EEE6","labelBoxBorderColor":"#B45309"}}}%%
flowchart TB
  CAP[采样 state<br/>20ms] --> MON[安全监控<br/>过闸门]
  MON --> DIS[下发总线<br/>0.5–2ms]
  DIS --> ACT[电机响应<br/>5–20ms]
  ACT --> FB[反馈/看门狗]
  FB -.-> MON
```

*《图：一个周期 20ms——采样→监控→下发→响应→反馈；看门狗与急停走独立回路，不进这条软件链》*

{% stepper %}
{% step %}

#### 第 1 步：采样本体与外力状态

读 `tcp_pos`、`joint_pos`、`ext_wrench`，各带 `monotonic_ns` 时间戳。50Hz 闭环意味着整个周期预算只有 20ms，采样这一步超了，后面全得挤。

{% endstep %}
{% step %}

#### 第 2 步：命令过安全闸门

策略给的 `cmd` 依次比 `max_step_m=0.05`、`max_tcp_vel_mps=0.25`、`force_n=30`、SSL 分离距离、`joint_soft_limit_margin_deg=5`、自碰撞。过不了就按 `degrade_action` 缩放/限速/受控停——**这是数据分派，不是抛异常**，所以策略进程能继续活着。

{% endstep %}
{% step %}

#### 第 3 步：下发 EtherCAT + 喂狗

通过 DC 同步的确定性链路把目标发给驱动器（0.5–2ms），同一步喂总线看门狗（`watchdog_timeout_ms=100`）。看门狗的意义是：就算软件卡死，驱动器收不到新指令也会自己进安全态。

{% endstep %}
{% step %}

#### 第 4 步：电机响应 + 反馈

电机按力矩限幅响应（机械响应 5–20ms），回报实测位置/电流残差。这一层跑在实时线程（PREEMPT_RT、隔离 CPU、零动态内存分配），可以抖的只有策略，伺服不能抖。

{% endstep %}
{% step %}

#### 第 5 步：异常触发已知安全态

力超 `force_n` 且非接触相位 → `stop(category=1)` 受控停保留动力；通信断 → 心跳丢失直接进已知安全态（放负载、抱闸）。急停是独立硬件回路（Cat0 立即断动力 / Cat1 受控停后断），绕过前四步直达执行器。

{% endstep %}
{% endstepper %}

### 四类异常，四条降级路径（点标签切换）

{% tabs %}
{% tab title="掉帧（快策略断流）" %}
动作块算不出来，控制层不能空转也不能跳变。策略是**用上一块末端做匀速外推 + 触发重推**，而不是硬停——硬停在接触任务里等于突然松手。连续掉帧超预算才升级成受控停。

{% endtab %}
{% tab title="超力（PFL 触发）" %}
`ext_wrench.norm() > force_n` 分两种：`is_contact_phase=true` 时允许（插拔、擦拭本来就要用力），false 时立即 `stop(category=1)` 受控停止、保留动力，方便恢复。这条闸门直接对应 ISO/TS 15066。

{% endtab %}
{% tab title="通信断（看门狗）" %}
总线 watchdog 或软件心跳超时（示例 `watchdog_timeout_ms=100`），驱动器进**已知安全态**：放下负载、收臂、断电抱闸，别停在半空托着东西。注意这条路径完全不经过策略进程——进程崩了它照样生效。

{% endtab %}
{% tab title="人闯入（SSL）" %}
速度-分离监控 `sep_violation`：按人速动态算 `min_sep`，人走得快就要求更大距离。处理是先 `slow_down`，距离继续缩短才 `stop`。安全信号走专用链路，绝不用 WiFi。

{% endtab %}
{% endtabs %}

**硬件与流程**

- **急停**：物理按钮（Category 0 立即断动力 / Category 1 受控停止后断），必须走安全回路（安全 PLC/双通道），不走软件；操作者可及 + 远程可断
- **看门狗**：控制指令丢失 → 立刻停止（总线 watchdog + 软件心跳）
- **状态可预测**：故障后进入「已知安全态」（放下负载、收臂、断电抱闸），别停在半空托着东西
- **协作机器人限速/限力**：接触力与压强按人机协作标准核算（如 ISO/TS 15066 的 PFL、ISO 10218 的机器人类安全要求），并留验证记录
- **上线前 checklist**：急停响应时间实测、最大接触力实测、断网/断电/断传感器三种注入测试、人员在场时的速度上限、维护后标定复核

## 传感器套件

| 传感 | 提供什么 | 常见坑 |
|---|---|---|
| RGB / RGB-D | 场景几何与语义 | 反光与透明物体失效；深度与彩色时间戳不同步 |
|  wrist 相机 | 精细操作 | 线缆干涉、视野被夹爪挡 |
| 编码器 / IMU | 本体状态与姿态 | 零位漂移、冲击后偏置；需与动力学估计融合 |
| 六维力/力矩 | 接触与插入力 | 标定与重力补偿没做好 → 读数全错 |
| 电流/力矩残差 | 便宜的碰撞检测 | 摩擦模型老化后误报增加 |
| 触觉阵列 | 滑移、边缘、法向力 | 磨损、清洗、跨机标定为难题 |
| UWB / 激光雷达 / 视觉里程计 | 定位与地图 | 人形动态下退化，需与 IMU 紧耦合 |
| 外部安全激光扫描仪 | 人员接近检测 | 覆盖区域与盲区的现场评估 |

## 常见误区

- ❌ 把安全逻辑写进策略训练奖励里：奖励不是保证；「训练时见过碰撞惩罚」不等于「部署时不会撞」
- ❌ 用 WiFi 传控制/急停：抖动与断连不可预测，安全信号必须走有线/专用安全链路
- ❌ 忽略热降频与功耗：室温下测的 200Hz 控制，工作 1 小时后掉到 120Hz，行为就变了
- ❌ 不做「传感器失效注入」：拔掉深度相机、遮住腕相机、IMU 漂 5°，看系统是否安全地停下来——这是验收必测项
- ❌ 以为「模型输出前 clamp 一下就安全」：clamp 在策略进程内，进程崩了就没了；安全层要在独立进程/独立控制器
- ❌ 数据与隐私：现场视频（人脸、文件、工艺）要有分级留存与脱敏，见 [数据与隐私](../10-evaluation-safety/data-privacy.md)

## 小练习

给你的机器人写一份「一页安全验收表」，每项都要有实测数字：急停响应时间、最大允许接触力（含测量方法）、TCP 速度上限、策略崩溃后行为、断网降级行为、控制频率 vs 温度曲线。任何一项写不出来，就是现场会出事的那一项。

## 参考资料

- [ROS 2 实时与控制](https://control.ros.org/)、[EtherCAT](https://www.ethercat.org/)、[Linux PREEMPT_RT](https://wiki.linuxfoundation.org/realtime/start)
- 安全标准入口：[ISO 10218（工业机器人安全）](https://www.iso.org/)、[ISO/TS 15066（协作机器人）](https://www.iso.org/standard/65457.html)

## 相关知识点

- [动作表示与分层控制](action-representation-control.md)
- [评估与基准](evaluation-benchmarks.md)
- [把 Agent 接进机器人](agent-to-robot-bridge.md)
- [沙箱与执行环境](../16-ai-infrastructure/sandbox-execution-environments.md)
- [推理经济学与部署形态](../16-ai-infrastructure/inference-economics-deployment.md)

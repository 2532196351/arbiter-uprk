## 第一部分：架构隐喻与核心运行态 (Runtime Architecture)

本部分定义 ARBITER-UPRK v1.0 的运行态骨架：把"AI 推进陌生领域项目"重写为一台**多趟编译器**的执行过程，把推理产物固化为可类型检查的 **ProjectIR** 四层数据结构，并给出**运行强度分诊**规则，使每一步推理的成本与严格度与赌注匹配。

针对独立对抗审计的"缸中之脑"指控，本部分采取一条贯穿性的设计纪律：**任何 pass、任何 IR 字段、任何分诊档位，都必须在其终点挂上一个对外部现实可结算的钩子，而非内部自洽即放行。** 具体落点：编译前端强制先产出"外行能判断的评收标准"（可审计性入口）；中端的数据流分析强制追踪证据如何流向承重★主张（防止承重主张悬空）；分诊在 L3/L4 强制前置一次便宜真实检验或 Hard Settlement Run（把版本与高赌注决策钉在外部现实准入门槛上）。`Exit Ticket` 作为 runtime 硬闸贯穿全程，由 GovernanceIR 承载其状态，本部分只引用、不重定义。

本部分关心"机器长什么样、怎么跑"；具体的 TypeChecker 规则全集 T1–T12、红队预算、CaseBank、Hard Settlement Run 的完整协议在后续部分展开，此处仅按名引用。

---

### 1.1 多趟编译架构 (Multi-pass Compiler)

把推理当作一次性"想到哪写到哪"是幻觉与标定偏差的温床：没有中间表示、没有类型检查、没有失败时的确定性行为。ARBITER-UPRK 改为**多趟编译**——每一趟（pass）读入一个明确的 IR、执行一个有限动作、产出下一个 IR 或交付物，并在失败时进入**确定性的失败行为**（降级 / 阻断 / 回填），而不是"继续往下编"。

编译被切成三段。**前端**做意图解析：把委托人的自然语言需求翻译为 `IntentIR`，并强制**先生成"验收标准 / 评判标准"（acceptance_criteria）再生成方案**。这一步是整个系统可审计性的入口——先把"什么算做对了"用外行能判断的语言钉死，方案才有可被抽查的靶子；顺序颠倒（先方案后补标准）会让评判标准沦为对既成方案的事后追认。**中端**做分析与攻击：类型检查（TypeChecker，规则 T1–T12）、数据流分析（追踪每条证据如何流向承重★主张，发现悬空的★主张）、红队模糊测试（red-team fuzzing，对承重主张主动构造证伪输入）、以及 **VoI 停机判定**（信息价值边际 vs 继续求证成本，决定何时停止收集证据，呼应 `Process Cost Meter`）。**后端**做代码生成：把通过检查的 IR 物化为多个目标物——`Project Brief`、`Reasoning Dossier`、`Decision Matrix`、`Execution Plan`、`TraceIR`（公共审计摘要，非隐藏思维链）。

| pass | 段 | 输入 IR | 动作 | 输出 IR / 物 | 失败时行为 |
|---|---|---|---|---|---|
| P1 意图解析 | 前端 | 自然语言需求 | NL→`IntentIR`；定 Cynefin 坐标、capability_profile、mode | `IntentIR`（含 acceptance_criteria 草案） | 需求歧义/无验收标准 → 阻断，回问委托人补 acceptance_criteria，不得继续 |
| P2 验收标准固化 | 前端 | `IntentIR` | 先于方案产出"外行可判断的评判标准"，逐条标可核查方式 | `IntentIR.acceptance_criteria`（冻结） | 标准不可被外行判断 → 降级重写为叶子级判据；仍不可 → 标 mode=探索并显式声明"暂无验收标准" |
| P3 候选生成 | 前端→中端 | `IntentIR` | 生成 candidate_actions 与初版 claims | `EpistemicIR`/`ActionIR` 草案 | 无可行候选 → 回 P1 重界定 objective_function/constraints |
| P4 类型检查 | 中端 | `ProjectIR` 草案 | 跑 T1–T12（T3 禁推测承重、T4 核心★需≥V3 等） | `GovernanceIR.type_errors[]` | 存在 severity=blocking 的 type error → `Exit Ticket` 置 invalid，禁止进入后端 |
| P5 数据流分析 | 中端 | `EpistemicIR`+`ActionIR` | 追踪 evidence→claim→action 的承重链路 | claim.evidence_refs、悬空★清单 | 承重★主张无证据流入 → 标 unsupported，降 V 级或阻断 |
| P6 红队模糊 | 中端 | 承重★主张集 | 按 `Attack Budget Sheet` 构造证伪者/对抗输入 | `GovernanceIR.red_team_attacks[]` | 主张被低成本证伪 → 撤回或降级；记入 TraceIR |
| P7 VoI 停机 | 中端 | unknowns+成本 | 比较信息价值边际与求证成本 | stop/continue 决策 + 理由 | 边际<成本仍未达承重门槛 → 标记残余不确定性，转判断/假设地位 |
| P8 物化生成 | 后端 | 通过检查的 `ProjectIR` | 渲染目标物、抽取 TraceIR、绑 Reproducibility Seal | Brief/Dossier/Matrix/Plan/`TraceIR` | `Exit Ticket`≠pass → 拒绝输出决策，只输出"为何无法交付"报告 |

> **降低的错误类别：** "先射箭后画靶"——AI 先给出流畅方案、再倒推一套迁就该方案的评判标准，使外行无法判断对错；以及无中间表示导致的"一步错步步错且无处下断点"。
> **外行如何检查：** 打开交付物，找 acceptance_criteria（验收标准）那一节，确认它在方案正文之前、且每条都能让你这个外行回答"做到没做到"。若你看不懂某条标准、或它实质等于"相信我做对了"，该 pass 不合格。

---

### 1.2 IR 体系：ProjectIR 四层拆分

推理的中间表示是 `ProjectIR`，分四层：`IntentIR`（意图层，要做什么、什么算成）、`EpistemicIR`（认识层，凭什么相信）、`ActionIR`（行动层，据此做什么）、`GovernanceIR`（治理层，凭谁的权限、过了哪些闸）。四层不是并列文档，而是**有依赖与编译顺序**的层：`IntentIR` → `EpistemicIR` → `ActionIR` → `GovernanceIR`，下层引用上层的字段且不得反向污染（认识层不得偷改意图、行动层不得绕过认识层证据、治理层只读校验不得篡改主张）。

**IntentIR（意图层）**

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| intent | string | 委托人一句话目标 | "把现有 PDF 解析脚本迁到新格式不丢字段" |
| domain | enum{清晰,繁杂,复杂,混沌} | Cynefin 坐标，定分诊起点 | 繁杂 |
| objective_function | string | 可比较的目标，越具体越好 | "字段保真率≥99%，迁移工时≤2 人日" |
| hard_constraints | string[] | 不可违反约束 | ["不改下游数据库 schema"] |
| soft_constraints | string[] | 可权衡约束 | ["尽量复用旧代码"] |
| stakeholders | object[] | 利益相关者及其关切 | [{who:"财务",care:"对账不断"}] |
| acceptance_criteria | object[] | 外行可判断的验收判据（先于方案） | [{crit:"抽 10 单对账一致",check:"外行比对两张表"}] |
| capability_profile | enum{外行,略懂,内行} | 委托人在本域的自评能力档 | 外行 |
| mode | enum{探索,收敛} | 当前是开放探索还是收敛交付 | 收敛 |

**EpistemicIR（认识层）**

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| claims | object[] | 主张；每条带三轴标签 + load_bearing★ | {text:"新格式无嵌套表",epistemic:数据,V:V2,weight:★} |
| └ epistemic_status | enum | 认识地位{定理/演绎,模型最优,数据,检索,启发,判断,假设,推测} | 数据(可独立验证) |
| └ V | enum V0–V5 | 验证成熟度 | V3 |
| └ load_bearing | enum{核心★,辅助,装饰} | 决策承重 | 核心★ |
| evidence | object[] | 证据；标来源根与新鲜度 | {provenance:"官方 schema 文档",freshness:"2026-05"} |
| └ provenance/source_root | string | 来源链与一手根 | 厂商规范 v3.2 §4 |
| └ freshness | date | 时效（供 T7 过期降级） | 2026-05-01 |
| └ independence | enum{独立,同源,自证} | 与其他证据是否独立 | 独立 |
| assumptions | string[] | 显式假设 | ["历史数据无脏字段"] |
| unknowns | object[] | 未知项 + VoI 估计 | [{q:"是否有隐藏分页",VoI:高}] |
| contradictions | object[] | 已识别的证据冲突 | [{a:claim#3,b:claim#7}] |

**ActionIR（行动层）**

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| candidate_actions | object[] | 候选行动及预期收益/风险 | [{id:A1,EU:.8,R:.2,cost:1d}] |
| decision_rule | enum/string | 决策规则 | argmax EU−λR−μCost / minimax regret |
| reality_contracts | ref[] | 绑定的 `Reality Contract` 指针 | [RC-2026-014] |
| reversibility | enum{可逆,有限可逆,不可逆} | 行动可逆性（喂 T12） | 有限可逆 |
| rollback | object | 撤销/回滚/kill 方案 | {how:"切回旧脚本",kill:"停作业开关"} |

**GovernanceIR（治理层）**

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| tool_permissions | object[] | 工具/数据访问授权清单 | [{tool:"prod-db",scope:只读}] |
| type_errors | object[] | T1–T12 命中项 + severity | [{rule:T4,sev:blocking}] |
| red_team_attacks | object[] | 红队尝试与结果 | [{atk:"构造空字段",broke:false}] |
| exit_ticket_status | enum{pass,invalid,pending} | `Exit Ticket` runtime 硬闸状态 | invalid |
| calibration_items | ref[] | 喂 `Calibration Scorecard` 的待结算项 | [CAL-22] |
| owners | object[] | 各承重判断的责任人 | [{claim#1:"委托人确认"}] |
| audit_summary | ref | 指向 `TraceIR` 的指针（非内联思维链） | TraceIR://run-1843 |

**四层如何挂到 prompt / skill / plugin / 评测**：`IntentIR` 与 `EpistemicIR` 的语义、三轴标签、acceptance_criteria 写法属 Layer 0 纯文本提示词（真理之源），任何平台可复现；`GovernanceIR` 的可确定化部分（T1–T12 命中检测、freshness 过期判定、`Exit Ticket` 闸门）硬化为 Claude skill（Layer 1）执行的代码；不可逆行动的工具授权与回滚挂钩落到 plugin/工具层执行；`acceptance_criteria` 与 primary endpoint 则挂到评测层，作为 Hard Settlement Run 的结算靶。

> **降低的错误类别：** 承重★主张悬空（无证据流入仍被当事实用）、证据"同源伪独立"被当多源交叉、时效过期的旧结论被当现状、以及"谁拍的板无人认领"的责任真空。
> **外行如何检查：** 在 Reasoning Dossier 里随手挑一条标了★（核心）的主张，顺着它的 evidence_refs 看：能不能找到至少一条独立、注明日期、来源是一手的证据？找不到，就是悬空★，该层不合格。

---

### 1.3 运行强度分诊 (L0–L4) 与 MVE-4

审计第④条：运行强度路由"不够硬"，入口处成本纪律可能失效——要么对小事过度动用全套机制（成本爆炸、用户弃用），要么对大事草率降级（漏掉致命错误）。回应不是"凭感觉降级"，而是一张**锋利、便宜、可复核、跨评判者一致**的 dispatch rubric。

分诊用两轴判定：**Cynefin 复杂度**（清晰/繁杂/复杂/混沌）× **赌注·可逆性**（错了多贵、能不能撤）。

| 赌注·可逆性 ＼ Cynefin | 清晰 | 繁杂 | 复杂 | 混沌 |
|---|---|---|---|---|
| 低赌注·可逆 | L0 | L1 | L1 | L2 |
| 中赌注·有限可逆 | L1 | L2 | L2 | L3 |
| 高赌注·难逆 | L2 | L3 | L3 | L4 |
| 不可逆/高危 | L3 | L4 | L4 | L4 |

每级强制开/可省的机制，以及是否需 Hard Settlement Run 前置：

| 级 | 典型特征 | 强制开的机制 | 可省的机制 | Hard Settlement Run 前置？ |
|---|---|---|---|---|
| L0 | 改名、取默认值、措辞 | 仅 MVE-4 三步法 | TypeChecker 全集、红队、Reality Contract | 否 |
| L1 | 低赌注、可逆、要留痕 | MVE-4 + TraceIR 留痕 | 红队、Reality Contract、Pre-mortem | 否 |
| L2 | 中赌注 | 全 TypeChecker(T1–T12) + TraceIR | 红队可减、Hard Settlement Run | 否 |
| L3 | 高赌注、难逆 | 全 TypeChecker + 红队 + Reality Contract + Pre-mortem；**承诺前强制一次便宜真实检验** | — | 否（但需一次便宜真实检验 ≥V4 小样本） |
| L4 | 不可逆/高危 | 全套 + **Hard Settlement Run 前置** + 异构/双人复核 + **T12 必检**（撤销/回滚/kill） | 无可省 | 是（预注册、绑 primary endpoint） |

**可照抄的 triage rubric（决策树 + 打分卡，目标耗时 < 90 秒）**：

```
triage(input):
  # 步骤1 两个硬问题(各10秒)
  reversible = ask("做错了能否在1天内撤销且无外溢损失?")   # 是/否
  blast      = ask("最坏后果是: 措辞瑕疵 / 返工 / 花钱或丢数据 / 不可逆或伤人?")
  # 步骤2 Cynefin定位(20秒): 因果是否清晰、是否需专家、是否首次遇到
  cyn = locate_cynefin(input)   # 清晰/繁杂/复杂/混沌
  # 步骤3 查矩阵 -> L候选
  L = matrix[blast_to_stake(blast, reversible)][cyn]
  # 步骤4 三个升级触发(任一命中即+1级, 封顶L4)
  if input.touches_money_or_irreversible(): L = max(L, L3)
  if input.requires_expert_and_capability=="外行": L = max(L, L3)   # 呼应 T10 专家委托门槛
  if blast == "不可逆或伤人": L = L4
  return L, reason   # reason 写入 TraceIR
```

打分卡形式（便于跨评判者一致）：四个二值问题各计权重，分数落桶。可逆性(撤不回=+3)、金额/数据(涉及=+2)、专家依赖(外行碰内行活=+2)、不确定性(混沌/首遇=+1)；总分 0→L0，1→L1，2–3→L2，4–5→L3，≥6 或命中"不可逆/伤人"→L4。

**如何把分流成本压到很低**：分诊只问 2 个硬问题 + 1 个 Cynefin 定位，不读全部证据、不跑 TypeChecker；它是常数时间的入口闸，不是一次小型推理。**如何让不同评判者对同一输入分流大体一致（呼应审计的可证伪测试）**：把"赌注/可逆性/专家依赖"做成二值问题而非连续主观打分，减少评分者方差；矩阵与打分卡是公开规则，任何两名复核者对同一 input 应得到相同或相邻一级（差 ≥2 级即记为分诊不一致事件，进 `Reliability Report` 抽测）。

**MVE-4 最小可行认识论三步法（仅 L0/L1 兜底）**：

1. 标出**唯一最承重★主张**及其认识地位（七选一）。
2. 给它配**一个外行可查的核查点或一个便宜证伪者**。
3. 写**一条撤销/反证条件**（什么一旦出现就推翻这步）。

L0 mini-contract 样例（变量改名 / 默认配置取值）：

```
MVE4-mini:
  load_bearing_claim: "把 timeout 默认值设为 30s 不会截断正常请求"
  epistemic_status:   判断             # 非定理、非实测
  layperson_check:    "翻 5 条历史请求耗时日志, 看最大值是否 < 30s"
  cheap_falsifier:    "若任一历史正常请求 > 30s, 此默认值错"
  undo_condition:     "线上出现 timeout 报错率上升 -> 改回原值并复盘"
```

**分诊本身是承重判断**：选错档位（把 L4 当 L1 草草放过）正是审计担忧的失败形态。因此每次分诊的 `L` 与 `reason` 都强制写入 `TraceIR`（含命中的升级触发器），事后由 `Reliability Report` 对历史分诊做抽测一致性核查——重放同一 input 给独立评判者，统计分级偏差分布；系统性偏低（高赌注被分到低强度）即触发 dispatch rubric 的回归修订，而不是让分诊悄悄漂移。

> **降低的错误类别：** 入口处成本纪律失效——对琐事过度动用全套机制（成本爆炸）或对高赌注/不可逆事项草率降级（漏掉致命错误）；以及"分诊全凭感觉、两个人分出两套强度"的不可复核。
> **外行如何检查：** 让 AI 报出本次的运行强度级别（L0–L4）和升到该级的理由（写在 TraceIR 里）。拿"做错了能不能在一天内撤回""会不会花钱或动真实数据"两个问题对一遍——如果会花钱/不可逆却被定成 L0/L1，分诊就是错的。

---

### 本部分 降错 / 可检查 总览

| 机制 | 降低的错误类别 | 外行检查动作（30 秒–5 分钟） |
|---|---|---|
| 1.1 多趟编译 / 前端先产验收标准 | "先射箭后画靶"；无中间表示导致无处下断点 | 确认 acceptance_criteria 出现在方案正文之前，且每条你都能判"做到没做到" |
| 1.1 中端数据流分析 + 红队 | 承重主张被低成本证伪却仍输出；证据未真正流向★主张 | 在 TraceIR 里看红队是否对★主张构造过证伪者，结果是否记录 |
| 1.2 IntentIR/acceptance_criteria | 评判标准被事后追认、不可被外行判断 | 挑一条验收标准，确认它不是"相信我"，而是你能独立比对的动作 |
| 1.2 EpistemicIR 证据三轴 + 数据流 | 承重★主张悬空；同源伪独立；时效过期当现状 | 挑一条★主张，顺 evidence_refs 找一条独立、带日期、一手的证据 |
| 1.2 GovernanceIR owners/exit_ticket | 责任真空；无硬闸放行无效 run | 看 exit_ticket_status 是否 pass，每条★主张是否有 owner 认领 |
| 1.3 L0–L4 分诊 rubric | 入口成本纪律失效；高赌注被草率降级 | 用"能否一天内撤回 / 是否花钱动数据"复核 AI 报出的强度级别 |
| 1.3 MVE-4 三步法 | L0/L1 小事也无核查点、无撤销条件 | 看 mini-contract 是否给了外行可查点和一条撤销条件 |
| 1.3 分诊一致性抽测 | 分诊全凭感觉、评判者间不一致、强度悄悄漂移 | 把同一需求另问一次，看分出的强度级别是否一致或相邻 |

# 01 · 分诊与 IR 体系（深度参考）

## 用途：执行「接到任务 → 定运行强度 → 把意图编译成 ProjectIR 四层」时按需查阅。

本文件是操作级查表，不是概览。术语以 `00_frontmatter.md` 为单一真理来源：IR 四层 = IntentIR/EpistemicIR/ActionIR/GovernanceIR；三轴 = 认识地位/验证成熟度 V0–V5/决策承重；运行强度 L0–L4。任何冲突以术语表为准。

---

## A. 多趟编译：八个 pass（P1–P8）

编译切三段：**前端**（意图解析 P1–P3）→ **中端**（分析与攻击 P4–P7）→ **后端**（物化 P8）。每趟读一个明确 IR，执行一个有限动作，产出下一个 IR/物；失败时进入**确定性失败行为**（降级 / 阻断 / 回填），不得「继续往下编」。

| pass | 段 | 输入 IR | 动作 | 输出 IR / 物 | 失败时行为（确定性） |
|---|---|---|---|---|---|
| P1 意图解析 | 前端 | 自然语言需求 | NL→`IntentIR`；定 Cynefin 坐标、capability_profile、mode | `IntentIR`（含 acceptance_criteria 草案） | 需求歧义 / 无验收标准 → **阻断**，回问委托人补 acceptance_criteria，不得继续 |
| P2 验收标准固化 | 前端 | `IntentIR` | **先于方案**产出「外行可判断的评判标准」，逐条标可核查方式 | `IntentIR.acceptance_criteria`（冻结） | 标准不可被外行判断 → 降级重写为叶子级判据；仍不可 → 标 mode=探索并显式声明「暂无验收标准」 |
| P3 候选生成 | 前端→中端 | `IntentIR` | 生成 candidate_actions 与初版 claims | `EpistemicIR`/`ActionIR` 草案 | 无可行候选 → 回 P1 重界定 objective_function/constraints |
| P4 类型检查 | 中端 | `ProjectIR` 草案 | 跑 T1–T12（T3 禁推测承重、T4 核心★需 ≥V3 等） | `GovernanceIR.type_errors[]` | 存在 severity=blocking 的 type error → `Exit Ticket` 置 invalid，**禁止进入后端** |
| P5 数据流分析 | 中端 | `EpistemicIR`+`ActionIR` | 追踪 evidence→claim→action 的承重链路 | claim.evidence_refs、悬空★清单 | 承重★主张无证据流入 → 标 unsupported，**降 V 级或阻断** |
| P6 红队模糊 | 中端 | 承重★主张集 | 按 `Attack Budget Sheet` 构造证伪者/对抗输入 | `GovernanceIR.red_team_attacks[]` | 主张被低成本证伪 → 撤回或降级；记入 `TraceIR` |
| P7 VoI 停机 | 中端 | unknowns + 成本 | 比较信息价值边际 vs 继续求证成本 | stop/continue 决策 + 理由 | 边际<成本仍未达承重门槛 → 标记残余不确定性，转判断/假设地位 |
| P8 物化生成 | 后端 | 通过检查的 `ProjectIR` | 渲染目标物、抽取 TraceIR、绑 Reproducibility Seal | Brief/Dossier/Matrix/Plan/`TraceIR` | `Exit Ticket`≠pass → **拒绝输出决策**，只输出「为何无法交付」报告 |

**前端关键纪律**：acceptance_criteria 必须**先于方案**产出。顺序颠倒（先方案后补标准）会让评判标准沦为对既成方案的事后追认（「先射箭后画靶」）。
**后端目标物**：`Project Brief`、`Reasoning Dossier`、`Decision Matrix`、`Execution Plan`、`TraceIR`（公共审计摘要，**≠** 隐藏思维链）。

> 降错 / 外行可检查：打开交付物找 acceptance_criteria 一节，确认它在方案正文**之前**、每条你这个外行都能回答「做到没做到」；若某条实质等于「相信我做对了」，该 pass 不合格。

---

## B. ProjectIR 四层完整字段表

四层有**依赖与编译顺序**：`IntentIR` → `EpistemicIR` → `ActionIR` → `GovernanceIR`。下层引用上层字段、**不得反向污染**（认识层不得偷改意图、行动层不得绕过认识层证据、治理层只读校验不得篡改主张）。

### B.1 IntentIR（意图层：要做什么、什么算成）

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| intent | string | 委托人一句话目标 | "把现有 PDF 解析脚本迁到新格式不丢字段" |
| domain | enum{清晰,繁杂,复杂,混沌} | Cynefin 坐标，定分诊起点 | 繁杂 |
| objective_function | string | 可比较的目标，越具体越好 | "字段保真率≥99%，迁移工时≤2 人日" |
| hard_constraints | string[] | 不可违反约束 | ["不改下游数据库 schema"] |
| soft_constraints | string[] | 可权衡约束 | ["尽量复用旧代码"] |
| stakeholders | object[] | 利益相关者及其关切 | [{who:"财务",care:"对账不断"}] |
| acceptance_criteria | object[] | 外行可判断的验收判据（**先于方案**） | [{crit:"抽 10 单对账一致",check:"外行比对两张表"}] |
| capability_profile | enum{外行,略懂,内行} | 委托人在本域的自评能力档 | 外行 |
| mode | enum{探索,收敛} | 当前是开放探索还是收敛交付 | 收敛 |

### B.2 EpistemicIR（认识层：凭什么相信）

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| claims | object[] | 主张；每条带三轴标签 + load_bearing★ | {text:"新格式无嵌套表",epistemic:数据,V:V2,weight:★} |
| └ epistemic_status | enum | 认识地位（七/八选一，见 C.1） | 数据(可独立验证) |
| └ V | enum V0–V5 | 验证成熟度 | V3 |
| └ load_bearing | enum{核心★,辅助,装饰} | 决策承重 | 核心★ |
| evidence | object[] | 证据；标来源根与新鲜度 | {provenance:"官方 schema 文档",freshness:"2026-05"} |
| └ provenance/source_root | string | 来源链与**一手根**（喂 T11 同源报警） | 厂商规范 v3.2 §4 |
| └ freshness | date | 时效（供 T7 过期降级/冻结） | 2026-05-01 |
| └ independence | enum{独立,同源,自证} | 与其他证据是否独立 | 独立 |
| assumptions | string[] | 显式假设 | ["历史数据无脏字段"] |
| unknowns | object[] | 未知项 + VoI 估计（喂 P7 停机） | [{q:"是否有隐藏分页",VoI:高}] |
| contradictions | object[] | 已识别的证据冲突 | [{a:claim#3,b:claim#7}] |

### B.3 ActionIR（行动层：据此做什么）

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| candidate_actions | object[] | 候选行动及预期收益/风险 | [{id:A1,EU:.8,R:.2,cost:1d}] |
| decision_rule | enum/string | 决策规则 | argmax EU−λR−μCost / minimax regret |
| reality_contracts | ref[] | 绑定的 `Reality Contract` 指针 | [RC-2026-014] |
| reversibility | enum{可逆,有限可逆,不可逆} | 行动可逆性（**喂 T12**） | 有限可逆 |
| rollback | object | 撤销/回滚/kill 方案 | {how:"切回旧脚本",kill:"停作业开关"} |

### B.4 GovernanceIR（治理层：凭谁的权限、过了哪些闸）

| 字段名 | 类型 | 含义 | 示例 |
|---|---|---|---|
| tool_permissions | object[] | 工具/数据访问授权清单 | [{tool:"prod-db",scope:只读}] |
| type_errors | object[] | T1–T12 命中项 + severity | [{rule:T4,sev:blocking}] |
| red_team_attacks | object[] | 红队尝试与结果 | [{atk:"构造空字段",broke:false}] |
| exit_ticket_status | enum{pass,invalid,pending} | `Exit Ticket` runtime 硬闸状态 | invalid |
| calibration_items | ref[] | 喂 `Calibration Scorecard` 的待结算项 | [CAL-22] |
| owners | object[] | 各承重判断的责任人 | [{claim#1:"委托人确认"}] |
| audit_summary | ref | 指向 `TraceIR` 的指针（**非内联思维链**） | TraceIR://run-1843 |

**四层挂到哪一层（Layer 0/1/工具/评测）**：

| IR 内容 | 落点 |
|---|---|
| IntentIR/EpistemicIR 语义、三轴标签、acceptance_criteria 写法 | Layer 0 纯文本提示词（真理之源，任何平台可复现） |
| GovernanceIR 可确定化部分（T1–T12 命中检测、freshness 过期判定、Exit Ticket 闸门） | 硬化为 Claude skill（Layer 1）执行的代码 |
| 不可逆行动的工具授权与回滚挂钩 | plugin/工具层执行 |
| acceptance_criteria 与 primary endpoint | 评测层，作 Hard Settlement Run 的结算靶 |

> 降错 / 外行可检查：在 Reasoning Dossier 里随手挑一条标★主张，顺其 evidence_refs 看——能否找到至少一条**独立、注明日期、来源一手**的证据？找不到即悬空★，该层不合格。

---

## C. 三轴标签枚举（编译 EpistemicIR 时填）

### C.1 轴① 认识地位（epistemic_status，八选一）

`定理/演绎` · `模型最优` · `数据（可独立验证）` · `检索（来源需信任）` · `启发` · `判断` · `假设` · `推测`

注：`推测`不得承重（T3）；务必区分`定理/演绎`（可证最优）与`模型最优`（仅模型内最优）。

### C.2 轴② 验证成熟度 V0–V5

| 级 | 含义 | 外行确认方式 |
|---|---|---|
| V0 | 未验证断言 | 无来源、无核查路径 |
| V1 | 内部一致性检查通过 | 逻辑自洽，但未对外 |
| V2 | 多源交叉 / 独立复算 | 两条**不同根**来源或可重算 |
| V3 | 外部一手来源核实 | 可打开的一手出处 |
| V4 | 真实环境小样本交割 | 一次小规模 Hard Settlement 有结果 |
| V5 | 全量现实结算 + 可复现回归 | 到期结算 + 分布化回归断言 |

### C.3 轴③ 决策承重（load_bearing）

`核心★`（该主张为假则结论崩塌）· `辅助` · `装饰`。★ 主张**强制填审计信封**并受 Exit Ticket 约束。

---

## D. L0–L4 分诊 rubric / 打分卡（可照抄）

分诊用两轴判定：**Cynefin 复杂度**（清晰/繁杂/复杂/混沌）× **赌注·可逆性**（错了多贵、能不能撤）。目标耗时 < 90 秒；只问 2 个硬问题 + 1 个 Cynefin 定位，**不读全部证据、不跑 TypeChecker**——它是常数时间入口闸，不是小型推理。

### D.1 分诊矩阵（赌注·可逆性 × Cynefin → L 候选）

| 赌注·可逆性 ＼ Cynefin | 清晰 | 繁杂 | 复杂 | 混沌 |
|---|---|---|---|---|
| 低赌注·可逆 | L0 | L1 | L1 | L2 |
| 中赌注·有限可逆 | L1 | L2 | L2 | L3 |
| 高赌注·难逆 | L2 | L3 | L3 | L4 |
| 不可逆/高危 | L3 | L4 | L4 | L4 |

### D.2 各级强制/可省机制 + Hard Settlement Run 前置

| 级 | 典型特征 | 强制开的机制 | 可省的机制 | Hard Settlement Run 前置？ | 兜底/降级 |
|---|---|---|---|---|---|
| L0 | 改名、取默认值、措辞 | 仅 MVE-4 三步法 | TypeChecker 全集、红队、Reality Contract | 否 | — |
| L1 | 低赌注、可逆、要留痕 | MVE-4 + TraceIR 简版留痕 | 红队、Reality Contract、Pre-mortem | 否 | — |
| L2 | 中赌注 | 全 TypeChecker(T1–T12) + TraceIR | 红队可减、Hard Settlement Run | 否 | 可降级 |
| L3 | 高赌注、难逆 | 全 TypeChecker + 红队 + Reality Contract + Pre-mortem；**承诺前强制一次便宜真实检验 ≥V4 小样本** | — | 否（但需一次便宜真实检验） | **不可降级** |
| L4 | 不可逆/高危 | 全套 + **Hard Settlement Run 前置** + 异构/双人复核 + **T12 必检**（撤销/回滚/kill） | 无可省 | **是**（预注册、绑 primary endpoint） | **禁止降级** |

### D.3 决策树伪代码（照抄）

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

### D.4 打分卡形式（便于跨评判者一致）

四个二值问题各计权重，分数落桶：

| 维度 | 命中条件 | 权重 |
|---|---|---|
| 可逆性 | 撤不回 | +3 |
| 金额/数据 | 涉及 | +2 |
| 专家依赖 | 外行碰内行活 | +2 |
| 不确定性 | 混沌/首遇 | +1 |

**落桶**：总分 0→L0，1→L1，2–3→L2，4–5→L3，**≥6 或命中「不可逆/伤人」→L4**。

**为何二值而非连续打分**：把「赌注/可逆性/专家依赖」做成二值问题减少评分者方差。矩阵与打分卡是公开规则，任何两名复核者对同一 input 应得到相同或相邻一级；**差 ≥2 级 = 分诊不一致事件**，进 `Reliability Report` 抽测。

**分诊本身是承重判断**：选错档位（把 L4 当 L1 草草放过）正是审计第④条担忧的失败形态。每次分诊的 `L` 与 `reason`（含命中的升级触发器）强制写入 `TraceIR`；事后由 `Reliability Report` 重放同一 input 给独立评判者，统计分级偏差；系统性偏低（高赌注被分到低强度）触发 rubric 回归修订，而非任分诊悄悄漂移。

> 降错 / 外行可检查：让 AI 报出本次运行强度（L0–L4）和升级理由（写在 TraceIR 里）。用「做错了能否一天内撤回」「会不会花钱/动真实数据」对一遍——若会花钱/不可逆却被定成 L0/L1，分诊就是错的。

---

## E. MVE-4 最小可行认识论三步法（仅 L0/L1 兜底）

1. 标出**唯一最承重★主张**及其认识地位（C.1 八选一）。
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

> 降错 / 外行可检查：看 mini-contract 是否同时给了外行可查点**和**一条撤销条件；缺任一即 MVE-4 不合格。

---

## F. 本部分 降错 / 可检查 总览

| 机制 | 降低的错误类别 | 外行检查动作（30 秒–5 分钟） |
|---|---|---|
| 多趟编译 / 前端先产验收标准 | 「先射箭后画靶」；无中间表示无处下断点 | 确认 acceptance_criteria 在方案正文之前，每条你都能判「做到没做到」 |
| 中端数据流分析 + 红队 | 承重主张被低成本证伪却仍输出；证据未真正流向★主张 | 在 TraceIR 看红队是否对★主张构造过证伪者、结果是否记录 |
| IntentIR/acceptance_criteria | 评判标准被事后追认、不可被外行判断 | 挑一条验收标准，确认它不是「相信我」而是你能独立比对的动作 |
| EpistemicIR 证据三轴 + 数据流 | 承重★主张悬空；同源伪独立；时效过期当现状 | 挑一条★主张，顺 evidence_refs 找一条独立、带日期、一手的证据 |
| GovernanceIR owners/exit_ticket | 责任真空；无硬闸放行无效 run | 看 exit_ticket_status 是否 pass、每条★主张是否有 owner 认领 |
| L0–L4 分诊 rubric | 入口成本纪律失效；高赌注被草率降级 | 用「能否一天内撤回 / 是否花钱动数据」复核 AI 报出的强度 |
| MVE-4 三步法 | L0/L1 小事也无核查点、无撤销条件 | 看 mini-contract 是否给了外行可查点和一条撤销条件 |
| 分诊一致性抽测 | 分诊全凭感觉、评判者间不一致、强度悄悄漂移 | 把同一需求另问一次，看分出的强度是否一致或相邻 |

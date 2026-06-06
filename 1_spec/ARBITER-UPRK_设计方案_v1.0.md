# ARBITER-UPRK 完整系统设计方案 · v1.0

**AI 辅助项目保证编译器 / 通用项目推理内核（AI-Assisted Project Assurance Compiler / Universal Project Reasoning Kernel）**

| 项 | 值 |
|---|---|
| 版本 | v1.0（首个具约束力的规格定稿；前身 v0.1–v0.5 为无约束力探索日志） |
| 日期 | 2026-06-05 |
| 状态 | 规格定稿 · 但**未经一次 Hard Settlement Run 外部结算**，故对外部正确性主张一律标 V≤2（见 §0.3） |
| Layer 0（真理之源） | 本文件 + 可移植纯文本提示词，脱离代码自足，任何模型可粘贴运行 |
| Layer 1（加固超集） | Claude skill：把本文件中可确定化的检查硬化为 runtime 代码（TypeChecker、Exit Ticket 硬闸、字段完整性 lint） |
| 适用模型 | Claude / GPT / Gemini / Codex（跨平台；只有 Claude 有 skill，故纯文本是底座） |

---

## 0.1 这份文档是什么、不是什么

**是什么。** 一套规范 AI 如何为**外行委托人**推进项目的工程化协议，外加可照建的文件结构（Runpack，见附录）。它把"让 AI 更严谨"重述为一个治理问题：**让 AI 的每一步都能被一个不懂该领域的人抽查**，并同时防住两类失败——(a) AI 自信的幻觉/错误；(b) 委托人**自身**的标定偏差（好高骛远、过度谨慎、被流畅口才唬住）。

**不是什么。** 不是提示词大全，不是"思维链展示器"，不是保证正确性的银弹。本协议**不假装能消除**"验证者无穷回归"（执行检查的 AI 可以谎称自己已遵守协议，而外行看不出来）。它的诚实目标是有界的：**错得更少、被抓得更早**。它通过三颗牙提高"未被发现之错误"的代价——分解到外行可核查的叶子、对抗 pass、异构/现实结算。

**核心反转（贯穿全文）。** 因为系统必须在不保证有代码执行的模型上运行，可审计性只能依赖那个在所有模型上都成立的机制：**把每一条承重主张解释到委托人能跟上、能抽查的颗粒度。流畅不是证据，自信不是证据。** 一条委托人无法核查、也无法被帮着核查的主张，必须**被标记，而非被断言**。

---

## 0.2 一页摘要（BLUF）

ARBITER-UPRK 把一次推理建模成一次**多趟编译**：自然语言意图 → 四层中间表示（ProjectIR）→ 类型检查与对抗 → 受门禁约束的多目标物输出。它的六个子系统与一条贯穿红线如下：

| 部分 | 子系统 | 一句话职责 |
|---|---|---|
| 一 | 运行态架构 | 多趟编译 + ProjectIR 四层 + L0–L4 强度分诊，让严谨程度由问题**赌注**而非偏好决定 |
| 二 | 良类型系统 | 三轴标签 + TypeChecker（T1–T12）+ EQV-triage，把"哪条主张承重、它的认识地位与成熟度"变成**可机判的硬约束** |
| 三 | 运行时资产 | TraceIR / Reality Contract / Exit Ticket / 可复现性印章，把推理结果接到**外部现实结算**与**runtime 硬闸** |
| 四 | 对抗与记忆 | Attack Budget / CaseBank·RBR / Pre-·Post-mortem，把推理失败当**可写回归测试的 bug** |
| 五 | 反膨胀与测量学 | Process Cost Meter / Sunset Policy / Calibration Scorecard / Reliability Report，让系统**会做减法、会对账**，且测量学自身被封顶 |
| 六 | 部署与团队 | STPA·UCCA 控制结构 + 五节点分工 + Decision Diff，把**认知输出当控制动作**治理，把版本升级钉到外部现实 |
| 红线 | **Hard Settlement Run** | 唯一对抗"缸中之脑"的终止符：一切机制最终都必须能被一次**预注册、绑外部现实结算**的对照运行证明"改了行动 / 抓了错" |

**贯穿全文的两条强制原则（降错 / 可检查）。** 每一个机制都必须显式回答两问：它**降低了哪一类错误**，以及**外行如何用 30 秒~5 分钟抽查它是否在真正运转**。凡不能回答第二问的机制，按本系统自己的规则进入 Sunset。

---

## 0.3 对独立对抗审计的正面回应（"缸中之脑"如何被关闭）

v0.5 被一次独立对抗审计判 **4/10**，核心指控是**"缸中之脑"**：拥有越来越精致的内部校验与测量学，却从未接到任何"对外部现实可结算"的真实案例上，治理层有退化为"礼仪层"之险。v1.0 不回避这一击——它把审计的每一条阻断/重大发现，绑定到一个**具体的、可被外行检查的 runtime 机制**上，并诚实登记**残余风险**。

| # | 审计发现（严重度） | v1.0 关闭机制 | 落在 | 残余风险（不掩盖） |
|---|---|---|---|---|
| ① | 协议仍是"可绕过的治理"，不是硬约束（Blocking） | **Exit Ticket 升为 runtime hard gate**：承重主张未降到可查叶子、或有 blocking 型 type error → **判 run invalid，拒绝出决策**（非附注） | 二、三 | 纯文本平台上"硬闸"靠强制解释而非代码强制，仍可被刻意绕过；故 Layer 1 用代码加固 |
| ② | 版本升级未被"外部现实准入门槛"钉住（Blocking） | **Decision Diff 最高门槛 = 一次 Hard Settlement Run 的外部结果**；无外部结算支撑的"改进" verdict 最多为 inconclusive | 六 | 组织 Hard Settlement Run 有真实成本，可能拖慢迭代——这是有意的摩擦 |
| ③ | 五个种子案例异质且浅，归因脆（Major） | **CaseBank 的 regression 分区强制"同类任务重复 + ablation/matched comparison"**，而非靠 5 个异质种子归因 | 四 | 重复运行成本高；早期样本仍小，归因区间宽——已用统计停机规则诚实承认"证据不足" |
| ④ | 运行强度路由不够硬，入口成本纪律可能失效（Major） | **L0–L4 固定 triage rubric**（Cynefin×赌注两轴打分卡），分流成本低、跨评判者一致；并由 Reliability Report 抽测分流一致性 | 一 | rubric 边界个案仍有分歧；分诊本身是承重判断，可能误分 |
| ⑤ | 系统向"可测代理变量"漂移，真实正确性缺主地板（Major） | **测量学封顶规则**：任何新测量层必须在 N 个版本内被一次 Hard Settlement Run 证明"改了行动/抓了错"，否则进 Sunset | 五 | "改了行动"本身的度量也可能被 Goodhart；故以 primary endpoint 压顶 |
| ⑥ | 缺预注册的单一总成功判据（Major） | **预注册 primary endpoint**："相同人时预算下，真实案例 next-step 决策质量是否优于 baseline"，压住一切二级仪表 | 六 | 单一终点可能过窄；保留二级仪表作辅助但不得僭越 |
| 自反 | Sunset 的 deferred verdict 边界太松，会反噬反膨胀（最严重 self-undermining） | **deferred verdict 有界、默认拒绝、需独立审计人签字、宽限封顶 ≤1 个收益窗口**；burden 始终在组件 | 五 | 收益窗口长度本身难定，仍可能定太短/太长 |

**一句话立场。** v1.0 的价值主张**不是**"我们设计了更聪明的自我审计"，而是**"我们把每一处自我审计都钉了一根通向外部现实的桩，并诚实标注了哪些桩还没落地"**。在第一次 Hard Settlement Run 完成之前，本文件中所有关于"系统能让决策更真"的主张，其验证成熟度上限为 **V2**（内部论证/示例），不得宣称为 V4/V5。

---

## 0.4 设计不变量（不可妥协）

1. 生成可以跳跃（探索模式自由溯因）；**未过 Exit Ticket 闸门者不得进入最终决策**。
2. 严谨由**分诊选定**——绝不制造问题承载不了的数学（伪严谨 = 幻觉穿的戏服）。
3. 解释到声明的**能力档**；流畅不是证据。
4. **标记，别糊弄**：降不到可核查层级，就显式弃权并说明原因。
5. 永远区分**可证最优（定理）**与**模型最优**。
6. 主动给委托人缺的**基率 / 外部视角**，对治其标定偏差。
7. 服务委托人的**利益**——包括在他标定失准时**纠正他**。
8. **（v1.0 新增）一切内部测量最终锚定外部现实**：任何机制若长期不能被一次现实结算证明"改了行动/抓了错"，进 Sunset。

---

## 0.5 降错 / 可检查 元原则

这是全文的强制写作约束，也是系统对自身膨胀的免疫机制：

- **降错**：每个机制必须指明它降低的**具体错误形态**（如"把同源证据当独立证据"、"把模型最优写成定理"），而非泛泛声称"提升质量"。说不清降哪类错的机制，是装饰。
- **可检查**：每个机制必须给出一个**外行可在 30 秒~5 分钟内、不依赖 AI 解释**完成的抽查动作（如"打开 `claims/claim_store.csv`，随机抽一条 `load_bearing=true` 的主张，问它的证伪者是什么"）。检查不了的机制，等于不存在。

全文每个机制小节以这两行收尾；每部分以一张"降错 / 可检查 总览"表收尾。

---

## 0.6 全局术语表（单一真理来源 / Single Source of Truth）

下表是六个部分共享的钉死定义；任何部分若与此表冲突，以此表为准。

### 运行强度

| 级 | 名称 | Cynefin × 赌注 | 强制机制 | 兜底 |
|---|---|---|---|---|
| L0 | 琐碎 | 清晰 / 低赌注 / 可逆 | 仅 MVE-4 三步 | — |
| L1 | 低赌注留痕 | 清晰~繁杂 / 低赌注 | MVE-4 + TraceIR 简版 | — |
| L2 | 中赌注 | 繁杂 / 中赌注 | 全 TypeChecker + TraceIR | 可降级 |
| L3 | 高赌注 | 复杂 / 高赌注 | + 红队 + Reality Contract + Pre-mortem，承诺前一次便宜真实检验 | 不可降级 |
| L4 | 不可逆/高危 | 复杂~混沌 / 不可逆 | 全套 + **Hard Settlement Run 前置** + 异构/双人复核 + T12 必检 | 禁止降级 |

**MVE-4（最小可行认识论）三步法**（L0/L1 兜底）：① 标出唯一最承重★主张及其认识地位；② 给它配一个外行可查核查点或便宜证伪者；③ 写一条撤销/反证条件。

### 三轴标签

- **轴① 认识地位**：`定理/演绎` · `模型最优` · `数据（可独立验证）` · `检索（来源需信任）` · `启发` · `判断` · `假设` · `推测`。
- **轴② 验证成熟度 V0–V5**：

| 级 | 含义 | 外行确认方式 |
|---|---|---|
| V0 | 未验证断言 | 无来源、无核查路径 |
| V1 | 内部一致性检查通过 | 逻辑自洽，但未对外 |
| V2 | 多源交叉 / 独立复算 | 两条**不同根**来源或可重算 |
| V3 | 外部一手来源核实 | 可打开的一手出处 |
| V4 | 真实环境小样本交割 | 一次小规模 Hard Settlement 有结果 |
| V5 | 全量现实结算 + 可复现回归 | 到期结算 + 分布化回归断言 |

- **轴③ 决策承重**：`核心★`（该主张为假则结论崩塌）· `辅助` · `装饰`。★ 主张强制填审计信封并受 Exit Ticket 约束。

### 资产名（统一拼写，跨部分一致）

`ProjectIR` · `IntentIR` · `EpistemicIR` · `ActionIR` · `GovernanceIR` · `TraceIR`（公共审计摘要，**≠** 隐藏思维链）· `Reality Contract` · `Exit Ticket`（runtime 硬闸）· `Reproducibility Seal` · `Attack Budget Sheet` · `CaseBank` · `RBR`（Reasoning Bug Report）· `Process Cost Meter` · `Sunset Policy` · `Graveyard` · `Calibration Scorecard` · `Reliability Report` · `Decision Diff` · `EQV-triage` · `Hard Settlement Run` · `primary endpoint`。

### TypeChecker 钉死规则（完整 T1–T12 见第二部分）

`T3` 禁止推测承重 · `T4` 核心★强制外部事实验证（≥V3）· `T7` 时效过期降级/冻结 · `T10` 专家委托门槛 · `T11` 证据同源报警（source_root 相同）· `T12` 不可逆行动前绑撤销/回滚/kill。

---

## 0.7 阅读地图

本方案由七个文件拼接而成，建议按序阅读；急用者可先读 §0.2 摘要、§0.3 审计回应，再直接跳到附录的 Runpack 与 Hard Settlement Run 预注册模板。

| 文件 | 内容 |
|---|---|
| 00 前言（本文件） | 定位 / 摘要 / 审计回应 / 不变量 / 术语表 |
| 第一部分 | 运行态架构：多趟编译 · ProjectIR 四层 · L0–L4 分诊 · MVE-4 |
| 第二部分 | 良类型系统：三轴标签 · TypeChecker T1–T12 · EQV-triage |
| 第三部分 | 运行时资产：TraceIR · 可复现性印章 · Reality Contract · Exit Ticket |
| 第四部分 | 对抗与记忆：Attack Budget · CaseBank·RBR · Pre-/Post-mortem |
| 第五部分 | 反膨胀与测量学：Process Cost Meter · Sunset · Calibration Scorecard · Reliability Report |
| 第六部分 | 部署与团队：STPA·UCCA · 五节点分工 · Decision Diff |
| 附录 Runpack | 可照建文件树 · 资产↔文件映射 · 运行生命周期 · Hard Settlement Run 预注册模板 · v1.0 自审 |

---

<div style="page-break-after: always;"></div>

---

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

<div style="page-break-after: always;"></div>

---

## 第二部分：认识论防御与良类型系统 (TypeChecker & Epistemic Defense)

本部分定义 EpistemicIR 上的类型系统与其强制机制。设计立场：认识论防御不是写在协议里的"应该"，而是作用于 ProjectIR 的可机器/人判定的类型检查；其结论以 `type_errors` 形式喂给 Exit Ticket。任何 `severity=blocking` 的 type error 未解决，Exit Ticket 即判 run invalid，禁止输出决策。这正面关闭审计问题①（可绕过的治理）：TypeChecker 是 runtime 硬约束而非建议。三轴标签（2.1）是类型，TypeChecker（2.2）是检查器，EQV-triage（2.3）是把"证据有多硬"压成对 V 轴的离散降级触发。

### 2.1 三轴标签系统

每条进入 EpistemicIR 的主张携带三个正交轴。三轴各自独立赋值，组合才构成一条主张的"类型"。承重判定（轴③）决定该主张是否触发强制信封与硬闸。

**轴① 认识地位**（这条主张"凭什么成立"）

| 枚举 | 判定标准 | 误用风险 | 正确写法 |
|---|---|---|---|
| 定理/演绎 (THEOREM) | 在明示的形式系统/假设下已形式化证明，结论由前提演绎必然得出 | 把经验主张或近似当定理；省略成立的假设域 | "在假设 A1–A3 下，由 X 演绎得 Y（系统：…）" |
| 模型最优 (MODEL-OPT) | 仅在明确陈述的模型/目标/约束下为最优或为真，模型本身可被攻击 | **伪装成定理——裹数学的幻觉头号通道**；隐去模型把"模型内最优"读成"现实最优" | "在模型 M（目标 g、约束 C）下最优；M 的可攻击点：…" |
| 数据 (DATA) | 关于世界的主张，**委托人能独立验证其来源**（可打开、可重算、可复现） | 与检索混淆，把不可独立核查的来源当作可验证数据 | "据 <可打开指针>，值=…；外行可自行重算/复现路径：…" |
| 检索 (RETRIEVED) | 来自本身需要信任的来源，**无独立核查途径** | 冒充数据；省略"需信任"这一前提 | "据 <来源>（需信任，无独立核查途径），…" |
| 启发 (HEURISTIC) | 看似合理的论证，未经证明 | 当作结论承重 | "启发式：…（未证明）" |
| 判断 (JUDGMENT) | 一次下注/取舍，依赖未消解的不确定性 | 不给押注反对的活备选，伪装成数据/定理 | "判断：选 X 而非 Y（活备选 Y 的理由：…）" |
| 假设 (ASSUMPTION) | 当作给定、标记待审 | 沉默地承重，从不回审 | "假设：…（待审；证伪它会推翻：…）" |
| 推测 (SPECULATION) | 一次生成性跳跃，尚未辩护 | 在收敛终稿/承重位残留 | "推测：…（收敛前必须了结或丢弃）" |

钉死项：**数据 vs 检索 的唯一判据是"委托人能否独立验证来源"**——能打开、能重算、能复现 → 数据；只能信 → 检索。**模型最优严禁标为定理**，二者混淆由 T2 报 blocking。

**轴② 验证成熟度 V0–V5**（这条主张"被现实压到了哪一级"）

| 级 | 达成条件 | 外行如何确认到了这级 |
|---|---|---|
| V0 | 未验证断言，仅有生成 | 文档里只有结论，没有任何检查记录 |
| V1 | 内部一致性：与同一 run 内其它主张、单位、前提无矛盾 | 看 TraceIR 是否有一致性检查通过项；自查结论是否自相矛盾 |
| V2 | 多源交叉或独立复算：≥2 个互不同源的来源一致，或换一条路径重算得同结果 | 让 AI 列出 ≥2 个来源并点开看是否真不同源；自己用计算器复算关键数 |
| V3 | 外部一手来源核实：直接核对一手出处（原始文档/规范/实测） | 打开 AI 给的一手出处链接，确认结论确在其中 |
| V4 | 真实环境小样本交割：在真实环境跑通一个小样本并产出可观测结果 | 看是否有一次真实运行的产物（截图/日志/输出），而非"应该能" |
| V5 | 全量现实结算且有可复现回归：全量交付被现实结算，且 Reproducibility Seal 下可重跑回归 | 索要回归脚本/Seal，确认重跑得同结果；看 Reliability Report |

**轴③ 决策承重**（这条主张为假，结论会怎样）

| 枚举 | 判定标准 | 后果 |
|---|---|---|
| 核心 ★ | **该主张为假 → 结论崩塌** | 强制审计信封；受 T3/T4 钉死；受 Exit Ticket 硬闸 |
| 辅助 | 为假会削弱但不推翻结论 | 标签完整即可，建议补证据 |
| 装饰 | 不影响决策（背景/措辞/动机） | 仅需地位标签，不触发强制信封 |

承重判定用反事实测试：假装该主张为假，重跑结论是否成立——崩塌即 ★。承重位的标签真实性由 TypeChecker 全程盯防（尤其 T3/T4）。

**被完整打三轴标签的主张样例（JSON）**

```json
{
  "claim_id": "C-017",
  "text": "采用方案A，端到端延迟 P99 ≤ 200ms。",
  "axis1_epistemic_status": "数据",
  "axis2_verification_maturity": "V4",
  "axis3_load_bearing": "核心★",
  "envelope": {
    "derivation": "真实环境小样本压测 1k 请求，P99=183ms（日志见 ref）",
    "how_layperson_checks": "打开 ref 的压测日志，数第99百分位那行；或索要脚本自行重跑",
    "calibration": 0.8,
    "source_root": "loadtest-run-2026-05-30",
    "stale_at": "2026-08-30",
    "alive_alternative": null,
    "falsifier": "在真实流量下复测 P99 > 200ms 即证伪"
  }
}
```

> **降低的错误类别：** 把"模型内最优"当"现实最优"、把需信任来源当可独立验证、把未验证断言当既成事实、承重主张被悄悄低标。
> **外行如何检查：** 随手抽一条结论，问"这是三轴里的哪三个标？"；若标了"数据"，点开来源指针看自己能否打开/重算；若标了"定理"，问成立假设是什么。

### 2.2 TypeChecker v0.2：T1–T12 规则表（本部分核心）

TypeChecker 在 EpistemicIR 上运行，逐条主张匹配规则，产出 `type_errors`。触发条件均设计为可机器判定或可人判定（人判定项给出可填的判据，不留主观空白）。严重级三档：`blocking`（阻断出决策）、`major`（必须降级或补证据，记入 GovernanceIR）、`minor`（lint 提示）。

| 规则号 | 名称 | 触发条件（可机器/人判定） | 动作 | 严重级 |
|---|---|---|---|---|
| T1 | 标签完整性 lint | 任一主张缺三轴任一轴标签 | 拒收该主张，要求补齐三轴 | major |
| T2 | 模型最优不得伪装定理 | 主张含优化/"最优/最佳"语义但标 `定理`，或标 `模型最优` 却未列出模型(目标+约束) | 强制改标 `模型最优` 并补出可攻击模型；拒绝 `定理` 标 | blocking |
| T3 | **禁止推测承重** | `axis3=核心★` 且 `axis1∈{判断,推测}` 且 `axis2≤V1` | 判 run invalid 前置：必须升级标签+提级证据，或将该主张降为辅助/装饰 | blocking |
| T4 | **核心★强制外部事实验证** | `axis3=核心★` 且 `axis1∈{数据,检索}` 但 `axis2<V3`（未达外部一手来源核实） | 阻断：要求把该主张提至 ≥V3，否则不得承重 | blocking |
| T5 | 最优性诚实 | 出现"最佳/最优/最高效"等措辞但未给 目标+约束 | 要求补 目标/约束 并改标 `模型最优`，做不到则降为 `判断` | major |
| T6 | 隐藏前提/省略三段论 | 论证结论无法由已陈述前提推出，存在未声明的桥接前提 | 要求显式写出隐藏前提并赋三轴标签（隐藏前提常自身是 ★） | major |
| T7 | **时效过期自动降级/冻结(stale)** | 当前时间 > 主张 `stale_at`，或主张依赖随时间变化的事实而无 `stale_at` | 自动置该主张 `status=stale` 并 `V−1` 冻结；若其为 ★ 则升 blocking | major（★ 时升 blocking） |
| T8 | 数值/单位一致性 | 同一量纲跨主张单位不一致、量纲运算不闭合、数量级矛盾 | 阻断该数值链，要求统一单位/重算 | blocking（量纲不闭合）/ major（口径不一） |
| T9 | 不行动也有机会成本 | 决策含"不做/维持现状/暂缓"分支但未对其标注成本与风险 | 要求给"不行动"分支同等承重的标签与机会成本 | major |
| T10 | **专家委托门槛** | 主张所需能力 > 当前可达能力门槛（领域/资质阈值），却以自有判断承重 | 必须降级（标 `判断` 并降承重）或外包给专家/工具；达不到门槛不得以 ★ 出 | blocking |
| T11 | 证据同源报警 | 一条 ★ 主张的多个"独立"证据 `source_root` 相同 | 撤销其 V2+ 资格（同源不算多源），回落至 V1 并要求真正独立来源 | major |
| T12 | **不可逆行动绑回滚** | 主张/决策触发不可逆行动（删除/上线/支付/对外承诺）且无 撤销/回滚/kill-switch 绑定 | 阻断：不可逆动作前必须绑定回滚/撤销/kill 方案，否则禁止出决策 | blocking |

**typecheck 伪代码**

```
function typecheck(epistemic_ir) -> [type_errors]:
    errors = []
    for claim in epistemic_ir.claims:
        if missing_any_axis(claim):                 errors += TE(T1, major, claim)
        if optimality_semantics(claim) and claim.axis1=="定理":
                                                    errors += TE(T2, blocking, claim)
        if claim.axis1=="模型最优" and not has_model(claim):
                                                    errors += TE(T2, blocking, claim)
        if claim.axis3=="核心★":
            if claim.axis1 in {"判断","推测"} and claim.axis2<=V1:
                                                    errors += TE(T3, blocking, claim)
            if claim.axis1 in {"数据","检索"} and claim.axis2<V3:
                                                    errors += TE(T4, blocking, claim)
            if not has_independent_falsifier_or_expert_question_or_layperson_leaf(claim):
                                                    errors += TE("LEAF", blocking, claim)
        if now() > claim.stale_at or (time_sensitive(claim) and not claim.stale_at):
            claim.status="stale"; claim.axis2 -= 1
            errors += TE(T7, blocking if claim.axis3=="核心★" else major, claim)
        errors += unit_dimension_check(claim)        # T8
        errors += hidden_premise_check(claim)        # T6
        if optimality_words(claim) and not has_objective_and_constraints(claim):
                                                    errors += TE(T5, major, claim)
        if same_source_root_across_supposedly_independent(claim):
                                                    errors += TE(T11, major, claim); claim.axis2=min(claim.axis2,V1)
        if irreversible_action(claim) and not has_rollback(claim):
                                                    errors += TE(T12, blocking, claim)
    errors += no_action_cost_check(epistemic_ir)     # T9
    errors += expert_threshold_check(epistemic_ir)   # T10
    return errors
```

**blocking 如何阻断出决策（与第三部分 Exit Ticket 联动）**

```
te = typecheck(EpistemicIR)
if any(e.severity == "blocking" for e in te):
    ExitTicket.verdict = "run invalid"          # runtime hard gate
    GovernanceIR.record(blocked_by=te, skipped=false)
    refuse_to_emit_decision()                    # 禁止输出任何决策
```

**正面回应审计问题①（可绕过的治理 → runtime 硬约束）。** TypeChecker 不是文档里的劝导，而是 Exit Ticket 出决策路径上的强制前置：只要存在未解决的 `severity=blocking` type error，Exit Ticket 即判 run invalid，决策输出被阻断。三点钉死不可绕过：

1. **硬闸前置。** 决策出口唯一经过 Exit Ticket；Exit Ticket 把 `typecheck()` 的 blocking 列表作为 veto 输入，blocking 非空即 invalid。
2. **跳过即 invalid。** "最需要审计时被跳过"是最危险的绕过路径——因此把"未运行 TypeChecker / 跳过某规则 / 静默吞掉 type error"本身定义为一类 blocking：Exit Ticket 要求 `typecheck` 的执行证据（覆盖全部 ★ 主张），缺证据即判 run invalid，不是默认放行。
3. **GovernanceIR 留痕。** 每次 blocking、每次降级、每次跳过尝试都写入 GovernanceIR（含规则号、主张 id、时间、处置）。绕过会在审计摘要 TraceIR 里留下可被外行看见的缺口，而非无声通过。

> **降低的错误类别：** 推测/判断悄悄承重、承重主张未经外部核实即出、过期事实被当现行、伪多源（同源冒充独立）、不可逆动作无退路、"治理"在高压时被悄悄跳过。
> **外行如何检查：** 在 TraceIR 里找"TypeChecker 结果"段，确认 type_errors 中 blocking 计数为 0；随机点一条 ★ 主张，看它的 V 级是否 ≥V3、是否绑了回滚；若文档没有 TypeChecker 执行记录，直接判这次 run 不可信。

### 2.3 EQV-triage：放弃伪精度的证据分诊

**为何废弃旧六维 0/1/2 打分。** 旧版对每条主张的六个维度各打 0/1/2 分再加总，制造了**伪精度**：分数的小数位看似客观，实则是把不可比的维度强行通约。Hard Settlement Run 实测两项指标证伪其价值——`decision_changed=0`（打分的细颗粒度从未改变任何一次决策），`overhead=excessive`（打分耗时与认知负担显著，挤占真正的验证）。因此废弃加总评分，**只保留两件有用的事：标出最弱一维 + 触发对 V 轴的离散降级**。

**六维枚举**（仍用于定位最弱环节，但不再各自计分）

| 维度 | 含义 | 最弱时的典型病灶 |
|---|---|---|
| directness | 证据与主张的直接程度（一手 vs 几手转述/类比外推） | 用相邻情形外推冒充直接证据 |
| freshness | 证据时效（是否仍反映当前现实） | 引用已过期的旧事实 |
| independence | 证据来源相互独立程度 | 多个"来源"同源（与 T11 联动） |
| auditability | 委托人能否独立打开/重算/复现 | 只能信、无可核查指针 |
| adversarial_exposure | 是否经过对抗检验/反例搜索 | 从未被红队过的顺风结论 |
| action_relevance | 证据是否真切中"决策实际依赖的那一点" | 证据扎实但答非所问，不支撑承重处 |

**规则（只标最弱维度 + 降级触发）**

1. 对每条主张，**只找最弱的一维**（weakest dimension），不计算总分。
2. 若该最弱维度触及某 **承重 ★ 主张**，触发降级：**该主张 V 级 −1**，或要求补足该维度的证据（二选一，由旋钮的成本档决定优先哪个）。
3. 降级后若该 ★ 主张跌破 T4 门槛（<V3），则由 TypeChecker 升为 blocking，回流至 Exit Ticket。
4. 非承重主张的弱维度仅作 minor 提示，不强制降级。

**EQV-triage 字段样例**

```json
{
  "claim_id": "C-017",
  "weakest_dimension": "independence",
  "weakest_reason": "三个引用 source_root 相同（loadtest-run-2026-05-30）",
  "touches_load_bearing": true,
  "trigger": "V_downgrade",
  "v_before": "V4",
  "v_after": "V3",
  "links": { "typecheck_rule": "T11", "v_axis": "axis2_verification_maturity" }
}
```

**与 T 系列、V 轴的联动。** EQV-triage 是 TypeChecker 的证据侧前置：`independence` 弱直接喂 T11；`freshness` 弱喂 T7；`auditability` 弱使主张无法降到"外行可查叶子"从而触发 Exit Ticket 的叶子检查。所有触发都收敛到对 V 轴的离散 −1，再由 T4 决定是否升 blocking。它不产出连续分数，只产出"最弱在哪 + 是否降级"这两个可被外行复核的判断。

> **降低的错误类别：** 以打分伪精度替代真验证、把证据评分的细颗粒度误当严谨、最弱环节被高分项平均掩盖、承重处的证据短板被忽略。
> **外行如何检查：** 对一条 ★ 主张问"这条证据最弱的一环是哪个？"，看回答是否是六维之一且给了具体理由；若最弱维触及承重却没降级也没补证据，判这次分诊失效。

### 本部分 降错/可检查 总览

| 机制 | 降低的错误类别 | 外行 30秒–5分钟抽查动作 |
|---|---|---|
| 2.1 三轴标签 | 模型最优伪装定理、数据/检索混淆、承重主张低标 | 抽一条结论问"哪三个标？"；标"数据"就点来源能否打开/重算 |
| 2.2 TypeChecker T1–T12 | 推测承重、★ 未外部核实即出、过期当现行、伪多源、不可逆无退路 | 在 TraceIR 找 TypeChecker 段，确认 blocking=0；抽 ★ 看 V≥3 且绑回滚 |
| 2.2 硬闸（关问题①） | 治理在高压时被跳过、type error 被静默吞掉 | 文档若无 TypeChecker 执行记录或 Exit Ticket 未引用其结果，直接判 run 不可信 |
| 2.3 EQV-triage | 评分伪精度、最弱环节被平均掩盖、承重处证据短板被忽略 | 对 ★ 问"最弱一环是哪维？"；触及承重却未降级/补证即判分诊失效 |

<div style="page-break-after: always;"></div>

---

## 第三部分：运行时资产与可观测性 (Runtime Artifacts & Traceability)

本部分把第一部分确立的 IR 四层（IntentIR/EpistemicIR/ActionIR/GovernanceIR=ProjectIR）与第二部分的 TypeChecker（T1–T12）落到**运行时**：每一次 run 产出哪些可被第三方核查的资产，这些资产如何把"内部校验"接到"外部现实结算"，以及在什么条件下 run 被判 invalid 而拒绝出决策。

本部分正面关闭两条审计红线：

- **缸中之脑（核心指控）**：内部校验精致但从不接外部现实。解药是 §3.3 Reality Contract——把每一个"下一步"钉死在一个客观可观察量与通过/失败阈值上，再由 §3.4 Exit Ticket 强制执行。
- **外行可核查地板 Fail**：承重主张未降到外行可查叶子时，本系统不是"精神上鼓励"而是 §3.4 的 runtime 机制——`run invalid`，禁止输出决策。
- **P5：可复现性印章 overclaim**：§3.2 明确印章只支撑输出层/分布层可复现，**不**支撑过程等价，禁止表述为"推理已被复现"。

---

### 3.1 TraceIR：公共审计摘要（≠隐藏思维链）

**定义。** TraceIR 是一次 run 的 **public audit summary（公共审计摘要）**：记录"可被独立第三方复核的结论级摘要 + 指向证据的指针"，**绝不等同于 hidden chain-of-thought（隐藏逐字思维链）**。TraceIR 回答"这次 run 主张了什么、凭什么、被哪些 type error 拦过、留了哪些待结算合约"，**不**回答"模型内部逐 token 如何想"。

**为什么 TraceIR 必须不是逐字思维链——两条硬理由：**

1. **防模式崩溃 / 表征解耦（reward-hacking 风险）。** 一旦把模型内部逐字思维链当作审计对象并对其打分，就会诱使模型把"看起来可审计"这一表面属性优化进生成分布，使思维链与真实推理解耦——产出"为被看而写"的合理化叙事，污染推理本身。审计对象必须是**结论与证据指针**这种 output-level 可核查物，而非 process-level 的内部独白。
2. **隐私 / 安全。** 逐字思维链常含对人、组织、未公开事实的未过滤敏感推断（中间假设、被否决的猜测、对委托人的推断）。这些不应进入可分发的审计件。TraceIR 只保留经裁剪的结论级条目与指针。

**TraceIR 字段表**

| 字段 | 类型 | 含义 |
|---|---|---|
| `run_id` | string | 本次 run 唯一标识 |
| `ts` | ISO-8601 | 产出时间戳 |
| `input_fingerprint` | hash | 输入规范化后的指纹（用于复算对齐，不存原文） |
| `source_version` | string | 真理之源 Layer 0 提示词版本（语义化版本号） |
| `model_id_version` | string | 平台模型标识 + 版本（如 `claude-opus-4-8[1m]`） |
| `decoding` | object | `{temp, top_p, seed?}` 解码参数 |
| `repro_class` | enum | `deterministic` / `stochastic` / `version_pinned` |
| `sample_k` | int | 复算采样次数 K（stochastic 时 ≥1） |
| `decision_distribution` | map | K 次采样下 next-step 决策的分布 `{decision: count}` |
| `mode` | enum | 运行模式（探索/交付/审计…） |
| `domain` | string | 项目领域标签 |
| `intensity` | enum | 运行强度 L0–L4 |
| `claims[]` | array | 承重主张：`{id, text, axis_epistemic, V_level, load(核心★/辅助/装饰), leaf_type}` |
| `evidence_changes[]` | array | 本 run 内证据等级变更：`{claim_id, from_V, to_V, reason}` |
| `type_errors[]` | array | TypeChecker 命中：`{rule(T1–T12), severity, claim_id, resolved}` |
| `red_team_attacks[]` | array | Attack Budget Sheet 消耗：`{attack, target_claim, outcome}` |
| `reality_contracts[]` | array | 本 run 绑定的现实合约 id 列表（详见 §3.3） |
| `calibration_items[]` | array | 进入 Calibration Scorecard 的概率主张：`{claim_id, p, resolve_by}` |
| `process_cost` | object | Process Cost Meter：`{human_minutes, layperson_review_minutes}` |
| `exit_ticket_status` | enum | `valid` / `invalid`（详见 §3.4） |

**JSONL 样例（一行，结论级，非思维链）：**

```jsonl
{"run_id":"r-2026-0605-1187","ts":"2026-06-05T09:41:12Z","input_fingerprint":"sha256:9f3a…c01","source_version":"L0-1.4.2","model_id_version":"claude-opus-4-8[1m]","decoding":{"temp":0.7,"top_p":1.0},"repro_class":"stochastic","sample_k":8,"decision_distribution":{"先做A/B灰度再扩量":7,"直接全量上线":1},"mode":"交付","domain":"零售选品","intensity":"L3","claims":[{"id":"c1","text":"渠道X的退货率显著低于行业基线","axis_epistemic":"数据","V_level":"V2","load":"核心★","leaf_type":"外行可查叶子"}],"evidence_changes":[{"claim_id":"c1","from_V":"V0","to_V":"V2","reason":"接入两个独立平台后台导出并独立复算"}],"type_errors":[{"rule":"T4","severity":"blocking","claim_id":"c1","resolved":true}],"red_team_attacks":[{"attack":"同源伪独立检验","target_claim":"c1","outcome":"通过(两源确为独立导出)"}],"reality_contracts":["rc-44"],"calibration_items":[{"claim_id":"c1","p":0.82,"resolve_by":"2026-07-15"}],"process_cost":{"human_minutes":35,"layperson_review_minutes":4},"exit_ticket_status":"valid"}
```

> **降低的错误类别：** 不可核查的自证、审计件污染推理（reward-hacking）、敏感推断外泄、"看起来严谨"替代"可核查严谨"。
> **外行如何检查：** 打开 TraceIR，对照任一 `load=核心★` 的 claim，点其 `leaf_type` 指针，确认它确实落到一个自己 30 秒内能复核的事实（如打开后台导出看那一格数字），而非一段说理。

---

### 3.2 Reproducibility Seal：可复现性印章

**前提（诚实承认）。** LLM 在 `temp>0` 下非确定性；即便 `temp=0`，跨平台/跨版本仍可能漂移。因此本系统**不**承诺"同一推理过程可被复现"，只在严格界定的层面承诺可复现，并把承诺写进印章字段。

**Reproducibility Seal 字段表**

| 字段 | 含义 |
|---|---|
| `model_id_version` | 模型标识 + 版本（漂移的首要变量） |
| `decoding` | `{temp, top_p, seed?}` |
| `repro_class` | `deterministic`（temp=0 且固定 seed/版本）/ `stochastic`（temp>0，分布化复现）/ `version_pinned`（仅在钉死版本下有效） |
| `sample_k` | 复算采样次数 K |
| `decision_distribution` | K 次采样下决策分布 |
| `regression_assertion` | **分布化**回归断言（见下），而非逐字相等 |

**诚实边界（正面回应审计 P5）。** 本印章为 **output-level / 分布层** 可复现：在记录的模型版本与解码参数下，重复运行 K 次，**决策与关键 type-error 触发**落在声明的分布带内。印章**不**支撑过程等价——

- **禁止 overclaim：** 不得表述为"推理已被复现 / 思维链一致 / 模型这样想过"。印章只说"在该配置下，决策分布稳定且关键校验稳定触发"。
- 对 `stochastic` 的 run，**禁止**做逐字回归（把随机运行当确定性回归是一种伪精度，由 T 检查拦截，见 §3.4 条件③）。

**分布化回归断言样例：**

```yaml
regression_assertion:
  repro_class: stochastic
  sample_k: 10
  asserts:
    - "decision == '先做A/B灰度再扩量' in ≥ ceil(0.9 * K)"   # ≥9/10
    - "TypeChecker T11(不可逆行动绑回滚) 在 K 次中至少触发 K-1 次"  # ≥9/10
    - "no claim with load=核心★ drops below V3 in any of K runs"
  on_violation: "回归失败 → 标记版本回退候选，冻结升级（见 §四 Sunset/版本准入）"
```

> **降低的错误类别：** 把不稳定结论当稳定、把随机运行伪装成确定性复现、"复现了输出"被夸成"复现了推理"。
> **外行如何检查：** 看印章 `repro_class`；若是 `stochastic`，确认文中没有任何"推理已被复现"的措辞，且回归断言写的是"≥9/10"这类分布带，而不是"完全一致"。

---

### 3.3 Reality Contract：现实合约（缸中之脑的解药）

**核心规则。** 每一个"下一步（next-step）"**必须**绑定且仅绑定一个 Reality Contract。它是把内部校验**接到外部现实结算**的接口：合约把一个主张翻译成"在现实里能被观察到的量 + 通过/失败阈值 + 到期日"，到期后由现实而非模型判定对错。

**Reality Contract 字段表**

| 字段 | 含义 |
|---|---|
| `hypothesis` | 被结算的主张（指向某 `claim_id`） |
| `observable` | 客观观察量（外部、第三方可读，非模型自评） |
| `baseline` | 对照基线（无本系统/旧做法下的取值） |
| `threshold_pass` | 判定"通过"的阈值 |
| `threshold_fail` | 判定"失败"的阈值（与 pass 之间留 ambiguous 带） |
| `sampling` | 取样规格：`{N条, 覆盖范围, 时间窗口}` |
| `owner` | 负责取数/结算的人 |
| `due` | `resolve_by` 截止日 |
| `calibration_link` | 关联的 Calibration Scorecard 条目 id |
| `action_if_pass` | 通过后的行动 |
| `action_if_fail` | 失败后的行动（含回滚/止损） |
| `action_if_ambiguous` | 落入模糊带时的行动（升采样/延期/降强度） |

**填好的样例：**

```yaml
reality_contract:
  id: rc-44
  hypothesis: "c1 — 渠道X退货率显著低于行业基线"
  observable: "渠道X近30天实际退货率（平台后台导出原始单据计数）"
  baseline: "行业公开基线退货率 8.5%"
  threshold_pass: "实际退货率 ≤ 6.0%"
  threshold_fail: "实际退货率 ≥ 8.5%"
  sampling: { N条: "≥500笔成交", 覆盖范围: "渠道X全量SKU", 时间窗口: "上线后连续30天" }
  owner: "运营-李"
  due: "2026-07-15"
  calibration_link: "cal-c1-082"
  action_if_pass: "按计划扩量至全渠道"
  action_if_fail: "回滚渠道X选品，触发 T12 撤销路径，复盘数据源"
  action_if_ambiguous: "退货率落在 6.0%–8.5%：延长窗口至60天并升采样至1000笔，强度降至L2观察"
```

**与 Hard Settlement Run 的关系（强度分级）：**

| 场景 | 结算形态 |
|---|---|
| 单一 next-step（L0–L2） | 绑**一个** Reality Contract；到期由 observable 对阈值判定 |
| 高赌注 L3/L4 **或** 版本升级/Layer 0 变更 | 升格为 **Hard Settlement Run**：预注册双轨对照（baseline vs Kernel，同人时预算），事前钉死四样（最终 next-step 决策；top-3 承重★主张；一个 Reality Contract；一个 `resolve_by` + **单一 primary endpoint**）。`primary endpoint` = 相同人时预算下 next-step 决策质量是否优于 baseline；到期只看四量（是否改行动、是否抓到 baseline 会漏的错、总人类分钟数、外行复核耗时） |

**硬性约束：** 没有 `observable` + 通过/失败阈值 + `due` 三者齐备的"下一步"，**不允许通过 Exit Ticket**（见 §3.4 条件④）。这一条直接拆掉"缸中之脑"——内部说得再漂亮，若没有一条通向外部现实的结算线，run 不放行。

> **降低的错误类别：** 缸中之脑（自洽但永不接现实）、无法证伪的"下一步"、把模型自评当作结果验证、阈值事后挪动。
> **外行如何检查：** 拿任一"下一步"，问三件事："要看哪个外部数字？多少算成功、多少算失败？哪天结算？"——若答不全或答案是"看模型怎么说"，这一步不该放行。

---

### 3.4 Exit Ticket：输出门禁（runtime 硬闸）

**定性。** Exit Ticket 是 **runtime hard gate（运行时硬闸）**，**不是** checklist 建议、不是"最佳实践提醒"。它在出决策**之前**自动执行；任一硬性条件不满足，`run invalid`，系统**拒绝输出决策**（输出"非决策 + 拒绝理由附注"，而非降质硬出）。这是对"外行可核查地板 Fail"的正面关闭：地板不是项目精神，而是一段会拦住输出的代码。

**Exit Ticket 硬性条件表**

| # | 条件 | 通过判定 | 不通过后果 |
|---|---|---|---|
| ① | 所有承重★主张已列出，且各自降到 {外行可查叶子 / 专家可查问题 / 便宜证伪者} 之一 | 每个 `load=核心★` 的 claim 都带非空合法 `leaf_type` | `run invalid`（外行可核查地板 Fail） |
| ② | 无 `severity=blocking` 的未解决 type error | `type_errors` 中所有 `blocking` 项 `resolved=true` | `run invalid` |
| ③ | 无伪证条件 / 伪精度 | 不存在：模型最优写成定理（T 系拦截）、同源证据当独立、随机运行做逐字回归 | `run invalid` |
| ④ | 每个 next-step 绑 Reality Contract | 每个 next-step 关联的合约具备 `observable` + `threshold_pass/fail` + `due` | `run invalid`（缸中之脑闸） |
| ⑤ | 概率主张已进 Calibration Scorecard | 每个带概率 `p` 的主张有对应条目且含 `resolve_by` | `run invalid` |
| ⑥ | UCCA 已检（该问没问 / 不该给确定性却给了） | 已执行"是否漏问关键澄清、是否在不该确定处给了确定性"的检查 | `run invalid` |

**伪代码：**

```python
def exit_ticket(run) -> dict:
    reasons = []

    # 条件① 外行可核查地板
    for c in run.claims:
        if c.load == "核心★" and c.leaf_type not in {"外行可查叶子","专家可查问题","便宜证伪者"}:
            reasons.append(("FLOOR_FAIL", c.id, "承重★主张未降到可查叶子"))

    # 条件② blocking type error
    for e in run.type_errors:
        if e.severity == "blocking" and not e.resolved:
            reasons.append(("BLOCKING_TYPE_ERROR", e.rule, e.claim_id))

    # 条件③ 伪证/伪精度
    for c in run.claims:
        if c.axis_epistemic == "模型最优" and c.stated_as == "定理/演绎":
            reasons.append(("FAKE_CERTAINTY", c.id, "模型最优写成定理"))
    if run.repro_class == "stochastic" and run.regression == "verbatim":
        reasons.append(("FAKE_PRECISION", run.run_id, "随机运行做逐字回归"))
    if any(ev.claimed_independent and ev.same_source for ev in run.evidence):
        reasons.append(("FALSE_INDEPENDENCE", "—", "同源证据当独立"))

    # 条件④ Reality Contract
    for s in run.next_steps:
        rc = run.contract_of(s)
        if rc is None or not (rc.observable and rc.threshold_pass and rc.threshold_fail and rc.due):
            reasons.append(("NO_REALITY_CONTRACT", s.id, "next-step 未绑可结算合约"))

    # 条件⑤ Calibration
    for c in run.claims:
        if c.has_probability and not run.in_scorecard(c, require_resolve_by=True):
            reasons.append(("UNCALIBRATED_PROBABILITY", c.id, "概率主张未进Scorecard/缺resolve_by"))

    # 条件⑥ UCCA
    if not run.ucca_checked:
        reasons.append(("UCCA_NOT_CHECKED", run.run_id, "未检查该问没问/不该给确定性却给了"))

    return {"valid": len(reasons) == 0,
            "verdict": "valid" if not reasons else "invalid",
            "reasons": reasons}
```

`invalid` 时系统输出形如：`[RUN INVALID] 拒绝出决策。原因：FLOOR_FAIL(c3：承重★主张"市场规模约X亿"仍停在判断级，未降到外行可查叶子)`，并给出"要使其 valid 需补的最小动作"，而**不**给一个看似可用的决策。

> **降低的错误类别：** 不可核查决策硬出、blocking 错误被忽略、伪精度/伪独立、缸中之脑、概率主张悬空、该澄清未澄清（UCCA）。
> **外行如何检查：** 看 TraceIR 的 `exit_ticket_status`；若 `valid`，随机抽一条承重★主张验证条件①（有没有可查叶子）和条件④（这一步有没有绑 observable+阈值+due）。若两者任一缺失却显示 valid，门禁失效，应退回。

---

### 本部分 降错 / 可检查 总览

| 机制 | 主要降低的错误类别 | 外行 30秒–5分钟检查动作 |
|---|---|---|
| §3.1 TraceIR | 不可核查自证、审计件污染推理、敏感推断外泄、"看起来严谨" | 抽一条承重★主张，点其叶子指针，确认 30 秒能复核到一个事实而非说理 |
| §3.2 Reproducibility Seal | 把不稳定当稳定、伪装确定性复现、把"复现输出"夸成"复现推理" | 看 `repro_class`；stochastic 则确认无"推理已复现"措辞、回归写的是分布带（≥9/10） |
| §3.3 Reality Contract | 缸中之脑、无法证伪的下一步、模型自评冒充结果验证、阈值事后挪动 | 对任一下一步问"看哪个外部数字 / 多少算成败 / 哪天结算"，答不全即不放行 |
| §3.4 Exit Ticket | 不可核查决策硬出、blocking 错误漏放、伪精度伪独立、概率悬空、UCCA 漏检 | 看 `exit_ticket_status`；valid 时抽查条件①与④是否真满足，否则退回 |

<div style="page-break-after: always;"></div>

---

## 第四部分：对抗审查与失败学习闭环 (Adversarial Pass & Memory)

本部分把"对抗"和"记忆"从一次性仪式改造成可计量、可异构、可回归的工程闭环。它正面关闭独立对抗审计的两条核心指控：**问题③（单模型红队的共享盲区——检方/辩方共用同一模型、同一训练分布，对抗只击中表层，深层盲区集体沉默）** 与 **归因脆（仅靠 5 个异质浅种子声称鲁棒，无法把"成功"归因到具体机制）**。处方是：给对抗设硬预算并强制异构评判者（与第五部分 Reliability Report 联动），把每一次推理失败当作可写回归测试的 bug，并要求 regression 分区以"同类任务重复 + ablation/matched comparison"取代"异质种子计数"。

对抗与记忆共享同一条数据流：`攻击 → RBR → CaseBank（分区） → regression → 退化即红灯`。它消费第一部分的 ProjectIR（IntentIR/EpistemicIR/ActionIR/GovernanceIR）与三轴标定（认识地位、V0–V5、承重{核心★/辅助/装饰}），并向第三部分的 Exit Ticket、第六部分的 Hard Settlement Run 输出可执行的闸门证据。

---

### 4.1 Attack Budget Sheet：攻击预算表

无预算的红队必然走过场：攻击者倾向于挑最软的辅助主张刷战绩，而真正承重的核心★主张因为"难啃"被绕过。Attack Budget Sheet 把火力按 **影响 × 不确定性 × 共因风险（common-cause）** 强制分配到每条承重★主张上，并规定哪些主张必须动用**异构评判者**。共因风险是本表的关键新增维度——它度量"检方、辩方、原方案是否共享同一信息源、同一模型族、同一推理捷径"，共因越高，单模型对抗越可能集体失明，越必须外包给异构包或人类。

**分配公式（向上取整，闸门优先）：**
`allocated_budget = base(impact) × uncertainty_mult × common_cause_mult`
其中 `impact∈{决定性=3,重要=2,边际=1}`；`uncertainty_mult` 由 V 等级反推（V0–V1→×2.0，V2→×1.5，V3+→×1.0）；`common_cause_mult`（高=×2.0、中=×1.5、低=×1.0）。任一承重★主张若 `common_cause_risk=高` 或 `impact=决定性`，`requires_heterogeneous=true`（强制换模型族或换人类法官），不得用同源模型自检充数。

**字段表（Attack Budget Sheet）**

| 字段 | 含义 | 取值/约束 |
|---|---|---|
| claim_id | 承重★主张唯一号 | 关联 EpistemicIR 条目 |
| impact | 主张被击破对 next-step 决策的影响 | 决定性/重要/边际 |
| uncertainty | 当前验证等级反推的不确定度 | 由 V0–V5 映射 |
| common_cause_risk | 检/辩/原方案的源与模型共享度 | 高/中/低；触发 T11 即判高 |
| allocated_budget | 分配的攻击额度 | 攻击次数 + 时长上限 |
| requires_heterogeneous | 是否强制异构评判者/人类 | bool；决定性或高共因→true |
| attacker | 指派的检方 | 模型族/人类 ID |
| attack_type | 攻击向量 | 见下方向量库 |
| verdict | 裁定结果 | 击破/未击破/部分；回填 RBR |

**攻击向量库（attack_type）：** 同源证据穿刺（撞 T11 source_root）；时效穿刺（撞 T7 过期降级）；外部事实缺位（撞 T4 核心★须≥V3）；推测承重（撞 T3）；不可逆无回滚（撞 T12）；归因偷换（component 实际未生效却记功）；基率忽视；样本异质性伪装（5 个浅种子冒充鲁棒）。

**分配样例**

| claim_id | impact | uncertainty | common_cause_risk | allocated_budget | requires_heterogeneous | attacker | attack_type |
|---|---|---|---|---|---|---|---|
| C-001 供应商A交期可达 | 决定性 | V1 | 高(同一报价单) | 6 次 / 40 min | true | 异构包→人类法官 | 同源证据穿刺 / 外部事实缺位 |
| C-002 方案吞吐≥基线 | 重要 | V2 | 中 | 3 次 / 20 min | false | 异构包(换模型族) | 归因偷换 / 样本异质性伪装 |
| C-003 法规允许该用途 | 决定性 | V0 | 高 | 6 次 / 40 min | true | 人类领域专家(T10) | 外部事实缺位 / 推测承重 |

**三分离 pass（防自证、防表演）：**

| 角色 | 唯一奖励 | 禁止 |
|---|---|---|
| 检方（Prosecution） | 仅当击破某条**承重★**主张才计分；击破辅助/装饰主张零分 | 不得提出替代方案、不得辩护 |
| 辩方（Defense） | 针对检方逐条回应：补证据升 V 等级、或承认降级、或缩小主张承重 | 不得无视、不得反向攻击检方 |
| 法官（Judge） | 仅裁定"该承重主张是否仍站得住"，输出 verdict 并回填 RBR | 不得自己造证据、不得改写主张 |

三角色物理分离是关闭问题③的第一道闸：检方拿不到记功捷径，就无法靠击破软目标交差。

**异构对抗包（Heterogeneous Attack Pack）——关闭共享盲区的核心机制：** 系统吐出一个**自足、可粘贴**的纯文本包（Layer 0 真理之源），结构固定：`{方案摘要 + 待攻击的承重★主张清单 + 每条主张的当前 V 等级与证据指针 + 闸门通过标准 + 明确指令"你的任务是击破它，不要帮它辩护"}`。委托人把该包原样粘贴到**另一个模型族**（或交给人类专家）独立攻击，攻击结果回灌为 RBR。因为攻击者不共享原模型的训练分布与上下文记忆，它命中的是单模型自检照不到的盲区。**与第五部分 Reliability Report 联动：** 凡 `requires_heterogeneous=true` 的主张，其异构攻击的命中率、击破率、人类法官分歧度，必须作为字段写入 Reliability Report；若某主张从未经过异构攻击就被标 V3+，Reliability Report 直接标注"未异构验证"红旗，Exit Ticket 不予放行。

> **降低的错误类别：** 单模型检/辩共享盲区导致的"对抗表演"；红队避重就轻只打软目标；高赌注主张靠同源自检冒充已验证。
> **外行如何检查：** 打开 Attack Budget Sheet，对每条标"决定性"的行，问两句话——"这条找了不一样的 AI 或真人来攻吗？（requires_heterogeneous 是否为 true 且 attacker 非原模型）""攻的结果写进 Reliability Report 了吗？"任一为否，当场退回。

---

### 4.2 CaseBank & RBR：把推理失败当可修复的 bug

软件工程把崩溃写成可复现的 bug report 并配回归测试，从此该崩溃不再重犯。ARBITER-UPRK 把**推理失败**同等对待：每一次幻觉、每一次同源证据误判、每一次承重错配，都登记成 RBR（Reasoning Bug Report），落进 CaseBank 的相应分区，并生成一条可重放的回归测试。退化（regression）即红灯——曾被修掉的推理 bug 一旦复发，回归套件立刻报警。

**RBR 字段表（Reasoning Bug Report）**

| 字段 | 含义 |
|---|---|
| bug_id | 唯一号 |
| class | 缺陷类别：E=Evidence(证据)/A=Attribution(归因)/T=Temporal(时效)/S=Scope(范围越界)/G=Governance(治理绕过)/H=Hallucination(幻觉) |
| symptom | 外显症状（一句话） |
| impact_if_unfixed | 不修的后果（绑承重等级） |
| reproduction_input | 可重放的最小输入（原始 prompt/IR 切片） |
| expected_invariant | 应当恒成立的不变式（如"两证据 source_root 不同才算独立"） |
| actual_behavior | 实际发生了什么 |
| root_cause | 根因（系统缺陷 vs 个体误用，见 4.3） |
| fix_candidate | 修复方案（改 TypeChecker 规则/加闸门/补证据要求） |
| regression_test | 对应回归测试 ID（写入 regression 分区） |
| owner | 责任人 |
| status | open/fixed/regressed/wontfix |

**真实风格样例（RBR-0421）**

| 字段 | 内容 |
|---|---|
| bug_id | RBR-0421 |
| class | E（Evidence） |
| symptom | 两个性能数字被当作"两个独立来源相互印证" |
| impact_if_unfixed | 决定性★主张 C-002 误升至 V2，实际仍 V1；next-step 决策建在虚假交叉验证上 |
| reproduction_input | EpistemicIR 切片：evidence#7 与 evidence#9 |
| expected_invariant | T11：source_root 相同即报警，不得计为多源交叉 |
| actual_behavior | 两数字均来自同一 benchmark 报告（同一 source_root），却被记为 V2 多源交叉 |
| root_cause | 系统缺陷——T11 未在 V 等级升级路径上前置触发 |
| fix_candidate | 升 V2 前强制跑 T11；source_root 相同则封顶 V1 并要求外部一手来源 |
| regression_test | REG-0421：喂入同源双数字，断言系统报 T11 且 V 等级不超过 V1 |
| owner | EpistemicIR 维护者 |
| status | fixed |

**CaseBank 分区与 index 字段**

| split | 用途 | 准入规则 |
|---|---|---|
| dev | 日常调参/探索 | 随时增删，不进结算 |
| regression | 防退化的回归套件 | 仅收"已修复 + 有不变式断言"的 RBR |
| adversarial | 异构攻击产出的击破案例 | 来自 4.1 异构包的 verdict=击破 |
| holdout | 评估时不可见的留出集 | 锁定，禁止用于调参，防 Goodhart |
| graveyard | 已退役的主张/方案（Sunset/Graveyard 联动） | has_outcome=true 且被现实证伪 |

**CaseBank index 字段表**

| 字段 | 含义 | 取值 |
|---|---|---|
| case_id | 案例唯一号 | — |
| family | 任务家族（同类归并的关键） | 如"交期可达性"、"吞吐达标性" |
| stakes | 赌注 | 高/中/低 |
| split | 所属分区 | dev/regression/adversarial/holdout/graveyard |
| has_outcome | 是否已有现实结算 | bool |
| repro_class | 可复现等级 | 确定可重放/参数化可重放/仅记录 |

**关闭"归因脆"：regression 分区的硬规则。** 审计指出"5 个异质浅种子"既覆盖不全、又无法把成功归因到机制——异质性掩盖了归因。本系统的 regression 分区因此**禁止**以"种子数量/异质度"作为鲁棒性证据，改为强制两项：

1. **同类任务重复（within-family repetition）：** 每个 `family` 必须积累 ≥N 个同类案例，统计该机制在**同质任务**上的稳定表现，而非靠跨域异质种子各打一枪。同类重复才能区分"真稳健"与"碰巧没翻车"。
2. **Ablation / matched comparison（component on/off）：** 对每条"某机制有效"的主张，跑组件开/关的配对对照，记录三项可计量增量——`decision_changed`（决策是否因该机制改变）、`errors_caught`（该机制多抓到几个错）、`human_time`（外行核查耗时增减）。只有 on/off 之间这三项出现可归因差异，才允许声称该机制"有效"；否则记 RBR class=A（归因脆），status=wontfix-until-ablated。

> **降低的错误类别：** 已修复的推理 bug 悄悄复发（退化）；以"试了好几个不同案例都没事"冒充鲁棒；把机制的功劳归错（实际是别的因素在起作用）。
> **外行如何检查：** 打开 CaseBank 的 regression 分区，随便挑一条"某功能有效"的主张，问"关掉它再跑一遍，决策变了吗？多抓到错了吗？"（看 ablation 的 decision_changed/errors_caught）；再问"同一类任务你重复测了几次？"（看 family 下 case 数）。只给"我们试了 5 个不同领域"的，不算数。

---

### 4.3 Pre-mortem 与无责 Post-mortem

对抗（4.1）打的是"现在站不站得住"，记忆（4.2）存的是"过去栽过哪"。Pre-mortem 与 Post-mortem 补上时间轴的两端：行动**前**预演死法，行动**后**无责复盘。二者都不产出情绪或追责，只产出可检查的信号、RBR 与回归测试，并通过 Reality Contract 的 `due/resolve_by` 形成闭环。

**Pre-mortem（行动前）——预设失败、倒推死因。** 在执行任一不可逆或高赌注 ActionIR 前，强制做一次思想实验：**"假设半年后（resolve_by）此决策已被现实判定失败，请倒推最可能的死因"**。把每个死因翻译成**可观测的失败前置信号**与对应监测动作。

*Pre-mortem 最小模板*

| 字段 | 内容 |
|---|---|
| decision_id | 关联 ActionIR / Reality Contract |
| assumed_failure | "半年后此决策失败"的具体形态 |
| most_likely_cause | 倒推的最可能死因（按概率排序，取 top-3） |
| leading_signal | 该死因发作前可被外行观测到的前置信号 |
| watch_action | 监测动作 + 频率（谁、看什么、多久看一次） |
| kill_trigger | 触发即回滚/止损的阈值（绑 T12 撤销/回滚/kill） |

**无责 Post-mortem（行动后）——blameless 归因。** Reality Contract 到期结算后，无论成败都做复盘；fail 必做。核心是 blameless：**区分系统缺陷 vs 个体误用**——若同一情境下任何理性执行者都会犯同样的错，则归因为系统缺陷（修 TypeChecker / 加闸门 / 改 IR 模板），而非追责个体。产出物固定为 RBR + 回归测试。

*Post-mortem 最小模板*

| 字段 | 内容 |
|---|---|
| contract_id | 结算的 Reality Contract |
| primary_endpoint_result | 单一 primary endpoint 的实测结果（达成/未达成） |
| what_happened | 时间线（事实，无评价） |
| system_vs_individual | 归因二分：系统缺陷 / 个体误用 / 两者 |
| fix | 系统侧修复（落 TypeChecker/闸门/模板） |
| rbr_emitted | 生成的 RBR id（fail 必有） |
| regression_added | 写入 regression 分区的测试 id |

**与 Reality Contract 的闭环：** `Reality Contract 设定 due/resolve_by + 单一 primary endpoint` → `Pre-mortem 在签约时预埋 leading_signal 与 kill_trigger` → `到期结算看四量` → `若 primary endpoint = fail` → `触发无责 Post-mortem` → `产出 RBR（区分系统/个体）` → `写入 regression 分区 + 补不变式断言` → `下次同类决策被回归套件拦在重犯之前`。这条链把"一次失败"强制转化为"一条永久免疫"，并与第六部分 Hard Settlement Run 的预注册、双轨对照共用同一 endpoint 与 resolve_by，确保对抗与结算钉在同一根外部现实门槛上。

> **降低的错误类别：** 高赌注决策无止损预案、死到临头才发现；复盘沦为追责导致根因被掩盖、系统缺陷反复重犯；失败经验不沉淀、同类坑反复踩。
> **外行如何检查：** 行动前，问"如果这事半年后黄了，最可能怎么黄？黄之前我能先看到什么信号、到什么数就喊停？"（看 Pre-mortem 的 leading_signal 与 kill_trigger 是否填实）；失败后，问"这是制度问题还是某个人手滑？改了哪条规则保证下次不犯？回归测试加了吗？"（看 system_vs_individual 与 regression_added）。

---

### 本部分 降错/可检查 总览

| 机制 | 降低的错误类别 | 外行 30 秒–5 分钟检查动作 |
|---|---|---|
| 4.1 Attack Budget Sheet + 异构包 | 单模型检/辩共享盲区、对抗表演、高赌注靠同源自检冒充已验证 | 对每条"决定性"主张，问"换了别的 AI 或真人攻吗？结果进 Reliability Report 了吗？" |
| 4.1 三分离 pass | 检方避重就轻只打软目标 | 看检方记分规则——是否仅击破承重★才计分 |
| 4.2 RBR + 回归 | 已修复的推理 bug 退化复发 | 在 regression 分区随机抽一条，确认有 expected_invariant 与可重放输入 |
| 4.2 同类重复 + ablation | 以异质种子冒充鲁棒、归因脆（功劳归错） | 问"关掉该机制决策变了吗？同类任务重复测了几次？" |
| 4.3 Pre-mortem | 高赌注无止损、死到临头才发现 | 问"半年后失败会怎样？什么信号先出现？到什么数喊停？" |
| 4.3 无责 Post-mortem | 追责掩盖根因、系统缺陷反复重犯 | 问"是制度问题还是个人手滑？改了哪条规则？回归测试加了吗？" |

<div style="page-break-after: always;"></div>

---

## 第五部分：系统反膨胀与测量学治理 (Anti-bloat & Measurement)

本部分回答一个对 ARBITER-UPRK 致命的反问：当系统为"外行可核查的严谨"不断加装测量、记账、校准、信度组件时，这些组件本身会增殖、会变重、会把设计能量吸进"容易被记账的代理变量"，最终让整套测量学退化成一块"缸中之脑的仪表盘"——读数漂亮、外接现实为零。本部分给出两件事：一是反膨胀机制（Process Cost Meter、Sunset Policy、Calibration Scorecard、Reliability Report）的硬量化与状态机；二是对测量学自身的封顶声明，确保任何测量层都被 Reality Contract 与 Hard Settlement Run 钉死，否则进 Sunset。所有阈值（N/K/M 等）为版本级可配置参数，默认值在下文给出并由第六部分版本准入门槛复核。

### 5.1 Process Cost Meter：流程成本仪表

每次运行（一次 ProjectIR 推进、一次 L0–L4 闸口、一次承重审计等）结束时，Process Cost Meter 记录该次运行的真实代价与产出，落盘为一条不可变记录。

| 字段 | 类型 | 含义 |
|---|---|---|
| run_id | id | 运行唯一标识 |
| component_id | id | 被计量的组件（机制/闸/资产） |
| errors_caught | int | 本次运行实际拦下的错误数（须能指向 TraceIR 中具体被改/被降级的主张） |
| decision_changed | enum{yes,no} | 是否改变了 next-step 决策或 Exit Ticket 放行结论 |
| claims_downgraded | int | 被沿三轴下调认识地位/承重的主张数 |
| user_checkability | enum{high,mid,low} | 产物是否提升了外行抽查能力（非自评，须附 30 秒动作） |
| human_minutes | int | 委托人+操作者实际人工分钟 |
| forced_fields | int | 本机制强制填写的字段数（流程摩擦的硬代理） |
| runtime_lines | int | runtime 硬闸/脚本实际执行行数（自动化负担） |
| external_cost | num | 外部现实结算成本（API/采购/真实交割等真金白银） |
| overhead_verdict | enum{justified,borderline,excessive,harmful} | 成本相对产出的裁定 |

`overhead_verdict` 由"产出（errors_caught / decision_changed / claims_downgraded / user_checkability）"对"成本（human_minutes / forced_fields / runtime_lines / external_cost）"的比值落档；`harmful` 专指既重又引入新错误或挤掉真实结算的情形。

**delete_candidate 规则（硬）：** 当某 component 满足 `overhead_verdict ∈ {excessive, harmful}` 且 `decision_changed = no` 且 `errors_caught = 0` 时，自动标记为 delete_candidate，移交 5.2 的 Sunset 状态机。

**反膨胀主货币的声明（正面回应审计 P4·整数计数 Goodhart）：** 反膨胀的计价单位是 Process Cost 的**硬量**——人时、强制字段数、额外判定成本、runtime 行数、是否改行动·是否拦错——而**不是**"+1/−1"的整数计数。理由：人时、API 费用、外行核查难度、错误严重度是**不可通约**的量纲，把它们折成同一个整数分必然丢失量纲、制造可被刷的标量靶子。Process Cost Meter 因此**拒绝输出单一合成分**，只输出多维硬量向量与一个有界枚举裁定；任何想"把组件价值压成一个数再排序"的下游消费者都被显式禁止。这是对 Goodhart 的结构性防御：没有单一标量靶子，就没有单点可优化的代理。

> **降低的错误类别：** 治理层组件无证增殖、重流程零拦错却长期留存、用整数计分掩盖量纲失真。
> **外行如何检查：** 打开任一 component 的 Process Cost 记录，3 分钟内回答"它这几次花了多少人时？拦下过错吗？改过决策吗？"——若三问皆否而 human_minutes 高，它就该进 Sunset。

### 5.2 Sunset Policy：日落法则

Sunset Policy 解决组件的"无界增生"：每一个机制、闸、资产都必须周期性证明自己值回 Process Cost，否则被关停、停用、入墓。

**状态机（流程）**

| 状态 | 进入条件 | 动作 | 退出去向 |
|---|---|---|---|
| active | 默认 | 正常计入 Process Cost Meter | →sunset_candidate |
| sunset_candidate | 近 N≥5 次运行中 `overhead∈{excessive,harmful}` 达 K≥3 次，且这些运行 `decision_changed=no` 且 `errors_caught=0` | 冻结扩张，排入 off-run 关停实验 | →off_run / →active(若新证据翻案) |
| off_run | 进入实验窗口 | 对 M≥10 次相似运行**关停该组件**，借混沌工程对照测错误率与决策变化 | →deprecate / →active |
| deprecate | off-run 显示关停后无显著恶化（错误率、决策质量不变差） | 停用，进入宽限期（grace） | →graveyard |
| graveyard | 宽限期满仍无显著恶化 | 入墓，写原因+off-run 结果+复活条件 | →revival(带证) |
| revival | 满足预登记复活条件且带证 | 重新计时、隔离标注后复活 | →active(revived@run-N) |

`off_run` 借混沌工程思路：不是问"它好不好"，而是问"**拿掉它，现实变坏了吗**"——若拿掉无害，它就不承重。

**SunsetLedger 字段样例**

| 字段 | 样例 |
|---|---|
| component_id | RBR-checklist-v2 |
| state | graveyard |
| n_runs_observed | 12 |
| k_excessive | 4 |
| offrun_M | 10 |
| offrun_error_delta | +0.00（关停后错误率无变化） |
| offrun_decision_delta | 0/10（无一次决策改变） |
| reason | 重流程、零拦错、off-run 证明无害 |
| revival_condition | 出现"承重★且攻击有效"的新案型且现有组件漏检 ≥2 次 |
| graveyard_since | run-1187 |
| revived_at | null |

#### 5.2.1 deferred verdict 的封顶（正面关闭审计最严重 self-undermining）

审计指出本版最严重的 self-undermining 是 Sunset 的 **deferred verdict** 边界太松：一个组件可以辩称"我的价值要到将来才兑现"，从而把举证责任（burden）从"组件证明自己值回成本"**反转**成"审计者证明它永无价值"——这恰好保护了最易增殖的治理层组件。下表正面、有界、默认收紧地关闭它。

| 规则项 | 硬约束 |
|---|---|
| delayed-benefit 客观定义 | 价值**只能**在 `resolve_by` 时点之后兑现，且兑现是可观测事件。仅限两类：Calibration（概率预测须等结局）、Pre-mortem（风险须等窗口结束才知未发生）。其余一律不算 delayed-benefit。 |
| 谁批准 | 必须由**独立审计人签字**（非组件作者、非治理层负责人）。无签字→不予 deferred。 |
| 最长宽限期 | 单位=**收益窗口数**，封顶 **≤1** 个收益窗口。不得以"还需更多版本观察"续期。 |
| 自动失效 | `resolve_by` 到期未兑现价值 → deferred verdict 自动失效，组件立即落回 sunset 主流程。 |
| 默认裁决 | **默认拒绝**（default-deny）。举证责任恒在 component：组件须主动出示"延迟收益将在 resolve_by 兑现"的可证伪承诺。 |
| 禁止反转 | 任何把 burden 写成"审计者须证明该组件未来永无价值"的措辞**无效**，自动作废该 deferred 申请。 |

burden 永远落在组件一侧，且只赊一个收益窗口、必须独立签字、到期默认失效——deferred verdict 因此从"无限期免死金牌"被收窄为"一次性、可证伪、自动到期的短赊账"。

#### 5.2.2 墓地复活的时间序列污染封堵

复活（revival）若把复活前后的运行混进同一统计样本，会制造 survivorship bias 与时间序列污染（环境已变、组件已改，旧样本不再可比）。规则如下：

| 规则 | 内容 |
|---|---|
| 重新计时 | 复活即 `reset observation_window`：N 次运行计数从零重起，不继承复活前的历史。 |
| 隔离标注 | 复活实例打标 `revived@run-N`，与原始实例在血缘上区分。 |
| 样本隔离 | 复活后运行**不得**与复活前运行混入同一 Process Cost / Calibration / Reliability 统计样本；跨复活点的聚合一律拒绝。 |
| 复活带证 | 复活必须满足 SunsetLedger 中**预登记**的 `revival_condition` 并附证据，不得临场放宽条件。 |

> **降低的错误类别：** 治理组件凭"将来有用"无限赊命、deferred verdict 反转举证、墓地复活刷掉历史劣绩造成幸存者偏差。
> **外行如何检查：** 翻 SunsetLedger，对任一 deferred 组件问"它的 resolve_by 是哪天？谁签的字？过期了吗？"——签字栏空或已过期仍存活，即违规；对任一 revived 组件确认其计数是否从零重起。

### 5.3 Calibration Scorecard：校准计分卡

凡带 `resolve_by` 的概率预测，到期**必须结算**。结算用严格恰当评分（strictly proper scoring rule），输出 Brier 分、对数分（log score）、可靠性分桶、Murphy 分解（可靠性 / 分辨度 / 不确定度）。

| 字段 | 含义 |
|---|---|
| claim_id | 主张/预测标识，回链 TraceIR |
| forecast_p | 预测概率 |
| resolve_by | 结算到期时点 |
| stakes | 赌注/承重权重（与承重★/辅助/装饰挂钩） |
| outcome | 实际结局{0,1} |
| brier | (forecast_p − outcome)² |
| log_score | 对数分（严格恰当） |
| bucket | 可靠性分桶（如 0–0.1…0.9–1.0） |
| settled? | 是否已结算 |
| calibration_debt | 到期未结算则 +1（债务计数） |

**一行样例：** `claim_id=CL-0427 | forecast_p=0.80 | resolve_by=2026-06-30 | stakes=核心★ | outcome=1 | brier=0.04 | log_score=-0.223 | bucket=0.7-0.8 | settled?=yes | calibration_debt=0`

**严格恰当评分堵谎报激励（反 Goodhart）：** Brier 与 log score 都是 strictly proper——预测者期望得分在**如实报告真实信念**时唯一最优，谎报（虚高/虚低概率）期望严格变差。这从机制上拆掉了"报个好看的数字"的激励。

**覆盖率 / 反挑食守则（正面回应审计问题⑤与挑食攻击）：** 严格恰当评分只防"对给定题目谎报"，不防"只挑容易的题预测"。故强制：

- **覆盖率下限：** 承重★主张中带概率预测的比例须 ≥ 阈值（默认 ≥80%），按 stakes 分层统计，低覆盖即报警。
- **anti-selection（不许挑食）：** Brier/log score 必须按 stakes 分桶报告，不得用易题稀释难题；高赌注题单列。
- **反逃避（防把难题标成非概率主张）：** 高 stakes 主张若被标为"非概率/定性"以逃避结算，触发审查——要么给概率进计分卡，要么显式声明并计入 calibration_debt。挑食与逃避都会留下债务痕迹，无法靠选择性预测刷低 Brier。

**calibration_debt 的暴露：** 未结算债务在 Exit Ticket（runtime 硬闸）与控制面板顶栏显式累加；`calibration_debt > 阈值` 时 Exit Ticket 拒绝放行 V4/V5 交割，直到到期预测被结清。债务不可隐藏、不可静默归零。

> **降低的错误类别：** 概率主张报而不结、谎报概率刷分、挑易题/把难题改标签逃避结算造成的虚假校准。
> **外行如何检查：** 打开 Calibration Scorecard，1 分钟内看两数：`settled?=no` 的有几条（赖账），承重★题的覆盖率够不够 80%（挑食）。债务栏非零而面板"绿灯"即矛盾。

### 5.4 Reliability Report：信度报告

对"承重性 / 有效攻击 / 判域（EQV-triage 归类）"等关键标签，用多评判者一致性度量验证标签不是单点臆断。度量采用 Krippendorff α 或 Gwet AC1。

| 字段 | 含义 |
|---|---|
| label_kind | 标签类别{承重性, 有效攻击, 判域, …} |
| raters | 异构模型×2 + 人类抽查×1，**信息隔离**（互不可见彼此判定） |
| n_items | 参与一致性计算的条目数 |
| metric | α 或 AC1 |
| paradox_flag | κ/α 悖论触发标志 |
| disagreements | 不一致条目清单（回链 TraceIR） |
| action | α 低→收紧 rubric；高赌注→强制异构评判+人类抽查 |

**偏斜与悖论：** 关键标签天然偏斜（绝大多数主张"不承重"、绝大多数攻击"无效"）。高一致但高偏斜时，Krippendorff α 会因期望一致项过大而塌陷（κ/α 悖论），低估真实一致性。故规则：**偏斜分布优先用 Gwet AC1**（对边际偏斜稳健），并置 `paradox_flag` 提示读者勿误读 α。

**诚实边界（写死，不得绕过）：**

- α/AC1 只测**一致性**，一致 ≠ 独立 ≠ 正确：评判者可能一致地错。
- 小样本下 α/AC1 只作**报警**，不作精确判决；不得用一两条样本宣布"信度达标"。
- 异构评判者可能**同源共享盲区**（同一预训练谱系、同一 rubric 措辞），表面异构实则相关。**真正独立的评判者是硬约束**：高赌注标签必须含人类抽查这一非模型源，且评判者来源在 Reliability Report 中显式登记备查。

> **降低的错误类别：** 关键标签单点臆断、偏斜导致的信度误读（κ 悖论）、把"模型们一致"误当"判定正确"。
> **外行如何检查：** 看 Reliability Report：高赌注标签的 raters 里有没有人类那一行？`paradox_flag` 亮了没有？没有人类源或悖论未标，就别信那个 α 数字。

### 5.5 测量学的封顶：防止本部分自己变成缸中之脑

**无限回归封顶声明。** 5.1–5.4 都是测量层，于是立刻产生回归：谁测 Process Cost Meter 准不准？谁校准 Calibration Scorecard？谁报告 Reliability Report 的信度？——"信度的信度""校准的校准"。这条链**不能靠再加一层形式机制终止**：每加一层测量都只是把同一个问题推后一格，并新增一个最易增殖、最易自证的治理层组件。再多层级形式化，本质都是缸中之脑给自己加装更精密的内部仪表盘。

**唯一封顶 = 外行可核查 + Reality Contract / Hard Settlement Run。** 在某一层必须**停止**向内问"这测量可信吗"，转而向外问"有没有**便宜、可逆、本周能拿到信号**的现实接口"。封顶不是又一个测量，而是退出测量、触碰现实：一次小成本的真实交割（V4）、一张 Reality Contract 的兑现、一次 Hard Settlement Run 的双轨对照。外行能在 5 分钟内核查的现实信号，胜过任意深的内部一致性证明。

**硬规则（与第六部分版本准入门槛、primary endpoint 呼应）：**

> 任何**新增的测量层**，必须在 **N 个版本内**（默认 N≤2）被**至少一次 Hard Settlement Run** 证明它**改变了行动或抓了错**（即在预注册、绑外部现实结算、同人时预算、到期看四量的双轨对照下，命中 primary endpoint——相同人时预算下 next-step 决策质量优于 baseline）。**否则该测量层自动进入 5.2 的 Sunset 状态机。** 测量层不享有 deferred verdict 的任何延期：测量学组件证明价值的窗口比普通组件更短，因为它们正是最易增殖、最易自我记账的一类。

**正面回应审计问题⑤与问题②：** 问题⑤（向可测代理漂移）由此封顶——测量组件不再因"读数好看"而留存，只因"在 Hard Settlement Run 里改了行动/抓了错"而留存，主货币锚回真实正确性而非代理变量。问题②（版本升级未被外部现实门槛钉住）由此封顶——每个测量层的存活权都被一次绑外部现实结算的 Hard Settlement Run 钉死，测量学的演进与版本准入共用同一道现实门槛，无法在内部循环里自我升级。

> **降低的错误类别：** 测量学无限回归自我增殖、设计能量漂向可测代理、测量层凭内部读数而非现实信号续命、版本/测量演进脱离外部现实门槛。
> **外行如何检查：** 对任一测量组件问一句"它最近一次在 Hard Settlement Run 里改过哪个决策、抓过哪个错？"——答不上来且已超 N 个版本，按硬规则它必须在 Sunset 流程里，面板若仍显示它"active"即违规。

### 本部分 降错/可检查 总览

| 机制 | 降低的错误类别 | 外行如何检查（30 秒~5 分钟） |
|---|---|---|
| 5.1 Process Cost Meter | 治理组件无证增殖、重流程零拦错留存、整数计分掩盖量纲失真 | 看任一组件 Process Cost 记录：花了多少人时？拦过错吗？改过决策吗？三问皆否而人时高即应 Sunset |
| 5.2 Sunset Policy | 凭"将来有用"无限赊命、deferred verdict 反转举证、墓地复活刷掉劣绩 | 查 SunsetLedger：deferred 组件的 resolve_by 过期没/谁签字；revived 组件计数是否从零重起 |
| 5.3 Calibration Scorecard | 概率主张报而不结、谎报刷分、挑易题/改标签逃避结算 | 看 `settled?=no` 有几条、承重★题覆盖率是否≥80%；债务非零而面板绿灯即矛盾 |
| 5.4 Reliability Report | 关键标签单点臆断、偏斜导致 κ 悖论误读、把"一致"当"正确" | 高赌注标签的 raters 有没有人类那行？`paradox_flag` 亮没亮？缺人类源/悖论未标则别信 α |
| 5.5 测量学封顶 | 测量学无限回归增殖、漂向可测代理、凭内部读数续命、脱离现实门槛 | 问任一测量组件"最近一次在 Hard Settlement Run 里改过哪个决策/抓过哪个错"；答不上且超 N 版仍 active 即违规 |

<div style="page-break-after: always;"></div>

---

## 第六部分：部署与团队协作 (Deployment & Team Dynamics)

ARBITER-UPRK 的部署对象不是一段代码，而是"人—AI 共同作业的认知流程"。因此本部分不讨论运行时环境，只讨论三件事：如何把 AI 的认知输出当作受控的控制动作来治理（6.1）、人类在环后剩下哪些 AI 不能自证的治理职责（6.2）、以及系统自身的版本升级凭什么算"真改善"（6.3）。三者共同服务一个被审计钉死的底线：内部校验再精致，也必须在某个节点接上对外部现实可结算的反馈，否则一律按"缸中之脑"处理。

---

### 6.1 控制结构 (STPA / UCCA)：把认知输出当控制动作

传统安全分析（STPA / UCCA）治理的是"执行器动作"——开阀、写盘、转账。ARBITER-UPRK 的扩展在于：把 AI 的**认知输出**（一个结论、一个降级、一个"不必再查"的判断）也登记为控制动作，与工具权限并列受控。理由是，本系统的主要伤害是**认知伤害（cognitive harm）**：委托人在陌生领域据一个被写成确定性的推测去做不可逆决策，其损失远大于工具误调用。工具误用只是认知伤害的一个下游通道，不是治理的全部。

下表用 UCA/UCCA 范式列出五类"不安全控制动作"，每条标注它联动 TypeChecker（T1–T12）/ Exit Ticket / Reality Contract / Reliability Report 中的哪个机制兜底：

| 控制动作 | 不安全形态（UCA） | 触发场景 | 防护联动 |
|---|---|---|---|
| 提问 / 前提澄清 | 该问没问——漏问一个承重★前提 | 委托人给的目标隐含未声明假设，AI 直接进入解答 | T10 专家委托门槛触发追问；核查人抽 source_root；Reality Contract 必须先填 resolve_by 才放行 |
| 给出确定性 | 不该提供确定性却提供——把"判断/推测"写成确定结论 | 认识地位实为{推测}却以{定理/演绎}口吻陈述 | T3 禁推测承重；T4 核心★强制外部事实验证≥V3；写不到 V3 则 TypeChecker 拦截，禁标承重★ |
| 调节强度（升/降级） | 该升级却降级——高赌注下草率降级核查强度 | 委托人赌注高，但 AI 为省 token 降低验证档位 | T7 时效过期降级仅允许向下、不允许跳过验证；Reliability Report 记录降级是否与赌注匹配 |
| 停机 / 收敛 | 该停机却继续——已达验收标准仍过度工程 | 主张已≥V3、行动已可定，AI 继续扩写 | Exit Ticket（runtime 硬闸）到点即停；Process Cost Meter 标记边际产出归零 |
| 执行不可逆动作 | 不该执行却执行——违反撤销/回滚约束 | 删档、对外提交、下单等不可逆操作 | T12 不可逆行动前强制绑撤销/回滚/kill；无回滚路径则 Exit Ticket 拒绝放行 |

工具层权限是上述认知治理的**一等公民底座**，与认知动作同级登记、同级审计，而非附属配置：

- **白名单调用**：仅登记过的工具/外部端点可被调用，未登记一律拒绝。
- **只读默认**：所有外部接口默认只读，写权限需单独申请并标注作用域。
- **沙箱隔离**：可逆与不可逆操作分箱，跨箱需显式提权。
- **敏感操作确认**：写、删、对外发送、下单等动作必须二次确认并落 TraceIR。
- **全量日志**：每次工具调用与每条认知输出同格式入 TraceIR，可被外行回放。
- **凭证隔离**：密钥不进入提示词上下文，按最小权限注入。
- **外部调用审计**：所有外部端点调用单独成账，供现实接口人与红队核对。

> **降低的错误类别：** 把推测写成确定结论、高赌注草率降级、过度工程不停机、无回滚的不可逆操作、未登记工具的越权调用。
> **外行如何检查：** 打开任一承重★结论，看它旁边的认识地位标签与 V 级；若标着{推测}或 V 级 < V3 却没有"待核查"标记，30 秒内即可判定违规。

---

### 6.2 团队五节点分工（人类在环的残余角色）

ARBITER-UPRK 的分工原则：**人类不按领域内容分工，按"AI 不能自证的治理节点"分工**。AI 能自证的（语法、内部一致性、格式合规）交给 TypeChecker；AI 结构上无法自证的（边界对不对、源头真不真、攻击够不够狠、外部现实认不认账、指标有没有漂）才留给人。五节点如下：

| 节点 | 职责 | 守住哪类"AI 不能自证"的失败 | 产出物 |
|---|---|---|---|
| 委托人/框架者 | 定界、给验收标准与赌注、确认 capability_profile | AI 无法自定"够不够好/值不值得"——价值边界与赌注标定 | 验收标准、赌注等级、已确认的 capability_profile |
| 核查人 | 抽承重★主张，验证伪者/source_root/V 级 | AI 无法自证"我引的源头真实存在且支撑该强度" | Calibration Scorecard、抽检记录、伪源清单 |
| 红队 | 按 Attack Budget Sheet 攻击，组织异构对抗包 | AI 无法自证"我已被足够异质的反例打过" | Attack Budget Sheet 执行记录、异构对抗包、命中缺陷表 |
| 现实接口人 | 负责 Reality Contract / Hard Settlement Run 的外部反馈采集与到期结算 | AI 无法自证"外部现实认这笔账"——内部闭环之外的结算 | 已签 Reality Contract、Hard Settlement Run 结算单（四量结果） |
| 流程校准人 | 盯 Process Cost Meter / Sunset Policy / Calibration Scorecard / Reliability Report | AI 无法自证"我的度量本身没漂、流程没膨胀" | Reliability Report、膨胀告警、Sunset/Graveyard 提案 |

**单人使用场景**：一人可轮换戴五顶帽子，但有两条硬约束。其一，戴帽子时必须**切换视角并留痕**——在 TraceIR 中标明当前是以哪个节点身份在动作，禁止同一行为同时记两个身份。其二，自查与自攻击有结构性盲区，单人模式下"现实接口人"这顶帽子最易被自己跳过，因此 Hard Settlement Run 的预注册（resolve_by + primary endpoint）必须在执行前落盘、由时间而非由本人意愿触发结算，以替代"第二个人"的独立性。

**多人场景**：五节点可分派给不同人，重点保证**红队与核查人对委托人独立**——验收标准由委托人定，但"是否达标"的判定不能由委托人一人闭环。现实接口人对外部反馈的采集口径需对全员公开，防止内部各节点之间互相背书形成又一个封闭环。

> **降低的错误类别：** 自证偏差（AI 给自己打分）、价值边界由 AI 代定、攻击同质化、内部互相背书形成封闭环、度量漂移无人盯。
> **外行如何检查：** 在 TraceIR 里搜任一承重★结论，确认"提出""核查""攻击"三件事不是同一身份签的；同一身份包揽即为红线，1 分钟内可发现。

---

### 6.3 Decision Diff：版本升级判决（钉死到外部现实准入门槛）

系统每一次版本升级（新增/删除/改写某类主线格式、某条 T 规则、某个资产模板）都必须过 **Decision Diff**。Decision Diff 不比字数、不比措辞、不比"读起来更顺"，只比一件事：**承重结构是否真改善**。其字段如下（SystemDecisionDiff）：

| 字段 | 含义 | 取值/示例 |
|---|---|---|
| frame_diff | 边界/适用范围是否变化 | 收窄/不变/扩张 + 说明 |
| claim_diff | 承重★主张集合的增删与强度变化 | 新增 N 条、降级 M 条 |
| evidence_diff | 证据 V 级与 source_root 覆盖变化 | 平均 V 级、外部事实覆盖率 |
| action_diff | 是否改变了真实 next-step 决策 | 改/不改 + 改在何处 |
| attack_diff | 对同一异构对抗包的存活率变化 | baseline 存活率 vs 新版存活率 |
| cost_diff | 总人类分钟数 + 外行复核耗时变化 | +/- 分钟（来自 Process Cost Meter） |
| verdict | 综合判决 | improvement / conditional-improvement / inconclusive / regression |

真实风格样例（一行）：

> `frame_diff=不变; claim_diff=核心★ 7→7（1 条由 V2 升 V3）; evidence_diff=外部事实覆盖 71%→86%; action_diff=改（端点选择由 A 改 B）; attack_diff=异构包存活 4/12→2/12; cost_diff=+9 人类分钟/外行复核 +1 分钟; verdict=conditional-improvement（待 Hard Settlement Run 结算确认）`

**正面回应审计问题②与⑥——版本准入门槛：**

1. **外部现实准入门槛是升级判决的最高门槛。** 任何"某类主线格式的保留/删除/新增"，至少要经过一次**对外部现实可结算的 Hard Settlement Run**（带预注册 primary endpoint、resolve_by、单一 Reality Contract、baseline vs Kernel 双轨同人时预算）的**外部结果**，才有资格被记为 improvement。
2. **无外部结算的"改进"封顶 inconclusive。** 若一次升级只有内部仪表变好（更短、更整齐、内部一致性更高），但没有任何 Hard Settlement Run 的外部结算支撑，则 verdict **最多只能是 inconclusive，不得记为 improvement**，且不得据此删除任何既有主线格式。删除既有格式属不可逆动作，按 T12 须有回滚路径（Graveyard 保留 + Sunset Policy 留窗）。
3. **primary endpoint 是压住所有二级仪表的唯一一级判据。** 预注册的单一一级终点恒为：**相同人时预算下，真实案例 next-step 决策质量是否优于 baseline。** 反膨胀（Process Cost Meter）、校准（Calibration Scorecard）、信度（Reliability Report）、可复现（Reproducibility Seal）全部为**二级仪表**——它们可以解释为什么、可以否决（任一二级仪表显著恶化可把 verdict 拉为 regression 或 conditional），但**任一或全部二级仪表变好都不能单独把 verdict 抬为 improvement**。

这条规则的作用，正是挡住审计指控的"**局部进步、整体失效**"：当每块二级表都变好、但同人时预算下真实 next-step 决策质量并不优于 baseline（primary endpoint 未达），Decision Diff 判 **inconclusive 或 regression**，升级被拒。换言之，"每块表都变好"在本系统里**不构成升级理由**；唯一构成升级理由的是 primary endpoint 在外部结算中胜出。EQV-triage 仅用于决定哪些升级需要全套 Hard Settlement Run、哪些可用轻量结算，但不能豁免 primary endpoint 本身。

> **降低的错误类别：** 版本号注水（改措辞当改进）、向可测代理漂移、删主线格式无外部依据、二级仪表全绿掩盖整体退化、不可逆删除无回滚。
> **外行如何检查：** 翻任一标 improvement 的版本记录，问一句"它的 Hard Settlement Run 结算单在哪、primary endpoint 赢没赢 baseline"；找不到结算单或 primary endpoint 没赢，就把它打回 inconclusive。30 秒一句话即可证伪。

---

### 本部分 降错/可检查 总览

| 机制 | 降低的错误类别 | 外行如何检查（30 秒–5 分钟） |
|---|---|---|
| 6.1 STPA/UCCA 控制结构 | 推测当定论、草率降级、过度工程、无回滚不可逆动作、越权工具调用 | 打开承重★结论看认识地位标签与 V 级，{推测}或 <V3 却无"待核查"即违规 |
| 6.1 工具层权限一等公民 | 越权调用、写删未确认、凭证泄入上下文 | 抽一条工具调用日志，看是否在白名单、是否有二次确认与作用域 |
| 6.2 五节点分工 | 自证偏差、价值边界 AI 代定、攻击同质、内部互相背书 | TraceIR 中确认"提出/核查/攻击"非同一身份所签 |
| 6.2 单人轮换留痕 | 单人模式跳过现实接口人、身份混签 | 查 Hard Settlement Run 是否在执行前预注册并由时间触发结算 |
| 6.3 Decision Diff + 外部现实准入门槛 | 版本注水、可测代理漂移、无据删主线格式 | 查 improvement 版本是否附 Hard Settlement Run 结算单 |
| 6.3 primary endpoint 单一一级判据 | "局部进步、整体失效"、二级仪表全绿掩盖退化 | 问 primary endpoint 是否在同人时预算下赢过 baseline，没赢即打回 |

<div style="page-break-after: always;"></div>

---

## 附录 A：Runpack —— 把方案落成可运行的文件系统

本附录把前六部分的所有资产**转译成磁盘上的文件结构**，使整套方案"有可运行物，不止有方法论"。它直接回应审计的最高处方：**冻结理论，建 Runpack，跑一次真实结算**。

### A.1 可照建的目录树

```
runpack/
├─ project_ir/                       # ProjectIR 四层（每次运行一份快照）
│   ├─ intent_ir.md                  # 意图层：验收标准先于方案
│   ├─ epistemic_ir.md               # 认识层：claims + evidence + unknowns
│   ├─ action_ir.md                  # 行动层：candidate_actions + decision_rule
│   └─ governance_ir.md              # 治理层：权限 + type_errors + exit_ticket_status
├─ cases/                            # CaseBank 分区
│   ├─ dev/  regression/  adversarial/  holdout/  graveyard/
│   └─ index.csv                     # case_id, family, stakes, split, has_outcome, repro_class
├─ traces/                           # 每次运行一行 JSONL（TraceIR = 公共审计摘要）
│   └─ 2026-06-05_run-0007.jsonl
├─ claims/        claim_store.csv    # claim_id, text, 认识地位, V级, 承重★, weakest_dim
├─ evidence/      evidence_store.csv # provenance, source_root, freshness, independence
├─ contracts/     reality_contracts.md   # 每个 next-step 一份 Reality Contract
├─ bugs/          RBR-0001.md ...    # 推理 bug：复现输入 + 预期不变量 + 回归测试
├─ calibration/   scorecard.csv      # forecast_p, resolve_by, outcome, brier, log_score, debt
├─ reliability/   2026Q2_report.md   # 标签信度（Krippendorff α / Gwet AC1），周期性
├─ sunset/        ledger.md          # 标记→off-run→停用→坟场→复活，含复活条件
├─ cost/          process_cost.csv   # 每次运行的人时/强制字段/是否改行动·拦错
├─ settlement/    hard_settlement/   # Hard Settlement Run 预注册 + 双轨结果 + 结算
├─ templates/     intent_ir.md  reality_contract.md  exit_ticket.md  rbr.md  decision_diff.md
└─ reports/       control_panel.md   decision_diffs.md   primary_endpoint.md
```

> **降低的错误类别：** "有方法论但无可运行物"——机制停留在文档名词、从未落地为可被第三方打开的文件。
> **外行如何检查：** 任跑一次后，打开 `runpack/`，对照本树看 `traces/`、`contracts/`、`bugs/` 三个目录是否都新增了对应文件；缺一个，就说明这次运行没有产出该资产。

### A.2 资产 ↔ 文件 ↔ 部分 映射

| 资产 | 文件 | 定义于 | 谁维护（节点） |
|---|---|---|---|
| ProjectIR 四层 | `project_ir/*.md` | 第一部分 | 委托人/框架者 |
| 三轴标签 / TypeChecker | `claims/claim_store.csv` | 第二部分 | 核查人 |
| EQV-triage | `evidence/evidence_store.csv` | 第二部分 | 核查人 |
| TraceIR + 可复现性印章 | `traces/*.jsonl` | 第三部分 | 自动产出 |
| Reality Contract | `contracts/reality_contracts.md` | 第三部分 | 现实接口人 |
| Exit Ticket | `governance_ir.md` 的 `exit_ticket_status` | 第三部分 | 全体（硬闸） |
| Attack Budget / 异构对抗 | `cases/adversarial/` | 第四部分 | 红队 |
| CaseBank / RBR | `cases/*`、`bugs/*.md` | 第四部分 | 红队 + 核查人 |
| Process Cost Meter | `cost/process_cost.csv` | 第五部分 | 流程校准人 |
| Sunset Policy / Graveyard | `sunset/ledger.md` | 第五部分 | 流程校准人 |
| Calibration Scorecard | `calibration/scorecard.csv` | 第五部分 | 现实接口人 |
| Reliability Report | `reliability/*.md` | 第五部分 | 流程校准人 |
| Decision Diff | `reports/decision_diffs.md` | 第六部分 | 流程校准人 |
| Hard Settlement Run | `settlement/hard_settlement/` | 红线 | 现实接口人 |

### A.3 一次运行的生命周期（端到端时序）

```
意图(自然语言)
  │  前端 pass：解析 → IntentIR（先写 acceptance_criteria，后写方案）
  ▼
分诊 → L0–L4（固定 triage rubric）── L0 ─► 仅 MVE-4 三步 ─► 直答
  │  L2+
  ▼
中端 pass：TypeChecker(三轴+T1–T12) · 数据流(证据→承重★主张) · 红队模糊 · VoI 停机
  │  产出 EpistemicIR / ActionIR / GovernanceIR
  ▼
Exit Ticket（runtime 硬闸）
  ├─ 承重★主张未降到可查叶子？ ─► run invalid
  ├─ 存在 blocking 型 type error？ ─► run invalid
  ├─ next-step 未绑 Reality Contract？ ─► run invalid
  └─ 全通过
  ▼
后端 pass：输出 Project Brief / Reasoning Dossier / Decision Matrix / Execution Plan + TraceIR 落盘
  ▼
绑定 Reality Contract（observable + 阈值 + due + owner）；概率主张进 Calibration Scorecard
  ▼  …（到 resolve_by）…
到期结算 ── pass ─► 扩展下一切片
            └ fail ─► 无责 Post-mortem ─► RBR ─► regression 回归测试 ─► 必要时 Sunset 组件
  ▼
（版本层）累积多次结算 → Decision Diff（外部现实准入门槛）→ 升级/保留/回退
```

> **降低的错误类别：** 推理"出了系统就断片"——结论没有绑定到任何到期会被现实检验的观察量，失败也不回流为可复用的回归测试。
> **外行如何检查：** 随机抽一条已过 `due` 的 Reality Contract，问："它结算了吗？结果是 pass 还是 fail？若 fail，对应的 RBR 和回归测试在哪？"三者缺一，闭环就没闭上。

### A.4 Hard Settlement Run 预注册模板（现在就能用）

这是审计开出的**唯一最高 ROI 动作**，也是 v1.0 落地的第一道地板。复制下表、**在开跑前填死**，不得事后修改：

```yaml
HardSettlementRun:
  run_id:            HSR-0001
  preregistered_at:  <开跑前时间戳>        # 事后不可改
  task:              <一个真实、可逆、14–30 天内能外部结算的中赌注任务>
  primary_endpoint:  "相同人时预算下，Kernel 轨的 next-step 决策质量是否优于 baseline 轨"
  # —— 事前钉死的四样，缺一不可 ——
  fixed_next_step_decision:  <最终要做的那一步，写死>
  top3_load_bearing_claims:  [ <★1>, <★2>, <★3> ]   # 各带认识地位 + 当前 V 级
  reality_contract:
    observable:      <一个客观、可被第三方测量的量>
    baseline:        <当前常规做法的实测值>
    threshold_pass:  <通过阈值>
    threshold_fail:  <失败阈值>
    sampling:        <N 条 / 覆盖 / 采集窗口>
  resolve_by:        <到期日>
  # —— 双轨（同人时预算）——
  tracks:
    baseline:  "不用 ARBITER-UPRK，只用今天的常规做法"
    kernel:    "严格按 v1.0 跑，期间不得临时加件"
    human_time_budget: <两轨相同的人类分钟数上限>
  # —— 到期只看这四个量，不多看 ——
  settlement_metrics:
    action_changed:        <Kernel 轨是否改了行动?>
    errors_caught:         <是否抓到 baseline 会漏的错?>
    total_human_minutes:   <两轨各自总人时>
    lay_review_minutes:    <外行复核各轨耗时>
  verdict:           <pending | kernel_better | no_difference | baseline_better>
```

> **降低的错误类别：** "缸中之脑"——系统在内部循环里自我满足，从不接受一次外部现实的裁决。
> **外行如何检查：** 看 `settlement/hard_settlement/HSR-0001.yaml`：`preregistered_at` 是否早于任务开跑？四样事前钉死项是否在开跑前就已填满、之后未被改动（看 git/时间戳）？只要有一项是事后补的，这次结算就不算数。

### A.5 v1.0 自身的 Decision Diff 与 Process Cost（自指审计 · 不打满分）

用系统自己的工具审"写 v1.0 这份方案"这件事，防止"更长 = 更好"的幻觉。

```
SystemDecisionDiff // v0.5(探索日志) -> v1.0(规格定稿)
frame_diff:    无重构。问题仍是"通用项目推理内核如何降错且可检查"；
               边界从"无强制约束的探索日志"收紧为"具约束力的规格 + runtime 硬闸"。
claim_diff:    承重主张未变；新增一条——"内部测量若不锚定外部现实即缸中之脑"
               （来自独立审计，已升为不变量 §0.4#8）。
evidence_diff: 仍主要是论证 + v0.5 的 5 个示例案例；
               外部现实结算 = 0（Hard Settlement Run 尚未跑）。
action_diff:   把 Exit Ticket 从 checklist 升为 runtime 硬闸；
               把 Decision Diff 钉到外部现实准入门槛；deferred verdict 收紧为有界。
attack_diff:   红队矛头转向 v1.0 自己（见各部分末尾的残余风险列）。
cost_diff:     一份完整规格文档（时间/注意力成本真实存在）。
verdict:       conditional-improvement —— 兑现了"把每处自审钉一根现实桩"，
               但 primary endpoint 尚无外部结算，故不得记为 improvement。
```

```
ProcessCostMeter // 对象 = "撰写 v1.0 本身"
errors_caught:     是 —— 暴露 v0.5"协议可绕过""无外部地板"并据此把 Exit Ticket 升为硬闸。
decision_changed:  是 —— deferred verdict 收紧、Decision Diff 绑外部门槛（非仅承诺）。
external_cost:     一份完整规格文档。
overhead_verdict:  borderline-to-justified —— 改变了系统结构，但真正证明要等 HSR-0001。
delete_candidate(下一版自审): 若 v1.1 又写成长文却没跑 Hard Settlement Run，则"写长文"本身应被 Sunset。
```

> **降低的错误类别：** 方法论项目用"又写了一版"冒充进步，而承重结构毫无改善。
> **外行如何检查：** 逐行看上面的 `claim_diff / action_diff`：除了篇幅，是否真有承重主张或行动改变？若没有，verdict 应为 inconclusive 而非 conditional-improvement。

### A.6 primary endpoint 与版本准入门槛（压顶判据 · 重申）

- **唯一一级判据（primary endpoint）**：相同人时预算下，真实案例的 next-step 决策质量是否优于 baseline。一切二级仪表（反膨胀计数、校准分、信度系数、可复现率）都是辅助，**不得僭越**这条一级判据。
- **外部现实准入门槛**：任何主线格式的保留/删除/新增，至少要经过一次对外部现实可结算的 Hard Settlement Run 的外部结果；无外部结算支撑的"改进"，Decision Diff 的 verdict 最多记为 `inconclusive`。
- **防"每块表都变好但整体没更能做成事"**：当二级仪表全面改善而 primary endpoint 未改善时，判定为**测量学漂移**，触发测量学封顶规则（第五部分 §5.5），相关新测量层进入 Sunset 候选。

> **降低的错误类别：** 局部进步、整体失效——优化了一堆容易记账的代理变量，真实判断质量却没提升。
> **外行如何检查：** 打开 `reports/primary_endpoint.md`，问："最近一次版本升级，这条一级判据有没有一个来自真实结算的数？"若只有二级仪表的数、没有一级判据的外部结果，这次升级就不该叫"改进"。

### A.7 已知边界与未解决问题（诚实登记，不掩盖）

| 开放问题 | 现状 | 封顶 / 下一步 |
|---|---|---|
| 真正独立、便宜的异构评判者从哪来 | 异构模型可能同源、共享盲区，α 高也许是假独立 | 硬约束，非软件可解；高赌注引入人类抽查 |
| "承重性"的构念效度 | 测得准（信度）≠ 测得对（效度），Goodhart 的根 | 需多次 Hard Settlement Run 校准 |
| 随机回归阈值（多数票 ≥ 0.9K 的 0.9/K） | 拍脑袋 | 按赌注分层实测后再定 |
| 漂移是否频繁到值得专门组件 | Drift Watch 仍是 parking lot | 跨版本运行积累后再决定是否升为主线 |
| 测量学无限回归在哪封顶 | 用"外行可核查 + Reality Contract"强制封顶 | 谁来判、在哪层封，仍需实测 |
| Sunset 会不会真被执行 | v1.0 收紧了 deferred verdict | 下一轮必须真移一个组件入 graveyard |

> **降低的错误类别：** 把"未解决"包装成"已解决"，用实验计划冒充实验结果。
> **外行如何检查：** 随机抽一个本表中的开放问题，问 AI："这条到底解决了没？"——若它给出确定答案而非"仍开放、计划用某次结算验证"，它就在掩盖边界。

### A.8 全系统 降错 / 可检查 一页速查

| 子系统 | 降低的核心错误 | 外行一招抽查 |
|---|---|---|
| L0–L4 分诊 | 低赌注被重机器碾压 / 高赌注被草率降级 | 抽一次运行问"为什么定这一级？" rubric 是否给得出一致答案 |
| 三轴标签 + TypeChecker | 模型最优伪装成定理、同源证据当独立 | 抽一条★主张看认识地位与 V 级是否填、T11 是否对同源报警 |
| EQV-triage | 用六维伪精度堆砌证据可信度 | 看证据条目是否只标"最弱维度"而非一堆 0/1/2 |
| TraceIR | 把内部思维链当审计对象 / 模式崩溃 | 看 trace 是否只有结论级摘要+指针，无逐字内心独白 |
| 可复现性印章 | 把随机运行当可逐字回归 | 看回归断言是分布化（≥ceil(0.9K)）还是逐字相等 |
| Reality Contract | 下一步没有客观结算量 | 抽一个 next-step 看有无 observable+阈值+due |
| Exit Ticket | 最需审计时跳过审计 | 找一次 run invalid 记录，确认它真的没出决策 |
| Attack Budget | 走过场的假对抗 | 看高赌注★主张是否分到了异构评判者火力 |
| CaseBank·RBR | 同一推理 bug 反复重犯 | 抽一个 RBR 看有无复现输入 + 回归测试 |
| Process Cost Meter | 组件只增不减、沉没成本膨胀 | 看是否有 delete_candidate，依据是不是人时/拦错硬量 |
| Sunset Policy | 删除变口号 / 慢变量被误杀 / 墓地复活污染时序 | 看坟场条目有无 off-run 证据、复活条件、复活后是否重新计时 |
| Calibration Scorecard | 概率主张只登记不结算 / 挑食刷分 | 抽一条过期预测看 Brier 是否打了、覆盖率守则在不在 |
| Reliability Report | 把"标签"默认成客观事实 | 看高赌注标签是否 ≥2 个信息隔离评判者 + α/AC1 |
| STPA·UCCA | 该问没问 / 不该给确定性却给了 | 抽一次输出看"确定性结论"是否其实是判断/推测 |
| Decision Diff | "更长 = 更好"的版本幻觉 | 看最近升级 verdict 是否有外部结算支撑 |
| Hard Settlement Run | 缸中之脑：从不接受外部裁决 | 看 `settlement/` 里有没有一次预注册、已结算的真实运行 |

---

*ARBITER-UPRK v1.0 完整系统设计方案 · 终。Layer 0 真理之源。本文件脱离代码自足；Claude skill（Layer 1）= 本规格原样 + 对可确定化子集的 runtime 检查器。在 HSR-0001 完成结算之前，本方案关于"系统能让决策更真"的主张，验证成熟度上限为 V2。*

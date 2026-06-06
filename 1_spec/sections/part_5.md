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

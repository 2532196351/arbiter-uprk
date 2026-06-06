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

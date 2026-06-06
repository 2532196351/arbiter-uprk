# 02 · 良类型系统深度参考：三轴标签 · TypeChecker T1–T12 · EQV-triage

## 用途：执行"给承重主张打三轴标签 / 跑 TypeChecker / 做证据分诊（EQV-triage）"时按需查阅

本文件是操作级深度参考（按需加载，非常驻）。概览见薄 SKILL.md。术语以 `00_frontmatter.md §0.6` 全局术语表为单一真理来源；本文与之冲突时以术语表为准。

适用范围：EpistemicIR 上的每条主张。输出形态：`type_errors`（喂给 Exit Ticket）。任何未解决的 `severity=blocking` type error → Exit Ticket 判 `run invalid`，禁止输出决策。

---

## 1. 三轴标签系统（轴①认识地位 / 轴②验证成熟度 / 轴③决策承重）

每条进入 EpistemicIR 的主张携带三个**正交轴**，三轴各自独立赋值，组合才构成该主张的"类型"。缺任一轴 → T1。

### 1.1 轴① 认识地位（这条主张"凭什么成立"）

| 枚举值（key） | 判定标准（达成条件） | 误用风险 | 正确写法（模板） |
|---|---|---|---|
| `定理/演绎` (THEOREM) | 在**明示的**形式系统/假设下已形式化证明，结论由前提演绎必然得出 | 把经验主张或近似当定理；省略成立的假设域 | "在假设 A1–A3 下，由 X 演绎得 Y（系统：…）" |
| `模型最优` (MODEL-OPT) | 仅在**明确陈述的**模型/目标/约束下为最优或为真，模型本身可被攻击 | **伪装成定理——裹数学的幻觉头号通道**；隐去模型，把"模型内最优"读成"现实最优" | "在模型 M（目标 g、约束 C）下最优；M 的可攻击点：…" |
| `数据` (DATA) | 关于世界的主张，**委托人能独立验证其来源**（可打开、可重算、可复现） | 与检索混淆，把不可独立核查的来源当可验证数据 | "据 <可打开指针>，值=…；外行可自行重算/复现路径：…" |
| `检索` (RETRIEVED) | 来自**本身需要信任**的来源，**无独立核查途径** | 冒充数据；省略"需信任"这一前提 | "据 <来源>（需信任，无独立核查途径），…" |
| `启发` (HEURISTIC) | 看似合理的论证，**未经证明** | 当作结论承重 | "启发式：…（未证明）" |
| `判断` (JUDGMENT) | 一次下注/取舍，依赖**未消解的不确定性** | 不给押注反对的活备选，伪装成数据/定理 | "判断：选 X 而非 Y（活备选 Y 的理由：…）" |
| `假设` (ASSUMPTION) | 当作给定、**标记待审** | 沉默地承重，从不回审 | "假设：…（待审；证伪它会推翻：…）" |
| `推测` (SPECULATION) | 一次生成性跳跃，**尚未辩护** | 在收敛终稿/承重位残留 | "推测：…（收敛前必须了结或丢弃）" |

**钉死项（不可绕过的两条判据）**
- **数据 vs 检索 的唯一判据 = "委托人能否独立验证来源"**：能打开、能重算、能复现 → `数据`；只能信 → `检索`。
- **`模型最优` 严禁标为 `定理`**：二者混淆由 T2 报 `blocking`。

> 降错/外行可检查：抽一条结论问"这是三轴里哪三个标？"；若标 `数据`，点开来源指针看自己能否打开/重算；若标 `定理`，问其成立假设是什么。

### 1.2 轴② 验证成熟度 V0–V5（这条主张"被现实压到了哪一级"）

V 级是一条整数刻度（V0…V5），可被 T7/T11/EQV-triage 做离散 **−1** 降级。

| 级 | 达成条件 | 外行如何确认到了这级 |
|---|---|---|
| V0 | 未验证断言，仅有生成 | 文档里只有结论，没有任何检查记录 |
| V1 | **内部一致性**：与同一 run 内其它主张、单位、前提无矛盾 | 看 TraceIR 是否有一致性检查通过项；自查结论是否自相矛盾 |
| V2 | **多源交叉或独立复算**：≥2 个互不同源（不同 `source_root`）来源一致，或换一条路径重算得同结果 | 让 AI 列出 ≥2 个来源并点开看是否真不同源；自己用计算器复算关键数 |
| V3 | **外部一手来源核实**：直接核对一手出处（原始文档/规范/实测） | 打开 AI 给的一手出处链接，确认结论确在其中 |
| V4 | **真实环境小样本交割**：在真实环境跑通一个小样本并产出可观测结果（一次小规模 Hard Settlement 有结果） | 看是否有一次真实运行的产物（截图/日志/输出），而非"应该能" |
| V5 | **全量现实结算 + 可复现回归**：全量交付被现实结算，且 Reproducibility Seal 下可重跑回归 | 索要回归脚本/Seal，确认重跑得同结果；看 Reliability Report |

关键门槛：**T4 要求核心★ 的 `数据/检索` 主张 ≥ V3**。低于 V3 即阻断。

### 1.3 轴③ 决策承重（这条主张为假，结论会怎样）

| 枚举值 | 判定标准 | 后果 |
|---|---|---|
| `核心★` | **该主张为假 → 结论崩塌** | 强制审计信封；受 T3/T4 钉死；受 Exit Ticket 硬闸 |
| `辅助` | 为假会削弱但不推翻结论 | 标签完整即可，建议补证据 |
| `装饰` | 不影响决策（背景/措辞/动机） | 仅需地位标签，不触发强制信封 |

**承重判定法（反事实测试）**：假装该主张为假，重跑结论是否成立——崩塌即 `核心★`。承重位标签真实性由 TypeChecker 全程盯防（尤其 T3/T4）。

### 1.4 审计信封字段表（`核心★` 强制填写）

完整三轴标签 + 信封的 JSON 形态（字段名钉死）：

| 字段（key） | 含义 | 必填条件 |
|---|---|---|
| `claim_id` | 主张唯一 id | 全部 |
| `text` | 主张文本 | 全部 |
| `axis1_epistemic_status` | 轴①枚举值（见 1.1） | 全部 |
| `axis2_verification_maturity` | 轴②V0–V5 | 全部 |
| `axis3_load_bearing` | 轴③枚举值（核心★/辅助/装饰） | 全部 |
| `envelope.derivation` | 该主张如何得出 | `核心★` |
| `envelope.how_layperson_checks` | 外行 30秒–5分钟可执行的抽查动作 | `核心★` |
| `envelope.calibration` | 校准置信（0–1） | `核心★` |
| `envelope.source_root` | 证据根（判同源用，喂 T11） | `数据/检索` |
| `envelope.stale_at` | 时效到期时刻（喂 T7） | 时效敏感主张 |
| `envelope.alive_alternative` | 活备选（`判断` 需有） | `判断` |
| `envelope.falsifier` | 证伪者（什么观测会推翻它） | `核心★` |

样例：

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

> 降错/外行可检查：把"模型内最优"当"现实最优"、把需信任来源当可独立验证、把未验证断言当既成事实、承重主张被悄悄低标——抽一条 `核心★` 看它 V 级是否 ≥V3、是否有 `falsifier` 与 `how_layperson_checks`。

---

## 2. TypeChecker v0.2：T1–T12 完整规则表

逐条主张匹配。严重级三档：`blocking`（阻断出决策）/ `major`（必须降级或补证据，记入 GovernanceIR）/ `minor`（lint 提示）。

| 规则号 | 名称 | 触发条件（可机器/人判定） | 动作 | 严重级 |
|---|---|---|---|---|
| T1 | 标签完整性 lint | 任一主张缺三轴任一轴标签 | 拒收该主张，要求补齐三轴 | `major` |
| T2 | 模型最优不得伪装定理 | 主张含优化/"最优/最佳"语义但标 `定理`；或标 `模型最优` 却未列出模型(目标+约束) | 强制改标 `模型最优` 并补可攻击模型；拒绝 `定理` 标 | `blocking` |
| T3 | **禁止推测承重** | `axis3=核心★` 且 `axis1∈{判断,推测}` 且 `axis2≤V1` | run invalid 前置：升级标签+提级证据，或将该主张降为辅助/装饰 | `blocking` |
| T4 | **核心★强制外部事实验证** | `axis3=核心★` 且 `axis1∈{数据,检索}` 但 `axis2<V3`（未达外部一手核实） | 阻断：要求提至 ≥V3，否则不得承重 | `blocking` |
| T5 | 最优性诚实 | 出现"最佳/最优/最高效"措辞但未给 目标+约束 | 补 目标/约束 并改标 `模型最优`；做不到则降为 `判断` | `major` |
| T6 | 隐藏前提/省略三段论 | 论证结论无法由已陈述前提推出，存在未声明的桥接前提 | 显式写出隐藏前提并赋三轴标签（隐藏前提常自身是 ★） | `major` |
| T7 | **时效过期自动降级/冻结(stale)** | `now() > stale_at`，或依赖随时间变化的事实而无 `stale_at` | 自动置 `status=stale` 并 `V−1` 冻结；其为 ★ 则升 `blocking` | `major`（★ 时升 `blocking`） |
| T8 | 数值/单位一致性 | 同一量纲跨主张单位不一致、量纲运算不闭合、数量级矛盾 | 阻断该数值链，要求统一单位/重算 | `blocking`（量纲不闭合）/ `major`（口径不一） |
| T9 | 不行动也有机会成本 | 决策含"不做/维持现状/暂缓"分支但未对其标注成本与风险 | 要求给"不行动"分支同等承重的标签与机会成本 | `major` |
| T10 | **专家委托门槛** | 主张所需能力 > 当前可达能力门槛（领域/资质阈值），却以自有判断承重 | 必须降级（标 `判断` 并降承重）或外包给专家/工具；达不到门槛不得以 ★ 出 | `blocking` |
| T11 | 证据同源报警 | 一条 ★ 主张的多个"独立"证据 `source_root` 相同 | 撤销 V2+ 资格（同源不算多源），回落 V1 并要求真正独立来源 | `major` |
| T12 | **不可逆行动绑回滚** | 主张/决策触发不可逆行动（删除/上线/支付/对外承诺）且无 撤销/回滚/kill-switch 绑定 | 阻断：不可逆动作前必须绑回滚/撤销/kill，否则禁止出决策 | `blocking` |

附加：**`LEAF` 检查**（叶子可查）——`核心★` 主张若无独立证伪者、无可问专家的问题、无外行可查叶子 → `blocking`（见伪代码）。

### 2.1 typecheck 伪代码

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

### 2.2 blocking → 阻断出决策（与 Exit Ticket 联动）

```
te = typecheck(EpistemicIR)
if any(e.severity == "blocking" for e in te):
    ExitTicket.verdict = "run invalid"          # runtime hard gate
    GovernanceIR.record(blocked_by=te, skipped=false)
    refuse_to_emit_decision()                    # 禁止输出任何决策
```

### 2.3 三点钉死（不可绕过，关审计问题①"可绕过的治理"）

1. **硬闸前置**：决策出口唯一经过 Exit Ticket；它把 `typecheck()` 的 blocking 列表作 veto 输入，blocking 非空即 invalid。
2. **跳过即 invalid**：把"未运行 TypeChecker / 跳过某规则 / 静默吞掉 type error"本身定义为一类 blocking；Exit Ticket 要求 `typecheck` 执行证据（覆盖全部 ★ 主张），缺证据即判 run invalid，**不默认放行**。
3. **GovernanceIR 留痕**：每次 blocking、降级、跳过尝试都写入 GovernanceIR（规则号、主张 id、时间、处置），缺口在 TraceIR 中对外行可见。

> 降错/外行可检查：在 TraceIR 找"TypeChecker 结果"段，确认 `type_errors` 中 blocking 计数 = 0；随机点一条 ★ 主张看 V≥V3 且绑回滚；若文档无 TypeChecker 执行记录或 Exit Ticket 未引用其结果，直接判这次 run 不可信。

---

## 3. EQV-triage：放弃伪精度的证据分诊

**立场**：废弃旧六维 0/1/2 加总打分（实测 `decision_changed=0`、`overhead=excessive`，是伪精度）。只保留两件事：**标出最弱一维 + 触发对 V 轴的离散降级**。不产出连续分数。

### 3.1 六维枚举（用于定位最弱环节，不再各自计分）

| 维度（key） | 含义 | 最弱时的典型病灶 | 联动 |
|---|---|---|---|
| `directness` | 证据与主张的直接程度（一手 vs 几手转述/类比外推） | 用相邻情形外推冒充直接证据 | — |
| `freshness` | 证据时效（是否仍反映当前现实） | 引用已过期旧事实 | 喂 T7 |
| `independence` | 证据来源相互独立程度 | 多个"来源"同源 | 喂 T11 |
| `auditability` | 委托人能否独立打开/重算/复现 | 只能信、无可核查指针 | 触发 Exit Ticket 叶子检查 |
| `adversarial_exposure` | 是否经过对抗检验/反例搜索 | 从未被红队的顺风结论 | — |
| `action_relevance` | 证据是否真切中"决策实际依赖的那一点" | 证据扎实但答非所问，不支撑承重处 | — |

### 3.2 降级触发规则

1. 对每条主张，**只找最弱的一维**（`weakest_dimension`），不算总分。
2. 若最弱维度触及某 **`核心★`** 主张 → 触发：**该主张 V−1**，或要求补足该维度证据（二选一，由旋钮成本档决定优先哪个）。
3. 降级后若 ★ 主张跌破 T4 门槛（<V3）→ 由 TypeChecker 升 `blocking`，回流 Exit Ticket。
4. 非承重主张的弱维度仅作 `minor` 提示，不强制降级。

### 3.3 EQV-triage 字段表

| 字段（key） | 含义 |
|---|---|
| `claim_id` | 主张 id |
| `weakest_dimension` | 六维之一（见 3.1） |
| `weakest_reason` | 具体理由（须可被外行复核） |
| `touches_load_bearing` | 是否触及 `核心★`（bool） |
| `trigger` | `V_downgrade` / `补证据` / `minor` |
| `v_before` / `v_after` | 降级前后 V 级 |
| `links.typecheck_rule` | 联动的 T 规则号 |
| `links.v_axis` | `axis2_verification_maturity` |

样例：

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

> 降错/外行可检查：对一条 ★ 主张问"这条证据最弱的一环是哪个？"，看回答是否是六维之一且给了具体理由；若最弱维触及承重却没降级也没补证据，判这次分诊失效。

---

## 4. 本部分 降错 / 可检查 总览

| 机制 | 降低的错误类别 | 外行 30秒–5分钟抽查动作 |
|---|---|---|
| 三轴标签（§1） | 模型最优伪装定理、数据/检索混淆、承重主张低标 | 抽一条结论问"哪三个标？"；标 `数据` 就点来源能否打开/重算 |
| TypeChecker T1–T12（§2） | 推测承重、★ 未外部核实即出、过期当现行、伪多源、不可逆无退路 | 在 TraceIR 找 TypeChecker 段，确认 blocking=0；抽 ★ 看 V≥3 且绑回滚 |
| 硬闸（§2.3，关问题①） | 治理在高压时被跳过、type error 被静默吞掉 | 文档若无 TypeChecker 执行记录或 Exit Ticket 未引用其结果，直接判 run 不可信 |
| EQV-triage（§3） | 评分伪精度、最弱环节被平均掩盖、承重处证据短板被忽略 | 对 ★ 问"最弱一环是哪维？"；触及承重却未降级/补证即判分诊失效 |

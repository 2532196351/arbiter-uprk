# 03 · 运行时资产深度参考（TraceIR / Reproducibility Seal / Reality Contract / Exit Ticket）

## 用途：执行"出一次 run 的可审计资产、绑现实结算、过输出硬闸"时按需查阅。

本文件是操作级深度参考（按需加载，非常驻）。术语遵循 §0.6 单一真理来源：IR 四层（IntentIR/EpistemicIR/ActionIR/GovernanceIR=ProjectIR）、三轴标签（认识地位 / 验证成熟度 V0–V5 / 决策承重 核心★·辅助·装饰）、运行强度 L0–L4、TypeChecker T1–T12。资产名统一拼写：`TraceIR`（≠隐藏思维链）·`Reproducibility Seal`·`Reality Contract`·`Exit Ticket`（runtime 硬闸）·`Hard Settlement Run`·`primary endpoint`。

四类资产的关系链：**TraceIR**（记录这次 run 主张了什么、被哪些 type error 拦过、留了哪些待结算合约）→ **Reproducibility Seal**（声明在何种配置下输出/分布层可复现，禁止 overclaim 成"推理已复现"）→ **Reality Contract**（把每个 next-step 钉到一个外部可观察量 + 通过/失败阈值 + 到期日，拆"缸中之脑"）→ **Exit Ticket**（出决策前的 runtime 硬闸，6 条硬条件任一不满足则 `run invalid`，拒绝出决策）。

---

## 1. TraceIR：公共审计摘要（≠隐藏思维链）

### 1.1 定义与边界

TraceIR 是一次 run 的 **public audit summary（公共审计摘要）**：记录"可被独立第三方复核的结论级摘要 + 指向证据的指针"。它回答"这次 run 主张了什么、凭什么、被哪些 type error 拦过、留了哪些待结算合约"；**不**回答"模型内部逐 token 如何想"。它**绝不等同于** hidden chain-of-thought（隐藏逐字思维链）。

### 1.2 为什么 TraceIR 必须不是逐字思维链（两条硬理由）

| # | 理由 | 机制 | 结论 |
|---|---|---|---|
| 1 | **防模式崩溃 / 表征解耦（reward-hacking 风险）** | 一旦把模型内部逐字思维链当审计对象并打分，会诱使模型把"看起来可审计"这一表面属性优化进生成分布，使思维链与真实推理解耦，产出"为被看而写"的合理化叙事，污染推理本身 | 审计对象必须是 **output-level 可核查物**（结论 + 证据指针），而非 process-level 的内部独白 |
| 2 | **隐私 / 安全** | 逐字思维链常含对人、组织、未公开事实的未过滤敏感推断（中间假设、被否决的猜测、对委托人的推断），不应进入可分发的审计件 | TraceIR 只保留经裁剪的结论级条目与指针 |

### 1.3 TraceIR 完整字段表

| 字段 | 类型 | 含义 | 填写约束 |
|---|---|---|---|
| `run_id` | string | 本次 run 唯一标识 | 必填、唯一 |
| `ts` | ISO-8601 | 产出时间戳 | 必填 |
| `input_fingerprint` | hash | 输入规范化后的指纹（用于复算对齐，不存原文） | 必填；**不得**存原文 |
| `source_version` | string | 真理之源 Layer 0 提示词版本（语义化版本号） | 必填，如 `L0-1.4.2` |
| `model_id_version` | string | 平台模型标识 + 版本（漂移首要变量） | 必填，如 `claude-opus-4-8[1m]` |
| `decoding` | object | `{temp, top_p, seed?}` 解码参数 | 必填 |
| `repro_class` | enum | `deterministic` / `stochastic` / `version_pinned` | 必填；见 §2 |
| `sample_k` | int | 复算采样次数 K | stochastic 时 ≥1 |
| `decision_distribution` | map | K 次采样下 next-step 决策的分布 `{decision: count}` | stochastic 时必填 |
| `mode` | enum | 运行模式（探索 / 交付 / 审计…） | 必填 |
| `domain` | string | 项目领域标签 | 必填 |
| `intensity` | enum | 运行强度 L0–L4 | 必填；由分诊 rubric 选定 |
| `claims[]` | array | 承重主张：`{id, text, axis_epistemic, V_level, load(核心★/辅助/装饰), leaf_type}` | 每条 `load=核心★` 须带非空 `leaf_type` |
| `evidence_changes[]` | array | 本 run 内证据等级变更：`{claim_id, from_V, to_V, reason}` | 有升降级则记 |
| `type_errors[]` | array | TypeChecker 命中：`{rule(T1–T12), severity, claim_id, resolved}` | blocking 项须 `resolved=true` 才放行 |
| `red_team_attacks[]` | array | Attack Budget Sheet 消耗：`{attack, target_claim, outcome}` | L3/L4 必填 |
| `reality_contracts[]` | array | 本 run 绑定的现实合约 id 列表（详见 §3） | 每个 next-step 至少一个 |
| `calibration_items[]` | array | 进入 Calibration Scorecard 的概率主张：`{claim_id, p, resolve_by}` | 带概率 p 的主张必入 |
| `process_cost` | object | Process Cost Meter：`{human_minutes, layperson_review_minutes}` | 必填 |
| `exit_ticket_status` | enum | `valid` / `invalid`（详见 §4） | 必填；invalid 则禁出决策 |

`claims[].axis_epistemic` 枚举（§0.6 轴①）：`定理/演绎` · `模型最优` · `数据（可独立验证）` · `检索（来源需信任）` · `启发` · `判断` · `假设` · `推测`。
`claims[].V_level` 枚举（§0.6 轴②）：`V0`（未验证断言）· `V1`（内部一致）· `V2`（多源交叉/独立复算）· `V3`（外部一手核实）· `V4`（真实小样本交割）· `V5`（全量结算+可复现回归）。
`claims[].leaf_type` 合法值：`外行可查叶子` / `专家可查问题` / `便宜证伪者`。

### 1.4 JSONL 样例（一行，结论级，非思维链）

```jsonl
{"run_id":"r-2026-0605-1187","ts":"2026-06-05T09:41:12Z","input_fingerprint":"sha256:9f3a…c01","source_version":"L0-1.4.2","model_id_version":"claude-opus-4-8[1m]","decoding":{"temp":0.7,"top_p":1.0},"repro_class":"stochastic","sample_k":8,"decision_distribution":{"先做A/B灰度再扩量":7,"直接全量上线":1},"mode":"交付","domain":"零售选品","intensity":"L3","claims":[{"id":"c1","text":"渠道X的退货率显著低于行业基线","axis_epistemic":"数据","V_level":"V2","load":"核心★","leaf_type":"外行可查叶子"}],"evidence_changes":[{"claim_id":"c1","from_V":"V0","to_V":"V2","reason":"接入两个独立平台后台导出并独立复算"}],"type_errors":[{"rule":"T4","severity":"blocking","claim_id":"c1","resolved":true}],"red_team_attacks":[{"attack":"同源伪独立检验","target_claim":"c1","outcome":"通过(两源确为独立导出)"}],"reality_contracts":["rc-44"],"calibration_items":[{"claim_id":"c1","p":0.82,"resolve_by":"2026-07-15"}],"process_cost":{"human_minutes":35,"layperson_review_minutes":4},"exit_ticket_status":"valid"}
```

- **降低的错误类别：** 不可核查的自证、审计件污染推理（reward-hacking）、敏感推断外泄、"看起来严谨"替代"可核查严谨"。
- **外行如何检查：** 打开 TraceIR，对照任一 `load=核心★` 的 claim，点其 `leaf_type` 指针，确认它确实落到一个自己 30 秒内能复核的事实（如打开后台导出看那一格数字），而非一段说理。

---

## 2. Reproducibility Seal：可复现性印章

### 2.1 前提（诚实承认）

LLM 在 `temp>0` 下非确定性；即便 `temp=0`，跨平台/跨版本仍可能漂移。因此本系统**不**承诺"同一推理过程可被复现"，只在严格界定的层面承诺可复现，并把承诺写进印章字段。

### 2.2 字段表

| 字段 | 含义 | 取值/约束 |
|---|---|---|
| `model_id_version` | 模型标识 + 版本（漂移的首要变量） | 与 TraceIR 同步 |
| `decoding` | `{temp, top_p, seed?}` | 必填 |
| `repro_class` | 可复现性类别（见枚举） | 必填 |
| `sample_k` | 复算采样次数 K | stochastic 时 ≥2 才有分布意义 |
| `decision_distribution` | K 次采样下决策分布 | stochastic 必填 |
| `regression_assertion` | **分布化**回归断言（见 §2.4），**非**逐字相等 | stochastic 禁逐字回归 |

`repro_class` 枚举：

| 值 | 含义 | 适用 |
|---|---|---|
| `deterministic` | temp=0 且固定 seed/版本 | 可做强复现断言，但仍受跨平台漂移限制 |
| `stochastic` | temp>0，分布化复现 | 只能做分布带断言（≥X/K），禁逐字回归 |
| `version_pinned` | 仅在钉死版本下有效 | 版本一变即失效，须重新结算 |

### 2.3 诚实边界（正面回应审计 P5）

本印章为 **output-level / 分布层** 可复现：在记录的模型版本与解码参数下，重复运行 K 次，**决策与关键 type-error 触发**落在声明的分布带内。印章**不**支撑过程等价。

- **禁止 overclaim：** 不得表述为"推理已被复现 / 思维链一致 / 模型这样想过"。印章只说"在该配置下，决策分布稳定且关键校验稳定触发"。
- 对 `stochastic` 的 run，**禁止**做逐字回归（把随机运行当确定性回归是一种伪精度，由 Exit Ticket 条件③拦截，见 §4）。

### 2.4 分布化回归断言样例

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

断言写法规则：分布带用 `≥ ceil(p * K)` 或 `≥ K-1` 这类形式，**不得**写"完全一致 / verbatim"。每条断言须可由 TraceIR 的 `decision_distribution` 与 `type_errors` 直接核对。

- **降低的错误类别：** 把不稳定结论当稳定、把随机运行伪装成确定性复现、"复现了输出"被夸成"复现了推理"。
- **外行如何检查：** 看印章 `repro_class`；若是 `stochastic`，确认文中没有任何"推理已被复现"的措辞，且回归断言写的是"≥9/10"这类分布带，而不是"完全一致"。

---

## 3. Reality Contract：现实合约（缸中之脑的解药）

### 3.1 核心规则

每一个"下一步（next-step）"**必须**绑定且仅绑定一个 Reality Contract。它是把内部校验**接到外部现实结算**的接口：合约把一个主张翻译成"在现实里能被观察到的量 + 通过/失败阈值 + 到期日"，到期后由现实而非模型判定对错。

### 3.2 完整字段表

| 字段 | 含义 | 填写约束 |
|---|---|---|
| `id` | 合约唯一标识 | 必填，如 `rc-44`；与 TraceIR `reality_contracts[]` 对应 |
| `hypothesis` | 被结算的主张（指向某 `claim_id`） | 必填，引用 claim |
| `observable` | 客观观察量（外部、第三方可读，**非模型自评**） | 必填；禁"看模型怎么说" |
| `baseline` | 对照基线（无本系统/旧做法下的取值） | 必填 |
| `threshold_pass` | 判定"通过"的阈值 | 必填 |
| `threshold_fail` | 判定"失败"的阈值（与 pass 间留 ambiguous 带） | 必填；须与 pass 不重叠 |
| `sampling` | 取样规格：`{N条, 覆盖范围, 时间窗口}` | 必填 |
| `owner` | 负责取数/结算的人 | 必填，具名 |
| `due` | `resolve_by` 截止日 | 必填；事前钉死，**禁事后挪动** |
| `calibration_link` | 关联的 Calibration Scorecard 条目 id | 概率主张须填 |
| `action_if_pass` | 通过后的行动 | 必填 |
| `action_if_fail` | 失败后的行动（含回滚/止损） | 必填；不可逆行动须接 T12 撤销路径 |
| `action_if_ambiguous` | 落入模糊带时的行动（升采样/延期/降强度） | 必填 |

三件套硬性约束：`observable` + `threshold_pass/fail` + `due` 三者**齐备**是 Exit Ticket 条件④的通过条件；缺任一则该 next-step 不允许通过 Exit Ticket（§4）。

### 3.3 填好的样例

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

### 3.4 与 Hard Settlement Run 的关系（强度分级）

| 场景 | 结算形态 |
|---|---|
| 单一 next-step（L0–L2） | 绑**一个** Reality Contract；到期由 observable 对阈值判定 |
| 高赌注 L3/L4 **或** 版本升级/Layer 0 变更 | 升格为 **Hard Settlement Run**：预注册双轨对照（baseline vs Kernel，同人时预算），事前钉死四样（最终 next-step 决策；top-3 承重★主张；一个 Reality Contract；一个 `resolve_by` + **单一 primary endpoint**）。`primary endpoint` = 相同人时预算下 next-step 决策质量是否优于 baseline；到期只看四量（是否改行动、是否抓到 baseline 会漏的错、总人类分钟数、外行复核耗时） |

**硬性约束：** 没有 `observable` + 通过/失败阈值 + `due` 三者齐备的"下一步"，**不允许通过 Exit Ticket**。这一条直接拆掉"缸中之脑"——内部说得再漂亮，若没有一条通向外部现实的结算线，run 不放行。

- **降低的错误类别：** 缸中之脑（自洽但永不接现实）、无法证伪的"下一步"、把模型自评当作结果验证、阈值事后挪动。
- **外行如何检查：** 拿任一"下一步"，问三件事："要看哪个外部数字？多少算成功、多少算失败？哪天结算？"——若答不全或答案是"看模型怎么说"，这一步不该放行。

---

## 4. Exit Ticket：输出门禁（runtime 硬闸）

### 4.1 定性

Exit Ticket 是 **runtime hard gate（运行时硬闸）**，**不是** checklist 建议、不是"最佳实践提醒"。它在出决策**之前**自动执行；任一硬性条件不满足，`run invalid`，系统**拒绝输出决策**（输出"非决策 + 拒绝理由附注"，而非降质硬出）。这是对"外行可核查地板 Fail"的正面关闭：地板不是项目精神，而是一段会拦住输出的代码。

### 4.2 六条硬性条件表（条件 | 通过判定 | 不通过后果）

| # | 条件 | 通过判定 | 不通过后果 |
|---|---|---|---|
| ① | 所有承重★主张已列出，且各自降到 {外行可查叶子 / 专家可查问题 / 便宜证伪者} 之一 | 每个 `load=核心★` 的 claim 都带非空合法 `leaf_type` | `run invalid`（外行可核查地板 Fail），报 `FLOOR_FAIL` |
| ② | 无 `severity=blocking` 的未解决 type error | `type_errors` 中所有 `blocking` 项 `resolved=true` | `run invalid`，报 `BLOCKING_TYPE_ERROR` |
| ③ | 无伪证条件 / 伪精度 | 不存在：模型最优写成定理（T 系拦截）、同源证据当独立、随机运行做逐字回归 | `run invalid`，报 `FAKE_CERTAINTY` / `FALSE_INDEPENDENCE` / `FAKE_PRECISION` |
| ④ | 每个 next-step 绑 Reality Contract | 每个 next-step 关联的合约具备 `observable` + `threshold_pass/fail` + `due` | `run invalid`（缸中之脑闸），报 `NO_REALITY_CONTRACT` |
| ⑤ | 概率主张已进 Calibration Scorecard | 每个带概率 `p` 的主张有对应条目且含 `resolve_by` | `run invalid`，报 `UNCALIBRATED_PROBABILITY` |
| ⑥ | UCCA 已检（该问没问 / 不该给确定性却给了） | 已执行"是否漏问关键澄清、是否在不该确定处给了确定性"的检查 | `run invalid`，报 `UCCA_NOT_CHECKED` |

### 4.3 判定伪代码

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

### 4.4 invalid 时的输出形态

`invalid` 时系统输出形如：

```
[RUN INVALID] 拒绝出决策。原因：FLOOR_FAIL(c3：承重★主张"市场规模约X亿"仍停在判断级，未降到外行可查叶子)
```

并给出"要使其 valid 需补的最小动作"，而**不**给一个看似可用的决策。

- **降低的错误类别：** 不可核查决策硬出、blocking 错误被忽略、伪精度/伪独立、缸中之脑、概率主张悬空、该澄清未澄清（UCCA）。
- **外行如何检查：** 看 TraceIR 的 `exit_ticket_status`；若 `valid`，随机抽一条承重★主张验证条件①（有没有可查叶子）和条件④（这一步有没有绑 observable+阈值+due）。若两者任一缺失却显示 valid，门禁失效，应退回。

---

## 5. 降错 / 可检查 总览

| 机制 | 主要降低的错误类别 | 外行 30秒–5分钟检查动作 |
|---|---|---|
| TraceIR | 不可核查自证、审计件污染推理、敏感推断外泄、"看起来严谨" | 抽一条承重★主张，点其叶子指针，确认 30 秒能复核到一个事实而非说理 |
| Reproducibility Seal | 把不稳定当稳定、伪装确定性复现、把"复现输出"夸成"复现推理" | 看 `repro_class`；stochastic 则确认无"推理已复现"措辞、回归写的是分布带（≥9/10） |
| Reality Contract | 缸中之脑、无法证伪的下一步、模型自评冒充结果验证、阈值事后挪动 | 对任一下一步问"看哪个外部数字 / 多少算成败 / 哪天结算"，答不全即不放行 |
| Exit Ticket | 不可核查决策硬出、blocking 错误漏放、伪精度伪独立、概率悬空、UCCA 漏检 | 看 `exit_ticket_status`；valid 时抽查条件①与④是否真满足，否则退回 |

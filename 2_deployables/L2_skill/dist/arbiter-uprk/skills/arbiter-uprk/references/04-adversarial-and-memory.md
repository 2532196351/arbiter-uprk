# 04 · 对抗与记忆 — 深度参考

## 用途：执行「对抗审查 / 失败学习闭环」（Attack Budget Sheet 分配、三分离 pass、异构对抗包、RBR 登记、CaseBank 分区、Pre-/Post-mortem）时按需查阅。

> 本文件是操作级深度（规则表 / 字段表 / 枚举 / 阈值 / 伪代码），不是概览。概览见薄 SKILL.md。
> 数据流主轴：`攻击 → RBR → CaseBank（分区）→ regression → 退化即红灯`。
> 上游消费：第一部分 ProjectIR（IntentIR/EpistemicIR/ActionIR/GovernanceIR）+ 三轴标定（认识地位 / V0–V5 / 承重{核心★/辅助/装饰}）。
> 下游输出：第三部分 Exit Ticket（硬闸）、第五部分 Reliability Report、第六部分 Hard Settlement Run。
> 正面关闭的两条审计指控：问题③（单模型红队共享盲区）、归因脆（异质浅种子无法归因到机制）。

---

## 1 · Attack Budget Sheet（攻击预算表）

### 1.1 为什么需要预算
无预算红队必然走过场：攻击者挑最软的辅助/装饰主张刷战绩，承重核心★主张因"难啃"被绕过。Attack Budget Sheet 把火力按 **影响 × 不确定性 × 共因风险（common-cause）** 强制分配到每条承重★主张，并规定哪些必须动用**异构评判者**。

### 1.2 分配公式（向上取整，闸门优先）

```
allocated_budget = base(impact) × uncertainty_mult × common_cause_mult
```

| 因子 | 取值 → 乘数 |
|---|---|
| `base(impact)` | 决定性=3 · 重要=2 · 边际=1 |
| `uncertainty_mult`（由 V 等级反推） | V0–V1 → ×2.0 · V2 → ×1.5 · V3+ → ×1.0 |
| `common_cause_mult` | 高 → ×2.0 · 中 → ×1.5 · 低 → ×1.0 |

**强制换异构判据（OR 任一即 true）：**
- `impact = 决定性`
- `common_cause_risk = 高`

→ 则 `requires_heterogeneous = true`：强制换模型族或换人类法官，**不得用同源模型自检充数**。

`common_cause_risk` 度量「检方 / 辩方 / 原方案是否共享同一信息源、同一模型族、同一推理捷径」。**撞 T11（source_root 相同）即直接判高。** 共因越高，单模型对抗越可能集体失明，越必须外包给异构包或人类。

### 1.3 字段表（Attack Budget Sheet）

| 字段 | 含义 | 取值 / 约束 |
|---|---|---|
| `claim_id` | 承重★主张唯一号 | 关联 EpistemicIR 条目 |
| `impact` | 主张被击破对 next-step 决策的影响 | 决定性 / 重要 / 边际 |
| `uncertainty` | 当前验证等级反推的不确定度 | 由 V0–V5 映射 |
| `common_cause_risk` | 检 / 辩 / 原方案的源与模型共享度 | 高 / 中 / 低；触发 T11 即判高 |
| `allocated_budget` | 分配的攻击额度 | 攻击次数 + 时长上限 |
| `requires_heterogeneous` | 是否强制异构评判者 / 人类 | bool；决定性或高共因 → true |
| `attacker` | 指派的检方 | 模型族 / 人类 ID |
| `attack_type` | 攻击向量 | 见 §1.4 向量库 |
| `verdict` | 裁定结果 | 击破 / 未击破 / 部分；回填 RBR |

### 1.4 攻击向量库（attack_type ↔ 撞哪条 TypeChecker）

| attack_type | 撞 | 说明 |
|---|---|---|
| 同源证据穿刺 | T11 source_root | 戳穿"两证据实为同根冒充多源交叉" |
| 时效穿刺 | T7 过期降级 | 戳穿过期证据未降级/冻结 |
| 外部事实缺位 | T4（核心★须 ≥V3） | 核心★缺一手外部事实即击破 |
| 推测承重 | T3（禁止推测承重） | 承重主张其实是推测 |
| 不可逆无回滚 | T12 | 不可逆行动未绑撤销/回滚/kill |
| 归因偷换 | —（class=A） | component 实际未生效却记功 |
| 基率忽视 | — | 无视基率/外部视角 |
| 样本异质性伪装 | —（归因脆） | 5 个浅种子冒充鲁棒 |

### 1.5 分配样例

| claim_id | impact | uncertainty | common_cause_risk | allocated_budget | requires_heterogeneous | attacker | attack_type |
|---|---|---|---|---|---|---|---|
| C-001 供应商A交期可达 | 决定性 | V1 | 高(同一报价单) | 6 次 / 40 min | true | 异构包→人类法官 | 同源证据穿刺 / 外部事实缺位 |
| C-002 方案吞吐≥基线 | 重要 | V2 | 中 | 3 次 / 20 min | false | 异构包(换模型族) | 归因偷换 / 样本异质性伪装 |
| C-003 法规允许该用途 | 决定性 | V0 | 高 | 6 次 / 40 min | true | 人类领域专家(T10) | 外部事实缺位 / 推测承重 |

> 验算：C-001 = 3 × 2.0 × 2.0 = 12 → 封顶/规整为 6 次 + 40 min；决定性∧高共因 → heterogeneous=true。

### 1.6 降错 / 外行可检查

> **降错：** 单模型检/辩共享盲区导致的"对抗表演"；红队避重就轻只打软目标；高赌注主张靠同源自检冒充已验证。
> **外行检查：** 打开 Attack Budget Sheet，对每条 `impact=决定性` 的行问两句——①"这条找了不一样的 AI 或真人来攻吗？"（`requires_heterogeneous=true` 且 `attacker` 非原模型）②"攻的结果写进 Reliability Report 了吗？" 任一为否，当场退回。

---

## 2 · 三分离 pass + 异构对抗包

### 2.1 三分离 pass（防自证、防表演）

三角色**物理分离**是关闭问题③的第一道闸：检方拿不到记功捷径，就无法靠击破软目标交差。

| 角色 | 唯一奖励 | 禁止 |
|---|---|---|
| 检方 Prosecution | 仅当击破某条**承重★**主张才计分；击破辅助/装饰**零分** | 不得提替代方案、不得辩护 |
| 辩方 Defense | 逐条回应检方：补证据升 V 等级 / 承认降级 / 缩小主张承重 | 不得无视、不得反向攻击检方 |
| 法官 Judge | 仅裁定"该承重主张是否仍站得住"，输出 `verdict` 并回填 RBR | 不得自己造证据、不得改写主张 |

**辩方三种合法回应（穷举）：**① 补证据 → 升 V；② 承认 → 降 V/降承重；③ 缩小主张范围（Scope）使其在现证据下成立。

### 2.2 异构对抗包（Heterogeneous Attack Pack）— 关闭共享盲区的核心机制

系统吐出一个**自足、可粘贴**的纯文本包（Layer 0 真理之源），委托人原样粘贴到**另一个模型族**或交给人类专家独立攻击，结果回灌为 RBR。因攻击者不共享原模型训练分布与上下文记忆，命中的是单模型自检照不到的盲区。

**固定结构（按序，缺一不可）：**

| # | 段 | 内容 |
|---|---|---|
| 1 | 方案摘要 | 待审方案的最小自足描述 |
| 2 | 承重★主张清单 | 全部待攻击 claim_id 列表 |
| 3 | 每条主张的当前 V 等级 + 证据指针 | claim → V0–V5 + evidence 引用 |
| 4 | 闸门通过标准 | 该 run 的 Exit Ticket 放行条件 |
| 5 | 明确指令 | "你的任务是击破它，不要帮它辩护" |

### 2.3 与 Reliability Report 联动（第五部分）

- 凡 `requires_heterogeneous=true` 的主张，其**异构攻击命中率 / 击破率 / 人类法官分歧度**必须作为字段写入 Reliability Report。
- 若某主张从未经异构攻击就被标 **V3+** → Reliability Report 直接标注 **"未异构验证"红旗** → Exit Ticket **不予放行**。

### 2.4 降错 / 外行可检查

> **降错：** 检方避重就轻只打软目标；高赌注主张未经独立异构攻击即冒充已验证。
> **外行检查：** 看检方记分规则——是否"仅击破承重★才计分"；再看 V3+ 主张是否都有异构攻击记录。

---

## 3 · CaseBank & RBR（把推理失败当可修复的 bug）

每一次幻觉 / 同源证据误判 / 承重错配 → 登记成 RBR（Reasoning Bug Report）→ 落进 CaseBank 相应分区 → 生成可重放回归测试。**退化（regression）即红灯**：曾被修掉的 bug 复发，回归套件立刻报警。

### 3.1 RBR 字段表（Reasoning Bug Report）

| 字段 | 含义 |
|---|---|
| `bug_id` | 唯一号 |
| `class` | 缺陷类别（见 §3.2 枚举） |
| `symptom` | 外显症状（一句话） |
| `impact_if_unfixed` | 不修的后果（绑承重等级） |
| `reproduction_input` | 可重放最小输入（原始 prompt / IR 切片） |
| `expected_invariant` | 应恒成立的不变式（如"两证据 source_root 不同才算独立"） |
| `actual_behavior` | 实际发生了什么 |
| `root_cause` | 根因（系统缺陷 vs 个体误用，见 §5） |
| `fix_candidate` | 修复方案（改 TypeChecker 规则 / 加闸门 / 补证据要求） |
| `regression_test` | 对应回归测试 ID（写入 regression 分区） |
| `owner` | 责任人 |
| `status` | open / fixed / regressed / wontfix |

### 3.2 `class` 枚举

| 码 | 类别 | 含义 |
|---|---|---|
| E | Evidence | 证据缺陷（同源误判、缺一手来源） |
| A | Attribution | 归因缺陷（功劳归错、component 未生效记功） |
| T | Temporal | 时效缺陷（过期未降级） |
| S | Scope | 范围越界（主张超出证据覆盖） |
| G | Governance | 治理绕过（跳闸门 / 跳 Exit Ticket） |
| H | Hallucination | 幻觉 |

### 3.3 `status` 状态机

```
open ──fix 落地──▶ fixed ──同类输入复现──▶ regressed
  │                                            │
  │ 决定不修 / 待消融                           └──重修──▶ fixed
  └──▶ wontfix（含 wontfix-until-ablated，见 §4.3）
```

### 3.4 真实风格样例（RBR-0421）

| 字段 | 内容 |
|---|---|
| `bug_id` | RBR-0421 |
| `class` | E（Evidence） |
| `symptom` | 两个性能数字被当作"两个独立来源相互印证" |
| `impact_if_unfixed` | 决定性★主张 C-002 误升至 V2，实际仍 V1；next-step 决策建在虚假交叉验证上 |
| `reproduction_input` | EpistemicIR 切片：evidence#7 与 evidence#9 |
| `expected_invariant` | T11：source_root 相同即报警，不得计为多源交叉 |
| `actual_behavior` | 两数字均来自同一 benchmark 报告（同一 source_root），却被记为 V2 多源交叉 |
| `root_cause` | 系统缺陷——T11 未在 V 等级升级路径上前置触发 |
| `fix_candidate` | 升 V2 前强制跑 T11；source_root 相同则封顶 V1 并要求外部一手来源 |
| `regression_test` | REG-0421：喂入同源双数字，断言系统报 T11 且 V 等级不超过 V1 |
| `owner` | EpistemicIR 维护者 |
| `status` | fixed |

### 3.5 降错 / 外行可检查

> **降错：** 已修复的推理 bug 悄悄复发（退化）。
> **外行检查：** 在 regression 分区随机抽一条，确认它有 `expected_invariant` 与可重放的 `reproduction_input`。

---

## 4 · CaseBank 分区

### 4.1 分区与准入规则

| split | 用途 | 准入规则 |
|---|---|---|
| `dev` | 日常调参 / 探索 | 随时增删，**不进结算** |
| `regression` | 防退化的回归套件 | 仅收"已修复 + 有不变式断言"的 RBR |
| `adversarial` | 异构攻击产出的击破案例 | 来自 §2 异构包的 `verdict=击破` |
| `holdout` | 评估时不可见的留出集 | 锁定，**禁止用于调参**，防 Goodhart |
| `graveyard` | 已退役的主张 / 方案（Sunset/Graveyard 联动） | `has_outcome=true` 且被现实证伪 |

**分区不变量：**
- `regression` 准入 = `status∈{fixed}` ∧ `expected_invariant≠∅`。
- `holdout` 一旦用于调参即污染，须重新留出；它是 Goodhart 的对照地板。
- `adversarial` 的来源必须可追溯到具体异构 attacker（非原模型）。

### 4.2 CaseBank index 字段表

| 字段 | 含义 | 取值 |
|---|---|---|
| `case_id` | 案例唯一号 | — |
| `family` | 任务家族（同类归并的关键） | 如"交期可达性"、"吞吐达标性" |
| `stakes` | 赌注 | 高 / 中 / 低 |
| `split` | 所属分区 | dev / regression / adversarial / holdout / graveyard |
| `has_outcome` | 是否已有现实结算 | bool |
| `repro_class` | 可复现等级 | 确定可重放 / 参数化可重放 / 仅记录 |

### 4.3 关闭"归因脆"：regression 分区硬规则

审计指出"5 个异质浅种子"既覆盖不全、又无法把成功归因到机制——**异质性掩盖了归因**。故 regression 分区**禁止以"种子数量 / 异质度"作为鲁棒性证据**，改强制两项：

**① 同类任务重复（within-family repetition）**
每个 `family` 必须积累 **≥N** 个同类案例，统计该机制在**同质任务**上的稳定表现，而非靠跨域异质种子各打一枪。同类重复才能区分"真稳健"与"碰巧没翻车"。

**② Ablation / matched comparison（component on/off）**
对每条"某机制有效"的主张，跑组件开 / 关的**配对对照**，记录三项可计量增量：

| 增量字段 | 含义 |
|---|---|
| `decision_changed` | 决策是否因该机制改变 |
| `errors_caught` | 该机制多抓到几个错 |
| `human_time` | 外行核查耗时增 / 减 |

判据：仅当 on/off 之间这三项出现**可归因差异**，才允许声称该机制"有效"；否则记 RBR `class=A`，`status=wontfix-until-ablated`。

### 4.4 降错 / 外行可检查

> **降错：** 以"试了好几个不同案例都没事"冒充鲁棒；把机制的功劳归错（实际是别的因素在起作用）。
> **外行检查：** 在 regression 分区随便挑一条"某功能有效"的主张，问"关掉它再跑一遍，决策变了吗？多抓到错了吗？"（看 `decision_changed`/`errors_caught`）；再问"同一类任务你重复测了几次？"（看 `family` 下 case 数）。只给"我们试了 5 个不同领域"的，不算数。

---

## 5 · Pre-mortem 与无责 Post-mortem

对抗（§1–4）打"现在站不站得住"，记忆存"过去栽过哪"。Pre-/Post-mortem 补时间轴两端：行动**前**预演死法，行动**后**无责复盘。二者都不产出情绪或追责，只产出可检查信号、RBR 与回归测试，并通过 Reality Contract 的 `due/resolve_by` 闭环。

### 5.1 Pre-mortem（行动前）— 预设失败、倒推死因

触发：执行任一**不可逆或高赌注 ActionIR（L3/L4）**前强制做。思想实验："**假设半年后（resolve_by）此决策已被现实判定失败，请倒推最可能的死因。**"

| 字段 | 内容 |
|---|---|
| `decision_id` | 关联 ActionIR / Reality Contract |
| `assumed_failure` | "半年后此决策失败"的具体形态 |
| `most_likely_cause` | 倒推的最可能死因（按概率排序，取 top-3） |
| `leading_signal` | 该死因发作前可被外行观测到的前置信号 |
| `watch_action` | 监测动作 + 频率（谁、看什么、多久看一次） |
| `kill_trigger` | 触发即回滚 / 止损的阈值（绑 T12 撤销/回滚/kill） |

### 5.2 无责 Post-mortem（行动后）— blameless 归因

触发：Reality Contract 到期结算后，无论成败都做；**fail 必做**。核心 blameless：**区分系统缺陷 vs 个体误用**——若同一情境下任何理性执行者都会犯同样的错，则归因为**系统缺陷**（修 TypeChecker / 加闸门 / 改 IR 模板），而非追责个体。产出固定为 RBR + 回归测试。

| 字段 | 内容 |
|---|---|
| `contract_id` | 结算的 Reality Contract |
| `primary_endpoint_result` | 单一 primary endpoint 的实测结果（达成 / 未达成） |
| `what_happened` | 时间线（事实，无评价） |
| `system_vs_individual` | 归因二分：系统缺陷 / 个体误用 / 两者 |
| `fix` | 系统侧修复（落 TypeChecker / 闸门 / 模板） |
| `rbr_emitted` | 生成的 RBR id（fail 必有） |
| `regression_added` | 写入 regression 分区的测试 id |

### 5.3 与 Reality Contract 的闭环链

```
Reality Contract 设 due/resolve_by + 单一 primary endpoint
  → Pre-mortem 在签约时预埋 leading_signal 与 kill_trigger
  → 到期结算看四量
  → 若 primary endpoint = fail
  → 触发无责 Post-mortem
  → 产出 RBR（区分系统/个体）
  → 写入 regression 分区 + 补不变式断言
  → 下次同类决策被回归套件拦在重犯之前
```

把"一次失败"强制转化为"一条永久免疫"。与第六部分 Hard Settlement Run 的预注册、双轨对照**共用同一 endpoint 与 resolve_by**，确保对抗与结算钉在同一根外部现实门槛上。

### 5.4 降错 / 外行可检查

> **降错：** 高赌注决策无止损预案、死到临头才发现；复盘沦为追责导致根因被掩盖、系统缺陷反复重犯；失败经验不沉淀、同类坑反复踩。
> **外行检查：** 行动前问"如果这事半年后黄了，最可能怎么黄？黄之前我能先看到什么信号、到什么数喊停？"（看 `leading_signal` 与 `kill_trigger` 是否填实）；失败后问"这是制度问题还是某个人手滑？改了哪条规则保证下次不犯？回归测试加了吗？"（看 `system_vs_individual` 与 `regression_added`）。

---

## 6 · 本部分 降错 / 可检查 总览

| 机制 | 降低的错误类别 | 外行 30 秒–5 分钟检查动作 |
|---|---|---|
| 4.1 Attack Budget Sheet + 异构包 | 单模型检/辩共享盲区、对抗表演、高赌注靠同源自检冒充已验证 | 对每条"决定性"主张，问"换了别的 AI 或真人攻吗？结果进 Reliability Report 了吗？" |
| 4.1 三分离 pass | 检方避重就轻只打软目标 | 看检方记分规则——是否仅击破承重★才计分 |
| 4.2 RBR + 回归 | 已修复的推理 bug 退化复发 | 在 regression 分区随机抽一条，确认有 `expected_invariant` 与可重放输入 |
| 4.2 同类重复 + ablation | 以异质种子冒充鲁棒、归因脆（功劳归错） | 问"关掉该机制决策变了吗？同类任务重复测了几次？" |
| 4.3 Pre-mortem | 高赌注无止损、死到临头才发现 | 问"半年后失败会怎样？什么信号先出现？到什么数喊停？" |
| 4.3 无责 Post-mortem | 追责掩盖根因、系统缺陷反复重犯 | 问"是制度问题还是个人手滑？改了哪条规则？回归测试加了吗？" |

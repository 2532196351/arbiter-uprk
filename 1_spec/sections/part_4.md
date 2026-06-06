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

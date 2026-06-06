# ARBITER-UPRK 自我迭代成果 · v1.0.1（减法导向自审）

> 日期：2026-06-06　|　对象：v1.0 规格 + L1/L2/L3 + L4 MCP(7 工具) + runpack(32 文件)
> 约束：HSR = 0（一次真实外部结算都没跑过）。本轮自身是**封闭轮**。
> 纪律：本轮产出必须是减法或持平，**不得净增任何机制**。所有判断已 Read 真实文件核对，指到具体文件/小节。
> 封顶：按 `closure_check.md` 规则表（L25：closed → 强制降 inconclusive），本轮 verdict = **inconclusive**。

---

## 0. 一句话 BLUF

v1.0 的 V 级纪律整体诚实（HSR=0、外部结算=0 处处落实），但有三处必须立即收紧的硬伤：(1) `closure_check` 的"接地"在代码里退化成"`resolved_on` 字段非空字符串"——`changed_decision` 从未被读（core.py:638-642），整条反缸中之脑红线的唯一机检点最薄；(2) 同一封闭轮的 verdict 在三处给出三个互斥上限（inconclusive / conditional-improvement）；(3) 控制面板 `calibration_debt=0🟢` 与底层 scorecard 唯一一条已过期未结算行直接矛盾。正确动作不是删测量层，而是**跑 HSR-0001 让它们第一次有真实对象可消费**，同时砍掉文档层的示范冗余与少数胜利语气式 overclaim。

---

## 1. 去重后的核心发现表

五个镜头去重后归并为 14 条。分组：**ground（接地/钉死现状）· tighten（收紧）· consolidate（合并）· cut（砍/Sunset 候选）**。severity：blocking > major > minor。

### 1.1 GROUND —— 把现状钉死，不加机制（指向"去跑 HSR"而非"补文件"）

| # | severity | 发现（去重后） | 文件位置 | 降错 / 外行可检查 |
|---|---|---|---|---|
| G1 | blocking | runpack 数据层 0 行真实记录：claims/evidence/cost/cases-index 全是表头(各 1 行)，5 个 CaseBank 分区只有 `.gitkeep`，graveyard 空。这是"缸中之脑"在文件系统层的物证——所有能接现实的槽位都搭好了，每个数据槽都空。 | `runpack/claims/claim_store.csv`、`evidence/evidence_store.csv`、`cost/process_cost.csv`、`cases/index.csv`(均 1 行)；`cases/{dev,regression,adversarial,holdout,graveyard}/.gitkeep` | 按 A.3 抽查法"随机抽一条已过 due 的 Reality Contract"——根本抽不到真实合约（`contracts/reality_contracts.md` 仅 1 条标"示例，填写后删除"的占位）。空槽不构成"系统在运转"的任何证据，对外封顶 V2。 |
| G2 | major | 加 `closure_check` 的这一轮（v1.0→v1.0.1）自身是封闭轮，存在"用未接地工具论证未接地"的自指：HSR=0 时新增的测量层按 §5.5 本应封顶 inconclusive 且进 Sunset 候选，但 `closure_check` 把自己排除在"每轮重新见证"之外，且 `decision_diffs.md` 无 v1.0→v1.0.1 条目，这一轮逃过了自己的账。 | `closure_check.md` L1、L13、L18；对照 `decision_diffs.md`(无该轮条目) | 非逻辑矛盾（spec 诚实承认 V≤2），但它是递归最尖锐处。不加机制——记此项是为把"新增工具也要被一次 HSR 见证"钉死。 |
| G3 | major | §5.5 测量学封顶规则（N≤2 版内无 HSR 即自动 Sunset）**没有任何执行体**，纯口号：唯一相关可执行物 `sunset_scan` 只读 `process_cost.csv` 三列，对"版本数/是否测量层/是否被 HSR 验证"一无所知；`process_cost.csv` 空表，故恒返回空候选；`ledger.md` 仅一条示例(EQV-6)。HSR=0 下 5.1–5.4 四个测量层本应全是待 Sunset 对象，系统里却无一处列为候选。 | 规格 §5.5(L1089-1091)；`core.py` sunset_scan(L561 起)；`cost/process_cost.csv`(空)；`sunset/ledger.md`(仅示例) | 按 §0.5 这正是"装饰"的定义。不补机制——只需承认：这条最关键的反漂移闸目前没有代码或数据在执行。 |
| G4 | major | Sunset 在 HSR=0 时尚未移过任何组件入墓，`sunset_candidates=0🟢` 是**空账绿灯**（"没扫过任何真实 process_cost"得到的 0，不是"扫过且无候选"）。A.7 已自承"下一轮必须真移一个组件入 graveyard"。 | `sunset/ledger.md`(仅 EQV-6 示例)；`control_panel.md` L10；规格 §A.7(L1385) | 0🟢 不是健康，是未启动。Sunset 不该再加机制，该被真正运行一次。 |
| G5 | minor | `closure_check.md`"## 两条承重结论"标注开头为 V1/非定理（做得对），但小节名用"结论"且措辞为定理腔（"封闭性是 execution 的性质…不存在证明本项目永久非封闭的定理"），易被读成已确立事实。 | `closure_check.md` 开头(L5) vs 小节标题(L15-18) | 低度风险。建议小节标题或句首加"（模型内推论，V1）"，与开头一致。 |
| G6 | minor | 随机回归阈值 0.9K 在多处样例/检查法被当既定合格线（§3.2 L609-610/L616、§3.4、§A.8 L1398），却在 §A.7 自承"拍脑袋、按赌注分层实测后再定"——内部口径不一。 | 规格 §3.2/§3.4/§A.8 vs §A.7(L1382) | 非致命（§A.7 诚实登记是优点）。建议在 §3.2 首次出现 0.9 处显式标"默认值，未经实测，见 §A.7"。 |

### 1.2 TIGHTEN —— 收紧既有机制/措辞（零新增）

| # | severity | 发现（去重后） | 文件位置 | 降错 / 外行可检查 |
|---|---|---|---|---|
| T1 | blocking | **【单条最重要】** `closure_check` 的"接地"只验 `resolved_on` 字段非空，**完全不读 `changed_decision`**（代码里仅出现在 docstring，逻辑从未引用），也不校验对应 HSR 是否真存在/SETTLED/预注册早于开跑。任意 `{id:'x', resolved_on:'2026-05-01'}` 一行即可把封闭轮洗成 grounded、解锁 improvement。这是整条反缸中之脑红线的**唯一机检点，却最薄**——所谓"外部锚"被还原成谁都能填的字符串。 | `core.py` closure_check 主体(L637-642)；`changed_decision` 仅 L615 docstring；spec `closure_check.md` 把 witness 定义为"真 resolve 且改变真实行动的 HSR"(L18) | 收紧为：grounded 必须 `resolved_on` 非空 **且** `changed_decision==True`，且该 settlement 须可回指一条 SETTLED、预注册早于开跑的 HSR。外行检查口"哪条、哪天 resolve、改了哪个决策"才有独立可核验对象。 |
| T2 | blocking | 同一封闭轮 verdict 三处互斥（详见 §1 矛盾族，与下表 C 区合并陈述）—— closure_check.md 规则表 closed→inconclusive(L25)，同文件工作实例 closed→conditional-improvement(L31)，主文档 §A.5 实判 conditional-improvement(L1351)。HSR 红线执行力压在"封闭轮 verdict 不得高于 X"，而 X 在摇摆。 | `closure_check.md` L25 vs L31；规格 §A.5(L1351) vs §0.3②/§6.3-2/§A.6(L51/L1189/L1370) | 钉死单一阈值 = **inconclusive**（§A.5/工作实例的 conditional-improvement 一律下调），不需新机制。外行用 L38 检查法查 §A.5 会直接判违规。 |
| T3 | major | `closure_check` 是无强制接线的 advisory 工具：纯函数、6/7 工具之一，靠调用方自愿传 `decision_diff`。没有任何东西强制"记 verdict 前先跑它并采纳 capped_verdict"。`decision_diffs.md` 的 `closure: closed` 是**人手抄**的散文结论，文件里无任何 closure_check() 调用记录/输入 JSON/返回快照。 | `server.py`(128-151)；`core.py`(604)；`decision_diffs.md`(L16-19 手写) vs `closure_check.md` L20"由 MCP 工具机检"宣称 | "机检"成 overclaim：当前所有 closure 结论可信度=作者自律，与 v0.5 被判"治理退化为礼仪层"同形态。收紧：记账动作前强制接线，否则 README/面板不得宣称"机检"。 |
| T4 | major | §3.2 回归断言把 **T11 标成"不可逆行动绑回滚"**，与全局术语表互换——§0.6(L124)/§2.2(L414-415) 钉死 T11=证据同源报警、T12=不可逆绑回滚。规则号与规则名错配，违反单一真理来源。 | 规格 §3.2 L610 vs §0.6(L124)、§2.2(L414-415) | 该样例 c1 是退货率主张、绑 rc-44 回滚，语义指向不可逆/回滚 → 应改回 **T12**。外行按 §2.2 验证会发现同一编号指两件事。 |
| T5 | major | §0.3"缸中之脑如何被关闭"用**完成体**把架构能力说成已兑现现实（标题"已被关闭"、列名"关闭机制"、§3"正面关闭审计问题①"）。但按本项目 closure_check（封闭性是 execution 非 architecture 的性质）与 V2 自封顶，这些机制只是"被设计为能关闭"（V1），未经任何 HSR 证明真关上。 | 规格 §0.3 标题/表头/各行；§3 引言 | 越过 V2。改为"针对…的设计性回应／拟关闭机制"。这是文件自己警告的"架构能接地≠这一轮真接地"。 |
| T6 | major | §3.3 副标题"缸中之脑的解药"把设计意图当已验证疗效；§4.3"把一次失败强制转化为一条永久免疫"是越级全称断言（V0：回归套件一次都没真拦下复发，`cases/regression` 仅 `.gitkeep`）。 | 规格 §3.3 标题；§4.3(L911)；对照 `cases/regression/`(空) | "解药/永久免疫"是 V4 实测疗效的措辞，实为 V0–V1 设计假设。改为"针对缸中之脑的接口／拟解药"、"转化为可复用回归断言，降低同型 bug 复发概率"。 |
| T7 | minor | §0.2 BLUF/settlement README"**唯一**对抗缸中之脑的终止符"是排他性全称断言：HSR=0 时连 HSR 自身能否终止缸中之脑都未被一次结算验证，更无从断言"唯一"。 | 规格 §0.2 红线行；`settlement/.../README.md` L3 | 软化为"反缸中之脑的最高红线／主要终止符"，去"唯一"或显式标为设计判断。 |
| T8 | minor | MCP README 自评 `closure_check`"属正当增补而非膨胀"——按 §5.5"增补还是膨胀只能由外部结算判定"，HSR=0 时这是 §5.5 要防的"凭内部读数续命"。 | `mcp/.../README.md` L29、L6"有界、不膨胀" | 改为"设计意图为有界、不膨胀；是否真不膨胀须由首次 HSR 结算判定"。 |
| T9 | minor | `calibration_scan` 的 debt 口径软：debt 用"非空即有结果"(`has_outcome`)、Brier 用"可解析为 0/1 才算"，两套"有没有结果"定义不一致。scorecard 那条 `outcome=pending`（非空串）会被算进 debt、却算不进 settled_brier。 | `core.py`(314-319) debt 逻辑 vs (324-329) Brier 解析 | 反赖账信号 `calibration_debt` 既可能虚高（pending 当 outcome）也可能与面板对不上。收紧：debt 与 Brier 统一"有结果"的判定为可解析 0/1。 |

### 1.3 CONSOLIDATE —— 合并重复定义/示范（删副本，留单一真理来源）

| # | severity | 发现（去重后） | 文件位置 | 降错 / 外行可检查 |
|---|---|---|---|---|
| Co1 | minor | primary endpoint 全文定义逐字重复至少 5 处。改一次口径要改 5 处，是漂移温床，与反膨胀纪律相悖。 | 规格 §0.3⑥(L55)、§3.3(L665)、§5.5(L1091)、§6.3-3(L1190)、§A.6(L1369)；§0.6(L120) 已列名未给正文 | 把唯一定义钉在 §0.6，其余 5 处改为引用。 |
| Co2 | minor | L4 兜底栏在 §0.6 写"禁止降级"、§1.3 写"无可省"，同义两套措辞；L4 定义在 §0.6/§1.3/§0.4#1 多处重复展开，任一处漏改即漂移。 | 规格 §0.6 L98 vs §1.3 L265、分诊矩阵 L250-255 | 把 L0–L4 的强制/可省/兜底只在 §0.6 钉死一次，§1.3 与矩阵改为引用。 |
| Co3 | minor | 同一份 Reality Contract 填法在三处示范（`contracts/reality_contracts.md` 内嵌占位行 + `templates/reality_contract.md` + `HSR-EXAMPLE.yaml` 的 reality_contract 段）；Exit Ticket 既有 template 又有 §3.4 伪代码。32 文件比常引用的 26 多 6，"文档完备性冒充系统成熟度"。 | runpack 全树(实测 32 文件)；`templates/*` + `HSR-EXAMPLE.yaml` + `reality_contracts.md` 占位行 | 每类资产只保留一处权威示范（模板），删内嵌占位与 EXAMPLE 重复段，避免外行误以为已有多份真实记录。 |
| Co4 | minor | 二级仪表三件套（反膨胀净增量/Reliability Report/Decision Diff）在 HSR=0 时全空，控制面板却已为其设常驻三行：反膨胀净增量是 `<填>`、reliability 仅 template、decision_diffs 仅 1 条。 | `control_panel.md` 二级仪表段(L15-17)；`reliability/`(仅 template) | 不新增任何东西，只承认：HSR-0001 结算前这些栏位不产出可信读数，面板不应用其绿灯参与健康判断。 |

### 1.4 CUT —— 实际建议的减法（见 §3 详述，此处仅登记）

本轮**不建议物理删除任何机制/工具/字段**（删除是不可逆动作，按 T12/§6.3 须有回滚路径，且无 HSR 数据支撑删除依据）。但登记两类减法：**(a) 文档示范副本的合并删除**（Co3，立即可做、无损拦错能力）；**(b) 测量层 Sunset 候选的"挂起"标记**（非删除，见 §3）。详见 §3。

### 1.5 矛盾族（跨镜头去重后的单一记账）

最承重的一击是**封闭轮 verdict 的三处自相矛盾**（T2），它直接动摇 HSR 红线赖以执行的那条阈值。其余已并入上表（T4 编号-名称错配；Co1/Co2 重复定义）。经核实**不**构成矛盾、不应去改的一条：`封闭/closed` 在 `closure_check`（closed=贬义）与主文档 §6.2"封闭环"（closed=贬义）用法一致，方向统一——记此核验结论，避免下游误当矛盾去"修"反引入不一致（保持 keep）。

---

## 2. v1.0 → v1.1 SystemDecisionDiff

> 本轮（自审 v1.0.1）无任何新外部结算，HSR 仍 = 0，故为**封闭轮**。

```
SystemDecisionDiff // ARBITER-UPRK v1.0(规格定稿) -> v1.1(自审收紧候选)
frame_diff:    无重构。边界不变（通用项目推理内核，降错且可检查）。
               本轮是减法导向自审，未扩张适用范围。
claim_diff:    承重★主张集合 0 净增。新增 0 条机制级主张；
               识别出既有承重主张的若干 overclaim（完成体/排他性全称），
               动作是"降级语气至设计意图/V1"，不是新增主张。
evidence_diff: 外部现实结算 = 0（HSR 尚未跑）。本轮证据全部来自对真实文件的 Read 核对
               （core.py / decision_diffs.md / control_panel.md / scorecard.csv / runpack 全树），
               属内部一致性核验（V1），无任何 external 节点。
action_diff:   不改任何真实 next-step 决策。提议的全部动作为：
               收紧 closure_check 实现(读 changed_decision)、钉死单一 verdict 阈值、
               修 T11/T12 编号、合并重复定义、降 overclaim 语气、把测量层挂为 Sunset 候选。
               以上均为收紧/合并，net 机制数 ≤ 0。
attack_diff:   红队矛头转向 v1.0 自己（5 镜头对抗自审）。对同一封闭性不变量的存活率：
               识别出唯一机检点 closure_check 可被一个日期字符串伪造（存活→应判失守）。
cost_diff:     一份自审报告（注意力成本真实存在）。无新增 runtime 行数、无新增强制字段。
closure:       closed —— evidence_diff 外部结算 = 0，本轮未接地（HSR 仍 = 0）。
               本轮自身即 closure_check 定义的封闭轮。
verdict:       inconclusive —— 按 closure_check.md 规则表(L25) closed 强制降为 inconclusive。
               绝不可写 improvement / conditional-improvement：本轮无任何外部见证，
               连"兑现了删除承诺"都谈不上（本轮尚未真删任何东西、未真移组件入墓）。
```

| 字段 | v1.0 → v1.1 diff |
|---|---|
| frame | 不变（未扩张） |
| claim | 净增 0；既有承重主张的 overclaim 降级为设计意图/V1 |
| evidence | external 结算 = 0；本轮证据 = 对真实文件的内部核验（V1） |
| action | 不改真实 next-step；全部动作为收紧/合并/降语气 |
| attack | 唯一机检点 closure_check 被证可由字符串伪造（应判失守） |
| cost | 一份报告；runtime 行数/强制字段净增 0 |
| **closure** | **closed** |
| **verdict** | **inconclusive**（封顶强制；禁记 improvement） |

---

## 3. Sunset / 减法清单（本轮实际建议砍/合并；不得净增机制）

> 原则：删除是不可逆动作（T12/§6.3），无 HSR 数据不得删机制。故本轮的"砍"分两档：
> **A 档 = 立即合并删除的文档副本**（无损拦错能力，可现在做）；
> **B 档 = 测量层"Sunset 候选"挂起标记**（非删除，等 HSR-0001 给真实对象，到期未被验证再落 off-run）。

### A 档：立即合并（文档示范冗余，删副本不删机制）

| 项 | 依据 | 动作 | 复活条件思路 |
|---|---|---|---|
| Reality Contract 三处示范副本 | Co3：`reality_contracts.md` 占位行 + `templates/reality_contract.md` + `HSR-EXAMPLE.yaml` 段，三份并存只增体量不增拦错 | 只留 `templates/reality_contract.md` 一处权威模板；删 `reality_contracts.md` 内嵌占位行与 EXAMPLE 重复段 | 出现 ≥2 份**真实**已结算合约时，权威示范自然由真实记录承担，无需复活占位 |
| primary endpoint 5 处逐字定义 | Co1：漂移温床 | 唯一定义钉 §0.6，其余 5 处改引用 | 若 endpoint 措辞经一次 HSR 校准后需改，只在 §0.6 改一处 |
| L4 兜底/可省双套措辞 | Co2 | L0–L4 强制项只在 §0.6 钉死一次，§1.3/矩阵引用 | — |

### B 档：测量层 Sunset 候选（挂起，不删；HSR-0001 是它们的复活/续命窗口）

按 §5.5 测量学封顶：任何测量层若未被一次 HSR 证明改了行动/抓了错，进 Sunset 候选。当下 HSR=0、errors_caught 必然=0，故下列在**当前**全部满足"重流程·零拦错·未改决策"。**正确动作不是删，是跑 HSR-0001 让它们第一次有真实对象可消费。**

| 候选组件 | 依据（当前为何是候选） | 挂起标记 | 复活/续命条件 |
|---|---|---|---|
| `calibration_scan`（L4 工具） | G1/G3：扫 `scorecard.csv` 仅 1 条占位 pending；无真实评分对象 | sunset_candidate(pending-HSR) | HSR-0001 后 scorecard 有 ≥1 条真实已结算预测，且该工具的 debt/Brier 真改过一次决策 |
| `reliability`（L4 工具） | 需异构×2+人类×1 评分，runpack 0 条评分 | sunset_candidate(pending-HSR) | 出现真实多评判者评分且 α/AC1 真触发过一次 rubric 收紧 |
| `sunset_scan`（L4 工具） | G3：扫 `process_cost.csv`（空表头），恒返回空候选 | sunset_candidate(pending-HSR) | `process_cost.csv` 有真实行且该工具真命中过一个 delete_candidate |
| `closure_check`（L4 工具） | G2/T1/T3：需 external_settlements，HSR=0 故恒 closed/inconclusive；且唯一机检点可被字符串伪造 | sunset_candidate(pending-HSR)，**并先做 T1 收紧** | 修 T1（读 changed_decision）后，被一次真实 HSR 见证改过一次 verdict |
| TraceIR 可复现性印章字段组（`repro_class/sample_k/decision_distribution/regression_assertion`） | 强制约 20 字段中这组"分布化复现"在 L0–L2 既不触发回归断言、也无人复算 K 次，HSR 前 0 消费 | tighten 候选（非删）：HSR 前不让每条 L0/L1 trace 都背这组字段 | 一次 HSR 真跑过 K 次采样并结算分布断言，证明它改过决策 |
| Exit Ticket 条件⑤⑥ | ⑤无概率主张可判（scorecard 仅占位）、⑥`ucca_checked` 是可任意填真的布尔自陈，MCP 只判字段完整性不判语义 | tighten 候选（非删硬闸）：⑤⑥在首次 HSR 用 errors_caught 检验是否真拦过错 | 一次 HSR 中⑤或⑥真拦下一个错；否则按封顶规则收紧 |

> 保留项（明确 keep，勿砍）：`typecheck`、`exit_ticket`（条件①④直接拆缸中之脑）、`calibration_settle`（无状态算子，即用价值）。HSR 这个承重终点本身 keep——它"最弱"是因为未点火，不是因为多余。

**本轮净机制增量 = 0（实为减法）：** A 档删 3 类文档副本；B 档全部为"挂起标记"，不新增任何工具/字段/资产。

---

## 4. 单条最重要的修正

**修 `core.py` 的 `closure_check`：把"接地"从"`resolved_on` 字段非空"收紧为"`resolved_on` 非空 **且** `changed_decision==True`，且该 settlement 可回指一条 SETTLED、预注册早于开跑的 HSR"。**

理由：这是整条反缸中之脑红线的**唯一机检点**（core.py:637-642），却最薄——当前 `changed_decision` 只活在 docstring(L615)、逻辑从未引用，任意 `{id:'x', resolved_on:'2026-05-01'}` 一行就能把封闭轮洗成 grounded、解锁 improvement。它把"被现实结算过的外部见证"还原成"谁都能填的一个日期字符串"，正是"缸中之脑"在工具层的复现。spec(`closure_check.md` L18) 已把 witness 定义为"真 resolve **且改变了真实行动**的 HSR"——代码只兑现了前半句。修这一处，外行检查口"哪条、哪天 resolve、改了哪个决策"才第一次有独立可核验的对象；不修，则 HSR-0001 即便跑完，其"接地"判定仍可被一个日期绕过。

（它甚至排在"跑 HSR-0001"的同一序列里：跑之前先把这个机检点和 §6.2 单人模式的预注册独立性补到能用，HSR 的结算结果才值得信。）

---

## 5. 结语

**在跑出一次真实 HSR 之前，本项目不允许记任何 improvement。** 本轮是封闭轮（HSR 仍 = 0），verdict 已按 `closure_check.md` 规则封顶为 **inconclusive**；本报告自身也不例外——它没有外部见证，连"兑现了删除承诺"都谈不上（尚未真删任何东西、未真移一个组件入墓）。按本项目自身的 Sunset 规则，"继续写 v1.1 长文"若仍不跑 Hard Settlement Run，则"写长文"本身就是 `delete_candidate`（规格 §A.5 L1361 已自承）。下一步不是再写一份长文，是去跑 HSR-0001。

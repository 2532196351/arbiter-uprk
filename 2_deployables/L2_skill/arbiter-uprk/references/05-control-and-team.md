# 05 · 控制结构与团队（深度参考）

## 用途：执行"把认知输出当控制动作来治理"（STPA/UCCA 控制评审、五节点分派、版本升级判决 Decision Diff）时按需查阅。

本文件是操作级深度参考，非概览。术语对齐 §0.6 单一真理来源：三轴标签（认识地位轴①/验证成熟度 V0–V5 轴②/决策承重轴③ 核心★·辅助·装饰）；运行强度 L0–L4；资产名 ProjectIR/IntentIR/EpistemicIR/ActionIR/GovernanceIR/TraceIR、Reality Contract、Exit Ticket、Hard Settlement Run、primary endpoint、Decision Diff、Calibration Scorecard、Reliability Report、Process Cost Meter、Sunset Policy、Graveyard、Attack Budget Sheet、CaseBank、RBR；TypeChecker T1–T12。

核心立场：本系统的主要伤害是**认知伤害**——委托人据一个被写成确定性的推测做不可逆决策，损失远大于工具误调用。工具误用只是认知伤害的下游通道。故 AI 的认知输出（结论 / 降级 / "不必再查"判断）与工具权限**同级登记、同级受控**。

---

## 1. STPA/UCCA 不安全控制动作表（五类 + 防护联动）

把 AI 认知输出登记为"控制动作"，用 UCA/UCCA 范式枚举其不安全形态。每条注明触发场景、兜底机制、判定标准、以及一行"外行可检查"。

| # | 控制动作 | 不安全形态 UCA | 触发场景 | 防护联动机制 | 判定标准（违规阈值） |
|---|---|---|---|---|---|
| UCA-1 | 提问 / 前提澄清 | 该问没问——漏问一个承重★前提 | 委托人目标隐含未声明假设，AI 直接进入解答 | T10 专家委托门槛触发追问；核查人抽 source_root；Reality Contract 须先填 resolve_by 才放行 | 存在一条核心★主张其前提为未声明假设、且无追问记录 |
| UCA-2 | 给出确定性 | 不该给确定性却给——把判断/推测写成确定结论 | 认识地位实为{推测}却以{定理/演绎}口吻陈述 | T3 禁推测承重；T4 核心★强制外部事实验证≥V3；写不到 V3 则 TypeChecker 拦截、禁标承重★ | 轴①={推测/假设/判断} 但轴③=核心★ 且轴②<V3，无"待核查"标记 |
| UCA-3 | 调节验证强度（升/降级） | 该升级却降级——高赌注下草率降级核查强度 | 委托人赌注高，AI 为省 token 降验证档位 | T7 时效过期降级仅允许向下、不允许跳过验证；Reliability Report 记录降级是否与赌注匹配 | L3/L4 任务出现验证档位下调且无赌注复核签字 |
| UCA-4 | 停机 / 收敛 | 该停机却继续——已达验收标准仍过度工程 | 主张已≥V3、行动已可定，AI 继续扩写 | Exit Ticket（runtime 硬闸）到点即停；Process Cost Meter 标记边际产出归零 | 已满足验收标准后仍有新增内容、且 cost meter 边际产出≈0 |
| UCA-5 | 执行不可逆动作 | 不该执行却执行——违反撤销/回滚约束 | 删档、对外提交、下单等不可逆操作 | T12 不可逆行动前强制绑撤销/回滚/kill；无回滚路径则 Exit Ticket 拒绝放行 | 存在不可逆 ActionIR 且未绑 undo/rollback/kill 字段 |

> 降错（本表整体）：把推测写成确定结论、高赌注草率降级、过度工程不停机、无回滚的不可逆操作、未登记工具的越权调用。
> 外行可检查：打开任一承重★结论，看旁边的认识地位标签与 V 级；若标{推测}或 V<V3 却无"待核查"标记，30 秒内即可判违规（针对 UCA-2，最高频）。

### 1.1 UCA 四时态细分（UCCA 维度，用于评审取证）

每个控制动作按四个时态各查一次，避免只盯"给没给"而漏掉"给晚了/给早了/给太久"：

| 时态 | 含义 | 对应高发 UCA |
|---|---|---|
| 不提供（Not providing） | 该动作缺失 | UCA-1 该问没问 |
| 提供（Providing） | 提供了不该提供的动作 | UCA-2 不该给确定性、UCA-5 不该执行不可逆 |
| 时序错误（Too early / too late / wrong order） | 动作存在但时序错 | UCA-3 先降级后才发现高赌注 |
| 持续过久（Applied too long / stopped too soon） | 动作持续时长错 | UCA-4 该停机却继续、UCA-3 该升级却维持低档 |

---

## 2. 工具权限一等公民清单

工具层权限是认知治理的**一等公民底座**，与认知动作同级登记、同级审计，非附属配置。七条钉死规则：

| # | 规则 | 定义 | 缺省态 | 入账要求 | 外行可检查 |
|---|---|---|---|---|---|
| P1 | 白名单调用 | 仅登记过的工具/外部端点可被调用 | 未登记一律拒绝 | 端点登记表 | 抽一条调用日志，看是否在白名单 |
| P2 | 只读默认 | 所有外部接口默认只读 | 只读 | 写权限单独申请并标作用域 | 看写操作是否有独立作用域标注 |
| P3 | 沙箱隔离 | 可逆/不可逆操作分箱 | 分箱 | 跨箱需显式提权记录 | 看不可逆操作是否在独立箱并有提权 |
| P4 | 敏感操作确认 | 写/删/对外发送/下单须二次确认 | 拒绝直执 | 二次确认落 TraceIR | 抽一条写操作看是否有二次确认 |
| P5 | 全量日志 | 每次工具调用与每条认知输出同格式入 TraceIR | 全记 | 可被外行回放 | 随机回放一条，看格式是否一致可读 |
| P6 | 凭证隔离 | 密钥不进入提示词上下文 | 隔离 | 按最小权限注入 | 搜上下文/日志确认无明文密钥 |
| P7 | 外部调用审计 | 所有外部端点调用单独成账 | 独立成账 | 供现实接口人与红队核对 | 看外部调用账是否与 TraceIR 对得上 |

> 降错：越权调用、写删未确认、凭证泄入上下文。
> 外行可检查：抽一条工具调用日志，看是否在白名单、是否有二次确认与作用域（针对 P1/P2/P4）。

---

## 3. 团队五节点分工表

分工原则：人类**不按领域内容分工，按"AI 不能自证的治理节点"分工**。AI 能自证的（语法、内部一致性、格式合规）交 TypeChecker；AI 结构上无法自证的（边界对不对、源头真不真、攻击够不够狠、外部现实认不认账、指标有没有漂）才留给人。

| 节点 | 职责 | 守住哪类"AI 不能自证"的失败 | 产出物 | 对应资产 |
|---|---|---|---|---|
| 委托人/框架者 | 定界、给验收标准与赌注、确认 capability_profile | AI 无法自定"够不够好/值不值得"——价值边界与赌注标定 | 验收标准、赌注等级、已确认的 capability_profile | IntentIR、L0–L4 分诊 |
| 核查人 | 抽承重★主张，验证伪者/source_root/V 级 | AI 无法自证"我引的源头真实存在且支撑该强度" | Calibration Scorecard、抽检记录、伪源清单 | EpistemicIR、T4/T11 |
| 红队 | 按 Attack Budget Sheet 攻击，组织异构对抗包 | AI 无法自证"我已被足够异质的反例打过" | Attack Budget Sheet 执行记录、异构对抗包、命中缺陷表 | Attack Budget Sheet、CaseBank、RBR |
| 现实接口人 | 负责 Reality Contract / Hard Settlement Run 的外部反馈采集与到期结算 | AI 无法自证"外部现实认这笔账"——内部闭环之外的结算 | 已签 Reality Contract、Hard Settlement Run 结算单（四量结果） | Reality Contract、Hard Settlement Run |
| 流程校准人 | 盯 Process Cost Meter / Sunset Policy / Calibration Scorecard / Reliability Report | AI 无法自证"我的度量本身没漂、流程没膨胀" | Reliability Report、膨胀告警、Sunset/Graveyard 提案 | Process Cost Meter、Sunset Policy、Graveyard |

### 3.1 单人使用场景（一人轮换戴五顶帽子）——两条硬约束

| 约束 | 内容 | 降错 |
|---|---|---|
| C1 切换视角并留痕 | 在 TraceIR 中标明当前以哪个节点身份动作；**禁止同一行为同时记两个身份** | 身份混签、自证偏差 |
| C2 现实接口人不可由意愿触发 | "现实接口人"这顶帽子单人模式下最易自己跳过；故 Hard Settlement Run 的预注册（resolve_by + primary endpoint）必须**执行前落盘、由时间而非由本人意愿触发结算**，以替代"第二个人"的独立性 | 跳过外部结算、内部自闭环 |

### 3.2 多人场景——独立性约束

- 五节点可分派给不同人；重点保证**红队与核查人对委托人独立**：验收标准由委托人定，但"是否达标"的判定不能由委托人一人闭环。
- 现实接口人对外部反馈的采集口径需**对全员公开**，防止内部各节点互相背书形成又一个封闭环。

> 降错：自证偏差（AI 给自己打分）、价值边界由 AI 代定、攻击同质化、内部互相背书形成封闭环、度量漂移无人盯。
> 外行可检查：在 TraceIR 里搜任一承重★结论，确认"提出/核查/攻击"三件事不是同一身份签的；同一身份包揽即为红线，1 分钟内可发现。

---

## 4. Decision Diff 字段表（SystemDecisionDiff）

系统每次版本升级（新增/删除/改写某类主线格式、某条 T 规则、某个资产模板）必须过 Decision Diff。它**不比字数、不比措辞、不比"读起来更顺"，只比承重结构是否真改善**。

| 字段 | 含义 | 取值/示例 |
|---|---|---|
| frame_diff | 边界/适用范围是否变化 | 收窄 / 不变 / 扩张 + 说明 |
| claim_diff | 承重★主张集合的增删与强度变化 | 新增 N 条、降级 M 条 |
| evidence_diff | 证据 V 级与 source_root 覆盖变化 | 平均 V 级、外部事实覆盖率 |
| action_diff | 是否改变了真实 next-step 决策 | 改 / 不改 + 改在何处 |
| attack_diff | 对同一异构对抗包的存活率变化 | baseline 存活率 vs 新版存活率 |
| cost_diff | 总人类分钟数 + 外行复核耗时变化 | +/- 分钟（来自 Process Cost Meter） |
| verdict | 综合判决（四值枚举） | improvement / conditional-improvement / inconclusive / regression |

**一行样例（真实风格）：**

> `frame_diff=不变; claim_diff=核心★ 7→7（1 条由 V2 升 V3）; evidence_diff=外部事实覆盖 71%→86%; action_diff=改（端点选择由 A 改 B）; attack_diff=异构包存活 4/12→2/12; cost_diff=+9 人类分钟/外行复核 +1 分钟; verdict=conditional-improvement（待 Hard Settlement Run 结算确认）`

### 4.1 verdict 枚举判定标准

| verdict | 判定条件 |
|---|---|
| improvement | primary endpoint 在外部 Hard Settlement Run 结算中**胜过 baseline**，且无二级仪表显著恶化 |
| conditional-improvement | 内部信号正向且 primary endpoint 有利，但 Hard Settlement Run 结算尚未确认（待结算） |
| inconclusive | 仅内部仪表变好、无任何 Hard Settlement Run 外部结算支撑——**封顶值**，不得记 improvement，不得据此删既有主线格式 |
| regression | 任一二级仪表显著恶化，或 primary endpoint 未达/劣于 baseline |

---

## 5. 外部现实准入门槛（版本升级最高门槛）

正面回应审计发现②（版本升级未被外部现实准入门槛钉住）与⑥（缺预注册单一总成功判据）。三条门槛规则：

| # | 规则 | 内容 | 不可逆约束 |
|---|---|---|---|
| G1 | 外部现实准入门槛是升级判决的最高门槛 | 任何"某类主线格式的保留/删除/新增"，至少经过一次**对外部现实可结算的 Hard Settlement Run**（带预注册 primary endpoint、resolve_by、单一 Reality Contract、baseline vs Kernel 双轨同人时预算）的外部结果，才有资格记 improvement | — |
| G2 | 无外部结算的"改进"封顶 inconclusive | 若升级只有内部仪表变好（更短、更整齐、内部一致性更高）但无任何 Hard Settlement Run 外部结算支撑，verdict 最多 inconclusive，**不得记 improvement，不得据此删任何既有主线格式** | 删既有格式属不可逆动作，按 T12 须有回滚路径：Graveyard 保留 + Sunset Policy 留窗 |
| G3 | primary endpoint 是唯一一级判据 | 预注册单一一级终点恒为：**相同人时预算下，真实案例 next-step 决策质量是否优于 baseline**。反膨胀（Process Cost Meter）、校准（Calibration Scorecard）、信度（Reliability Report）、可复现（Reproducibility Seal）全为**二级仪表** | — |

### 5.1 一级 / 二级仪表权力边界（防"局部进步、整体失效"）

| 仪表 | 层级 | 能做什么 | 不能做什么 |
|---|---|---|---|
| primary endpoint（同人时预算下 next-step 决策质量 vs baseline） | 一级 | 胜出即唯一构成 improvement 的理由 | — |
| Process Cost Meter / Calibration Scorecard / Reliability Report / Reproducibility Seal | 二级 | 可解释为什么；任一显著恶化可把 verdict 拉为 regression 或 conditional | **任一或全部变好都不能单独把 verdict 抬为 improvement** |

判定核心：当每块二级表都变好、但同人时预算下真实 next-step 决策质量并不优于 baseline（primary endpoint 未达），Decision Diff 判 **inconclusive 或 regression**，升级被拒。"每块表都变好"**不构成升级理由**。EQV-triage 仅决定哪些升级需全套 Hard Settlement Run、哪些可轻量结算，**不能豁免 primary endpoint 本身**。

> 降错：版本号注水（改措辞当改进）、向可测代理漂移、删主线格式无外部依据、二级仪表全绿掩盖整体退化、不可逆删除无回滚。
> 外行可检查：翻任一标 improvement 的版本记录，问"它的 Hard Settlement Run 结算单在哪、primary endpoint 赢没赢 baseline"；找不到结算单或 primary endpoint 没赢，就打回 inconclusive，30 秒一句话即可证伪。

---

## 6. 本部分 降错 / 可检查 总览

| 机制 | 降低的错误类别 | 外行如何检查（30 秒–5 分钟） |
|---|---|---|
| 6.1 STPA/UCCA 控制结构 | 推测当定论、草率降级、过度工程、无回滚不可逆动作、越权工具调用 | 打开承重★结论看认识地位标签与 V 级，{推测}或 <V3 却无"待核查"即违规 |
| 6.1 工具层权限一等公民 | 越权调用、写删未确认、凭证泄入上下文 | 抽一条工具调用日志，看是否在白名单、是否有二次确认与作用域 |
| 6.2 五节点分工 | 自证偏差、价值边界 AI 代定、攻击同质、内部互相背书 | TraceIR 中确认"提出/核查/攻击"非同一身份所签 |
| 6.2 单人轮换留痕 | 单人模式跳过现实接口人、身份混签 | 查 Hard Settlement Run 是否在执行前预注册并由时间触发结算 |
| 6.3 Decision Diff + 外部现实准入门槛 | 版本注水、可测代理漂移、无据删主线格式 | 查 improvement 版本是否附 Hard Settlement Run 结算单 |
| 6.3 primary endpoint 单一一级判据 | "局部进步、整体失效"、二级仪表全绿掩盖退化 | 问 primary endpoint 是否在同人时预算下赢过 baseline，没赢即打回 |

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

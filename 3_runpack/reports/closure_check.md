# 封闭性判据 closure_check · v1.0.1 规格增补

> 本判据是反"缸中之脑"不变量的可执行化。它回答一个承重问题：**用 ARBITER-UPRK 的架构去优化 ARBITER-UPRK 自己，什么时候是正当自举、什么时候是内部空转？**

## 定义（模型下成立，验证成熟度 V1；非定理）

把系统的自我优化看成一串循环 c₁, c₂, …，每一轮产出一次版本变更，由证据集 Eᵢ 支撑。给每个支撑节点定类型：

- `internal` —— 另一条主张 / 一个证明 / 一次内部一致性测量；
- `external` —— 一个**被现实结算过**的结果（一次真跑完、已 resolve 的 Hard Settlement Run 或 Reality Contract）。

- 第 i 轮 **接地 / 非封闭(grounded)** ⟺ Eᵢ 中**至少有 1 个已 resolve 的 `external` 节点**；否则该轮 **封闭(closed)**。
- "系统到第 n 轮为止在非封闭地运行" ⟺ c₁…cₙ **每一轮都接地**（逐轮的 ∀，不是一次性的 ∃）。

## 两条承重结论

1. **封闭性是 execution 的性质，不是 architecture 的性质。** 架构"能接地"（有 HSR/Reality Contract 槽位）≠ 这一轮"真接地了"。v0.5 架构非封闭，却因外部结算=0 而**实际封闭**——这正是审计的判词。所以不存在"证明本项目永久非封闭"的定理。
2. **非封闭是见证(witness)，不是证明。** 一次真 resolve、且改变了真实行动的 HSR = 一个非封闭见证。只要哪一轮跳过外部结算，它当轮就重新封闭，必须**每轮重新见证**。

## 判据规则（由 MCP 工具 `closure_check` 机检）

| 本轮 closure | 允许的最高 verdict | 处置 |
|---|---|---|
| grounded（≥1 已 resolve 外部见证） | improvement | verdict 按实评 |
| closed（无外部见证） | inconclusive | improvement / conditional-improvement **强制降为 inconclusive**；控制面板亮红 |

调用：`closure_check({version, external_settlements:[{id,resolved_on,changed_decision}], proposed_verdict})`。

## 工作实例：v0.5 → v1.0（封闭轮）

该轮 `evidence_diff` 的外部结算 = 0 → `closure = closed` → 即便自评"兑现了删除承诺"，verdict 被封顶为 `inconclusive`（规则表 closed→inconclusive；早期曾误标 conditional-improvement，已按自审 v1.0.1·T2 统一），**不得记 improvement / conditional-improvement**。系统据此正确地拒绝给一次封闭的自我优化发"改进"勋章。

## 自举的合法形态

用 Kernel 去做一个**真实外部任务** → 拿到外部结算 → 据此留/砍项目组件。自我优化的**燃料是外部结果，不是内部推理**。每一轮都吃进 ≥1 个外部结算，循环就永远绕不回缸中之脑。

> **降低的错误类别：** 把"架构允许接地"误当"本轮已接地"；用一次性证明冒充永久非封闭；让自我优化在无外部信号下被记为"改进"（缸中之脑式空转）。
> **外行如何检查：** 对任一次版本升级问一句——"这次引用的那个外部结算是哪条、哪天 resolve 的？"答不上来，这就是封闭轮，verdict 不该高于 inconclusive。

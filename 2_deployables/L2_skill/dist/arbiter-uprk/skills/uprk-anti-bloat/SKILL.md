---
name: uprk-anti-bloat
description: >-
  ARBITER-UPRK 反膨胀与版本治理——当你要审查一个系统/项目该砍什么、或判一次版本升级到底算不算"改进"时用。它把"是否值回成本"和"是否真接地"变成可机检的判据：Process Cost Meter(人时/拦错硬量)→ Sunset Policy(标记→关停实验→停用→坟场→带证复活，deferred verdict 有界默认拒绝)→ Decision Diff(只比承重结构不比字数)→ closure_check(没有真改变决策的外部结算见证，verdict 强制封顶 inconclusive，防"缸中之脑"式自我优化空转)。配套 MCP：`sunset_scan`(扫成本表→delete 候选)、`closure_check`(判某轮升级接地/封闭并封顶 verdict)。Use this whenever the user wants to decide what to cut/keep, audit a system for bloat, judge whether a version upgrade is an improvement, run a Decision Diff, or asks 这版到底改进了吗 / 该砍什么 / 是不是缸中之脑 / 自我优化算不算数. 触发词：反膨胀, 该砍什么, 删除候选, Sunset, 日落, Process Cost, Decision Diff, 版本升级, 改进了吗, closure, 封闭轮, 缸中之脑, 自我优化, sunset_scan, closure_check.
---

# 反膨胀与版本治理（Anti-bloat）

让系统**会做减法、会对账**，并防止"用自身优化自身"退化成无现实结算的内部空转。

## 四件机制

1. **Process Cost Meter**：每个组件记 `errors_caught / decision_changed / human_minutes / forced_fields / overhead_verdict`。反膨胀主货币是**硬量向量**(人时/是否拦错/是否改决策)，**不是** +1/−1 整数计数(那必然 Goodhart 失真)。
2. **Sunset Policy**：`overhead∈{excessive,harmful} 且 decision_changed=no 且 errors_caught=0` → delete 候选 → off-run 关停实验(关掉看会不会坏) → 停用 → 坟场(写复活条件) → 带证复活(重新计时、隔离样本，防时序污染)。
   - **deferred verdict 有界**：只有"价值只在 resolve_by 后兑现"(校准/Pre-mortem)才可缓刑；需独立审计人签字；最长 ≤1 个收益窗口；默认拒绝；burden 永在组件，不得反转成"审计者证明它永无价值"。
3. **Decision Diff**：版本升级**只比承重结构是否真改善**，不比字数。verdict ∈ {improvement, conditional-improvement, inconclusive, regression}。
4. **closure_check（红线）**：某轮升级的 evidence 里**没有 ≥1 个"已 resolve 且真改变了某决策"的外部见证** → 判 `closed` → improvement/conditional-improvement **强制封顶为 inconclusive**。架构"能接地"≠这一轮"真接地了"；非封闭是**逐轮见证**，不是一次性证明。

## 怎么用

- 审该砍什么 → 调 MCP `sunset_scan(process_cost_csv_path)` 拿 delete 候选；对照 Sunset 规则给处置（降级/停用/入墓 + 复活条件）。
- 判一次版本升级 → 写 SystemDecisionDiff，再调 `closure_check({version, external_settlements, proposed_verdict})`：返回 `closure` 与 `capped_verdict`。**没有真改变决策的外部见证，就别记 improvement。**
- 外行核查口：对任一次"改进"问一句——"这次引用的那个外部结算是哪条、哪天 resolve、改了哪个决策？"答不上来即封闭轮。

## 边界（诚实）

- 这一层自己也最易增殖：任何新测量层若 N 个版本内没被一次 Hard Settlement Run 证明"改了行动/抓了错"，自己也进 Sunset。
- 测量学无限回归只能用"外行可核查 + 现实合约"封顶，不能再加一层形式机制终止。

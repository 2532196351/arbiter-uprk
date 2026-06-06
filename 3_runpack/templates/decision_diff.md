# Decision Diff 模板

> 用于"案例级"重跑对比 与 "系统级"版本升级。**不比字数/措辞，只比承重结构是否真改善。** 无外部结算支撑的"改进"，verdict 最多 `inconclusive`。

## 案例级（一行）

```
case_id=<...>  old_run=<...>  new_run=<...>
changed_load_bearing_claims: <无|列出>
changed_validation_levels:   <无|列出>
changed_recommendation:      <无|列出>
process_cost_delta:          <如 -1 评分步骤>
verdict: <improvement|inconclusive|regression>   reason: <...>
```

## 系统级（版本升级）

```
SystemDecisionDiff // <old> -> <new>
frame_diff:    <有无重构问题框架>
claim_diff:    <承重主张增/删/改>
evidence_diff: <证据从论证→运行→外部结算，进到哪一档>
action_diff:   <实际行动改了什么（兑现而非承诺）>
attack_diff:   <红队是否更狠、攻向新版自己>
cost_diff:     <成本变化>
verdict:       <improvement|conditional-improvement|inconclusive|regression>
closure:       <grounded|closed —— 本轮 evidence_diff 是否含≥1个已 resolve 的外部结算>
# 准入门槛：记为 improvement 必须有一次 Hard Settlement Run 的外部结果支撑；否则最多 inconclusive。
# closure=closed（无外部见证）→ closure_check 自动把 verdict 封顶为 inconclusive。
```

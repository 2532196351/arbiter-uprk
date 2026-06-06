# Exit Ticket 模板（runtime 硬闸）

> 这不是建议清单。**任一硬条件不满足 → 本次 run invalid，系统拒绝输出决策**（不是输出+附注）。逐条填 PASS/FAIL。

```yaml
ExitTicket:
  run_id: <...>
  conditions:
    - id: C1_load_bearing_to_leaf
      check: 每条承重★主张是否已降到 {外行可查叶子 / 专家可查问题 / 便宜证伪者} 之一？
      result: <PASS|FAIL>
    - id: C2_no_blocking_type_error
      check: 是否存在 severity=blocking 的未解决 type error（T1–T12）？
      result: <PASS(无)|FAIL(有)>
    - id: C3_no_pseudo_evidence
      check: 是否有伪证/伪精度（模型最优写成定理 / 同源证据当独立 / 随机运行做逐字回归）？
      result: <PASS(无)|FAIL(有)>
    - id: C4_next_step_has_reality_contract
      check: 每个 next-step 是否绑定 Reality Contract（observable+阈值+due）？
      result: <PASS|FAIL>
    - id: C5_prob_claims_in_scorecard
      check: 概率主张是否都进了 Calibration Scorecard（带 resolve_by）？且 calibration_debt 未超阈值？
      result: <PASS|FAIL>
    - id: C6_UCCA_checked
      check: "该问没问 / 不该给确定性却给了"（UCCA）是否检过？
      result: <PASS|FAIL>
  verdict: <valid | invalid>
  reasons_if_invalid: [ <FAIL 的条件 id> ]
```

外行抽查：找一次 `verdict: invalid` 的记录，确认它**真的没有**往下出决策。

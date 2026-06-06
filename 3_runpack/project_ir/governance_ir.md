# GovernanceIR —— 治理层（本次运行填写）

```yaml
GovernanceIR:
  tool_permissions:   { read_only: [...], write: [...], sandbox: [...], requires_confirm: [...] }
  type_errors:        [ <触发的 T1–T12，含 severity> ]   # 任一 blocking 未解决 → run invalid
  red_team_attacks:   [ {by: <攻击者>, target: <claim_id>, valid: <bool>, effect: <...>} ]
  exit_ticket_status: <valid | invalid(reasons[]) | draft>   # 见 ../templates/exit_ticket.md
  calibration_items:  [ <进 scorecard 的 claim_id> ]
  owners:             { 委托人: <>, 核查人: <>, 红队: <>, 现实接口人: <>, 流程校准人: <> }
  audit_summary_ref:  <指向 ../traces/runs.jsonl 中本次 run_id>
  ucca_checks:        [ "该问没问?", "不该给确定性却给了?", "该升级却降级?", "该停机却继续?", "不该执行不可逆却执行?" ]
```

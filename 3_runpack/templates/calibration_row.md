# Calibration Scorecard 行说明

`calibration/scorecard.csv` 每行一条带 `resolve_by` 的概率主张。到期**必须结算**。

| 列 | 含义 |
|---|---|
| claim_id | 回链 TraceIR / claim_store |
| forecast_p | 预测概率（你的真实信念；严格恰当评分下谎报必亏） |
| resolve_by | 结算到期日 |
| stakes | 核心★ / 辅助 / 装饰 |
| outcome | 到期填 0/1；未到期=pending |
| brier | (forecast_p − outcome)²，越低越好 |
| log_score | −[o·ln f + (1−o)·ln(1−f)]，对"自信地错"重罚 |
| bucket | 可靠性分桶，如 0.6-0.8 |
| settled | yes/no |
| calibration_debt | 到期未结算则 +1 |

**反挑食守则**：承重★主张带概率预测的覆盖率须 ≥80%（按 stakes 分层）；高赌注题单列，不得用易题稀释。`calibration_debt > 阈值` 时 Exit Ticket 拒绝放行 V4/V5 交割。

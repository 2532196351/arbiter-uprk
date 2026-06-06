---
name: uprk-calibration
description: >-
  ARBITER-UPRK 校准打分——当你给出或记录**概率预测**、并想让它日后被现实**结算打分**时用。任何带概率的承重主张都要带一个 resolve_by 进校准账；到期用严格恰当评分(Brier、对数分)对真实结果打分，累积 calibration_debt，并防"挑食"(只挑容易的题刷分)。配套 MCP 工具：`calibration_settle`(单条 p/outcome→Brier+对数分)、`calibration_scan`(扫计分卡→未结算债务+可靠性分桶)。Use this whenever the user makes or logs a probability forecast, says "我有 X% 把握 / 大概 N 成 / 概率是多少", wants to score/settle predictions, compute Brier or log score, check calibration, or asks 这个预测准不准 / 到期算一下分 / 校准. 触发词：概率预测, 我有X%把握, 几成把握, Brier, 对数分, 校准, calibration, 预测打分, 到期结算, forecast, calibration_debt.
---

# 校准打分（Calibration）

让概率主张不只是"登记"，而是被现实**结算**。这是把"我觉得 70%"训练成真本事的唯一途径——Tetlock 的超级预测者就是被现实反复打分打出来的，不是脑内推出来的。

## 规则

- 任何带概率的**承重★主张**，必须带一个 `resolve_by` 进校准账（CSV：`3_runpack/calibration/scorecard.csv`，列 `claim_id,forecast_p,resolve_by,stakes,outcome,brier,log_score,bucket,settled,calibration_debt`）。
- 到期**必须结算**：填真实 `outcome`(0/1)，用 MCP `calibration_settle(forecast_p, outcome)` 算 `brier` 与 `log_score`。
- 到期未结算 → `calibration_debt += 1`。债务在控制面板/Exit Ticket 暴露；债务高时禁止放行 V4/V5 交割。
- 严格恰当评分(Brier/对数分)：如实报告真实信念才得最优分，谎报必亏——堵掉刷分。
- **反挑食(anti-selection)**：承重★主张里带概率预测的覆盖率须 ≥80%(按 stakes 分层)；高赌注题单列，不许用易题稀释；把难题改标"非概率"逃避结算也会留下债务痕迹。

## 怎么用

- 用户给一个概率("我有 70% 把握 X 会发生") → 登记一行(forecast_p=0.7, resolve_by, stakes)；提醒到期要结算。
- 到期 → 调 `calibration_settle(0.7, outcome)` 给 Brier/对数分，回填 scorecard。
- 想看整体 → 调 `calibration_scan(scorecard_csv_path)` 拿未结算债务数 + 各分桶预测均值 vs 实际频率(可靠性)。
- 与"最佳估计引擎"配对：先用学科方法(参照类/贝叶斯/博弈论/鲁棒区间)把 P 逼到最有辩护，再登记结算——前者管"逼近"，后者管"现实验证逼近得准不准"。

## 边界（诚实）

- 单条 Brier 几乎不说明校准好坏；要攒几十条 track record 才有意义。
- 数据足→可拿历史回测(快)；数据缺/非平稳→等现实结算。无论哪种，验证都是"对着已实现结果"，不是内部自证。
- 这是**校准接地**，不等于 closure 见证：一条预测结算了≠某个版本升级接地了(那需要它改变了真实决策)。

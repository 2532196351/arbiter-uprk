# Reliability Report —— 标签信度（周期性，模板）

> 周期：季度。对关键标签测多评判者一致性。诚实边界：α/AC1 只测一致性，**一致 ≠ 独立 ≠ 正确**；小样本只作报警。

```yaml
ReliabilityReport:
  period:     2026Q2
  label_kind: <valid_attack | load_bearing | cynefin_domain>
  raters:     异构模型×2 + 人类抽查×1（信息隔离，互不可见）
  n_items:    <本期纳入判定条目数>
  metric:     <Krippendorff α | Gwet AC1>   # 偏斜标签优先 AC1
  value:      <数值 + 小样本警告>
  paradox_flag: <高一致率 + 低 κ → 标记 κ 悖论, 改读 AC1>
  disagreements: [ <边界分歧条目，回链 TraceIR——最有学习价值> ]
  action:     <α 低于阈值 → 收紧该标签 rubric；高赌注强制异构/人类红队>
  raters_provenance: <显式登记评判者来源，防"同源假独立">
```

外行抽查：高赌注标签的 `raters` 里**有没有人类那一行**？`paradox_flag` 亮没亮？缺人类源或悖论未标，就别信那个数。

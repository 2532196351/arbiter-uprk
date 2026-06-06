---
name: uprk-hard-settlement
description: >-
  ARBITER-UPRK 硬核交割实验（Hard Settlement Run）——当你想拿一个真实决定**去现实里验证**、而不是靠推理自证时用。它把一个决定钉成**预注册的双轨对照实验**：事前钉死①最终 next-step 决策 ②top-3 承重★主张 ③一个现实合约(observable+通过/失败阈值+采样+owner+due) ④一个 resolve_by + 单一 primary endpoint；baseline 轨(常规做法) vs kernel 轨(按协议)同人时预算；到期只看四量(是否改行动 / 是否抓到 baseline 会漏的错 / 总人时 / 外行复核耗时)。Use this whenever the user wants to test a decision against reality, pre-register an experiment, set up or settle a Hard Settlement Run, bind a next-step to an objective observable, or asks 这个决定怎么验 / 拿去现实里跑一次 / 双轨对照 / 现实结算 / settle against reality. 触发词：硬核交割, 现实结算, 预注册, Reality Contract, 现实合约, 双轨对照, primary endpoint, 这个决定怎么验, 拿去现实跑一次, hard settlement.
---

# Hard Settlement Run（硬核交割实验）

这是 ARBITER-UPRK 对抗"缸中之脑"的**唯一终止符**：一切内部推理，最终都要被一次绑外部现实结算的对照实验裁决。它不是再做一层分析，而是**退出分析、触碰现实**。

## 铁律（缺一不算数）

1. **预注册先于开跑**：四样事前钉死项必须在任务开始前写死，事后不可改（用时间戳/git 锁定）。
2. **双轨同预算**：baseline（你今天的常规做法，不用本协议）vs kernel（严格按协议跑），**相同人类时间预算**。
3. **到期只看四量**：是否改行动、是否抓到 baseline 会漏的错、两轨总人类分钟、外行复核耗时。不多看。
4. **任务要求**：真实、可逆、能外部结算（快则一晚、慢则数周——由问题决定，不是规定几周）、中赌注（L2–L3）。

## 事前钉死的四样

```yaml
fixed_next_step_decision:  <最终要做的那一步，写死>
top3_load_bearing_claims:  [ <★1+认识地位+V级>, <★2>, <★3> ]
reality_contract:
  observable:      <一个客观、可被第三方测量的量；不是"感觉变好">
  baseline:        <当前常规做法的实测值>
  threshold_pass:  <通过阈值>
  threshold_fail:  <失败阈值>
  sampling:        <N 条 / 覆盖典型与边界 / 采集窗口>
resolve_by:        <到期日>
primary_endpoint:  "相同人时预算下，kernel 轨 next-step 决策质量是否优于 baseline"
```

## 怎么用

- 用户给一个真实、可逆、能结算的决定 → 你把上面四样替他**钉死**，提醒"开跑前锁定、事后不可改"。
- 到期 → 用四个 settlement 量裁决：`action_changed / errors_caught / total_human_minutes / lay_review_minutes`，给 verdict ∈ {kernel_better, no_difference, baseline_better}。
- 概率性的承重主张 → 同时进校准账（见 uprk-calibration 技能），到期用 MCP `calibration_settle` 打 Brier。
- **判读**：只有 kernel 轨改了行动**或**抓到 baseline 会漏的错、且人时不显著更高，才算 kernel_better。

## 边界（诚实）

- 一次结算只证这一次；不是"系统永久有效"。
- 在第一次 Hard Settlement Run 完成前，关于"系统让决策更真"的主张验证成熟度上限 **V2**。
- 这步只能由现实事件满足，任何证明都替代不了它（这正是 closure_check 的 `external_settlement` 项无法被推理 flip 的原因）。

> 模板见项目 `3_runpack/settlement/hard_settlement/`（HSR-0001 待填 + HSR-EXAMPLE 填法示例）。

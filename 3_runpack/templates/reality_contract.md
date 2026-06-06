# Reality Contract 模板

> 复制一份填写。**没有 observable + 通过/失败阈值 + due 的"下一步"不允许通过 Exit Ticket。**

```yaml
RealityContract:
  id:               RC#<n>
  run_id:           <关联运行>
  hypothesis:       <你赌的那句话，一句>
  observable:       <一个客观、可被第三方测量的量（不是"感觉变好"）>
  baseline:         <当前常规做法的实测值>
  threshold_pass:   <达到此值=验证通过>
  threshold_fail:   <达到此值=证伪>
  sampling:         <N 条 / 覆盖典型与边界 / 采集窗口（如两周）>
  owner:            <现实接口人>
  due:              <到期日 YYYY-MM-DD>
  calibration_link: <如有概率主张，链到 scorecard 的 claim_id>
  action_if_pass:   <通过则做什么>
  action_if_fail:   <证伪则做什么>
  action_if_ambiguous: <模糊则先做什么再决定>
  settled:          pending   # 到期填 pass/fail/ambiguous
```

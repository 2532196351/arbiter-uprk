# RBR 模板 —— Reasoning Bug Report（推理缺陷报告）

> 推理失败 = 可写回归测试的 bug。复制到 `bugs/RBR-<id>.md` 填写。

```
RBR-<id>   class: <E=Evidence | L=Logic | C=Calibration | S=Scope | G=Governance>
symptom:            <现象：哪条主张/决策错了，怎么错的>
impact_if_unfixed:  <不修的后果（会抬高哪条承重★主张、可能导致什么行动）>
reproduction_input: <能复现该 bug 的最小输入>
expected_invariant: <本该成立的不变量（如 "TypeChecker 应触发 T11 同源报警"）>
actual_behavior:    <实际发生了什么>
root_cause:         <根因>
fix_candidate:      <修复候选（机制/字段/规则改动）>
regression_test:    <回归用例路径，如 cases/regression/EVID-sameroot.md —— 重跑必须触发 T11>
owner:              <谁>
status:             open | fixed | wontfix
```

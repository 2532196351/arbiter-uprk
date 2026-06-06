# bugs/ —— Reasoning Bug Reports（RBR）

推理失败 = 可写回归测试的 bug。每个 bug 一份 `RBR-<id>.md`，模板见 `../templates/rbr.md`。

闭环：Reality Contract 到期 `fail` → 无责 Post-mortem → 写 RBR（含 `reproduction_input` 与 `expected_invariant`）→ 在 `../cases/regression/` 落一个回归用例 → 重跑必须触发预期不变量。

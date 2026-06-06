# ARBITER-UPRK Runpack

这是《ARBITER-UPRK v1.0 设计方案》的**可运行落地**：把方案里的每个资产变成磁盘上可被外行打开、抽查的文件。规格全文见上级目录 `../1_spec/ARBITER-UPRK_设计方案_v1.0.md`。

## 一次运行怎么用（最短路径）

1. **分诊**：判 L0–L4（见规格 §0.6 表 / 第一部分 1.3）。L0 → 只填 `templates/`下的 MVE-4 三行，结束。
2. **填 ProjectIR**：把 `project_ir/` 四个文件填好（先写 IntentIR 的 `acceptance_criteria`，再写方案）。
3. **登记主张与证据**：承重★主张写入 `claims/claim_store.csv`，证据写入 `evidence/evidence_store.csv`。
4. **过 Exit Ticket 硬闸**：照 `templates/exit_ticket.md` 逐条判；任一硬条件不过 → 本次 run invalid，**不出决策**。
5. **绑现实**：每个 next-step 写一份 `contracts/reality_contracts.md`（observable + 阈值 + due + owner）；概率主张进 `calibration/scorecard.csv`。
6. **落痕**：本次运行追加一行到 `traces/runs.jsonl`（schema 见 `traces/README.md`）；成本记入 `cost/process_cost.csv`。
7. **到期结算**：Reality Contract 到 `due` → 结算；失败则写 `bugs/`下一份 RBR + 回归测试。
8. **高赌注/版本升级**：跑一次 `settlement/hard_settlement/` 的 Hard Settlement Run。

## 目录速览

| 目录 | 装什么 | 规格出处 |
|---|---|---|
| `project_ir/` | 本次运行的 IntentIR/EpistemicIR/ActionIR/GovernanceIR | 第一部分 1.2 |
| `claims/` `evidence/` | 主张三轴标签 / 证据溯源（CSV） | 第二部分 |
| `traces/` | 每次运行一行 JSONL（公共审计摘要，≠思维链） | 第三部分 3.1 |
| `contracts/` | Reality Contract（把下一步绑到现实） | 第三部分 3.3 |
| `bugs/` | RBR 推理缺陷报告（失败=可写回归测试的 bug） | 第四部分 4.2 |
| `cases/` | CaseBank：dev/regression/adversarial/holdout/graveyard | 第四部分 4.2 |
| `lessons/` | 范式库 Paradigm Ledger：原子错误→范式，回写护栏（含真实种子） | 第四部分 4.3 |
| `calibration/` | 校准计分卡（到期必结算 Brier/对数分） | 第五部分 5.3 |
| `reliability/` | 信度报告（α/AC1，周期性） | 第五部分 5.4 |
| `cost/` | 流程成本仪表（反膨胀主货币=硬量向量） | 第五部分 5.1 |
| `sunset/` | 日落分类账（标记→off-run→停用→坟场→复活） | 第五部分 5.2 |
| `settlement/` | Hard Settlement Run 预注册 + 双轨结果 | 红线 / 附录 A.4 |
| `templates/` | 可复制的空白模板 | — |
| `reports/` | 控制面板 / Decision Diff / primary endpoint | 第六部分 |

## 外行如何 1 分钟抽查这个 runpack 是否在真运转

随机抽一条已过 `due` 的 Reality Contract，问三句：**结算了吗？pass 还是 fail？若 fail，对应的 RBR 和回归测试在哪？** 三者缺一，闭环就没闭上。

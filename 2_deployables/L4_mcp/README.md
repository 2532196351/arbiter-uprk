# ARBITER-UPRK L4 MCP 工具服务器

把 ARBITER-UPRK 项目级认知推理协议中**机器可算的确定性子集**封装为 MCP 工具。
基于 Python + FastMCP，stdio 传输。

## 设计立场：有界、不膨胀

- 只自动化"确定性可编码子集"，**不替代人的语义判断**。
  语义充分性（证据是否真的成立、主张是否真的承重）仍需人 / 异构模型裁定。
- 工具集**固定为下列 7 个**，不自创额外功能。机检命中只产出
  blocking / warn 信号与可被外行复核的字段判定，不产出连续"评分"或最终结论。
- 两层架构，关注点分离：
  - `core.py`：纯函数，无 MCP 依赖，可被单测直接 `import` 调用。全部逻辑在此。
  - `server.py`：用 `from mcp.server.fastmcp import FastMCP` 把 core 的函数包装成
    7 个 MCP 工具。**FastMCP 仅做包装**，不含业务逻辑。

## 7 个工具

| 工具 | 用途 | 关键返回 |
|---|---|---|
| `typecheck(claims_csv_path, evidence_csv_path="")` | 对承重主张做类型检查：T1（标签完整）、T3（禁止推测承重）、T4（承重须 ≥V3）、出口闸 C1（外行可查叶子 + 证伪者）、可选 T11（同源证据报警） | `{blocking, warn, n_claims, n_evidence, verdict}` |
| `exit_ticket(run)` | 对一次运行的 6 个硬条件做**字段完整性**判定（不判语义充分性） | `{verdict, conditions, reasons, note}` |
| `calibration_settle(forecast_p, outcome)` | 结算单条概率预测，给 Brier 与对数分数 | `{brier, log_score}` |
| `calibration_scan(scorecard_csv_path, today="")` | 扫描记分卡：校准欠债、平均 Brier、可靠性分桶 | `{settled_n, debt, mean_brier, reliability_buckets}` |
| `reliability(ratings)` | 名义数据的 Krippendorff α 与 Gwet AC1，并对一致悖论报警 | `{krippendorff_alpha, gwet_ac1, n_items, n_raters, paradox_flag, caveat}` |
| `sunset_scan(process_cost_csv_path)` | 流程日落扫描：筛出可删除的流程组件候选 | `{delete_candidates, rows_scanned}` |
| `closure_check(decision_diff)` | 封闭性判据：判定一次版本升级是否**接地**（≥1 个真被现实结算过的外部见证），封闭轮的"改进"自动给 verdict 封顶为 inconclusive | `{closure, external_settlement_count, grounded_witnesses, proposed_verdict, allowed_max_verdict, capped_verdict, note}` |

> `closure_check` 是承重的反"缸中之脑"不变量：它阻止"用自身架构优化自身"退化成无外部结算的内部空转，属正当增补而非膨胀。

### 输入约定

- `typecheck` 的 claims CSV 列含：`epistemic_status, V_level, load_bearing, lay_check_leaf, falsifier, claim_id`；
  evidence CSV 列含：`evidence_id, claim_id, source_root`。
  - `V_level` 接受 `V2` / `v2` / `2`，非法记为 `-1`。
  - `load_bearing` 真值接受 `true / 1 / yes / 是 / ★`。
  - 机检规则：T3 = `epistemic ∈ {推测,判断} 且 V≤V1` → blocking；T4 = `V<V3` → warn；
    C1 缺 `lay_check_leaf` → blocking、缺 `falsifier` → warn；T1 缺 `epistemic_status` → blocking；
    T11 = 同一 `source_root` 多条 → warn（同源不算独立证据）。
- `calibration_scan` 的 scorecard CSV 列含：`claim_id, forecast_p, resolve_by, outcome, settled`。
  `today` 为空时跳过过期判断，只按 `outcome` 是否已填计欠债。
- `sunset_scan` 的 cost CSV 列含：`component_id, overhead_verdict, decision_changed, errors_caught`。
  删除候选：`overhead_verdict ∈ {excessive, harmful} 且 decision_changed 为 no/false 且 errors_caught == 0`。
- `closure_check` 的 `decision_diff`（dict）含：`version`（可选）、`external_settlements`
  （list[dict]，每个 `{id, resolved_on(""=未 resolve), changed_decision?, outcome?}`）、
  `proposed_verdict ∈ {improvement, conditional-improvement, inconclusive, regression}`（非法抛 ValueError）。
  接地 = 至少 1 个真见证(`resolved_on` 非空 **且** `changed_decision=True`，v1.0.1 自审 T1 收紧)；封闭轮 `improvement / conditional-improvement` 强制降为 `inconclusive`，`regression / inconclusive` 保持。每轮都要重新见证（非一次性证明）。

## 一致性公式（来源标注）

- **Krippendorff α**（Krippendorff）：`α = 1 − Do/De`，名义距离 `δ(a,b)=0 当 a==b 否则 1`；
  `Do` 为观察不一致、`De` 为期望不一致，基于 coincidence 矩阵计算。
- **Gwet AC1**（Gwet）：`AC1 = (Pa − Pe)/(1 − Pe)`，其中
  `Pe = 1/(q−1) · Σ π_k(1−π_k)`，`q` 为类别数、`π_k` 为类别边际比例。
- 两式均为**纯 stdlib 自实现**，不依赖第三方包。
- `paradox_flag`：观察一致率高但 α 低（一致悖论）时置真，提示在高边际不平衡下改读 AC1。
  小样本仅作报警，不作精确判决；一致 ≠ 独立 ≠ 正确。

## 跑测试

```bash
python3 test_smoke.py
```

`test_smoke.py` 直接 `import core`（**不依赖 mcp 包**），对每个函数用构造数据断言关键行为，
全过打印 `ALL PASS`。
即便环境未安装 `mcp` 包，`server.py` 无法启动，`test_smoke.py` 仍可全过——
因为 core 逻辑与 MCP 解耦，可独立单测。

## 安装到 Claude

**推荐用 `run.sh` 启动**：它会自动在 `~/.local/share/arbiter-uprk-mcp/.venv` 建好 venv 并装依赖，
换机器 / venv 丢失也会自愈，无需手动 `pip install`、也**不要硬编码解释器绝对路径**（那是常见的"换机器就崩"根源）。

（可选）手动装依赖：

```bash
pip install -r requirements.txt
```

### (a) Claude Code

```bash
claude mcp add arbiter-uprk -- bash /path/to/arbiter-uprk/2_deployables/L4_mcp/run.sh
```

### (b) Claude Desktop

编辑 `claude_desktop_config.json`，在 `mcpServers` 下加入：

```json
{
  "mcpServers": {
    "arbiter-uprk": {
      "command": "bash",
      "args": ["/path/to/arbiter-uprk/2_deployables/L4_mcp/run.sh"]
    }
  }
}
```

> 路径替换为本机 `run.sh` 的绝对路径。若坚持手动指定解释器，可退回
> `"command": "python3", "args": ["…/server.py"]`，但需自行保证该解释器已 `pip install mcp`。

## 文件清单

- `core.py`：7 个工具的纯函数实现 + 解析辅助。
- `server.py`：FastMCP 包装层，stdio 传输，`python server.py` 启动。
- `run.sh`：自举启动脚本（自动建 venv + 装依赖再起 server，stdout 留给 MCP）；客户端推荐用它启动。
- `test_smoke.py`：core 纯函数烟雾测试。
- `requirements.txt`：`mcp>=1.2.0`（仅 server 需要）。
- `README.md`：本文件。

# traces/ —— TraceIR 公共审计摘要

每次运行**追加一行** JSONL 到 `runs.jsonl`。TraceIR 是**公共审计摘要**，记结论级内容 + 指针，**不是**模型逐字思维链（理由见规格第三部分 3.1）。

## 行 schema（字段）

| 字段 | 类型 | 含义 |
|---|---|---|
| run_id | str | 运行唯一标识 |
| ts | iso8601 | 时间戳 |
| input_fingerprint | str | 输入指纹 sha256 |
| source_version | str | Kernel 版本 |
| model_id_version | str | 模型标识+版本/日期快照 |
| decoding | obj | {temperature, top_p} |
| repro_class | enum | deterministic / stochastic / version_pinned |
| sample_k | int | 重采样次数（stochastic 必填） |
| decision_distribution | str | 如 "prototype-first: 5/5" |
| mode | enum | exploration / convergence |
| domain | str | Cynefin 坐标，如 "complicated/complex@0.6" |
| intensity | enum | L0..L4 |
| claims | arr | [{id,text,load_bearing,epistemic_status,weakest_dimension,V}] |
| evidence_changes | arr | 证据变更（吸收原 Evidence Delta Ledger） |
| type_errors | arr | 触发的 T1–T12 |
| red_team_attacks | arr | [{by,valid,effect}] |
| reality_contracts | arr | 绑定的 Reality Contract 指针 |
| calibration_items | arr | 进 Scorecard 的概率主张 |
| process_cost | obj | {verdict, delete_candidates[]} |
| exit_ticket_status | enum | valid / invalid(reasons[]) / draft |

## 示例行（可读展开）

```json
{ "run_id":"run-0007", "ts":"2026-06-05T14:40Z",
  "input_fingerprint":"sha256:9f2c…", "source_version":"Kernel v1.0",
  "model_id_version":"<model>@2026-05", "decoding":{"temp":0.2,"top_p":1.0},
  "repro_class":"version_pinned", "sample_k":5, "decision_distribution":"prototype-first:5/5",
  "mode":"exploration", "domain":"complicated/complex@0.6", "intensity":"L2",
  "claims":[{"id":"A","text":"瓶颈在该算子或数据搬运附近","load_bearing":true,
             "epistemic_status":"判断","weakest_dimension":"independence","V":"V2"}],
  "evidence_changes":[], "type_errors":["T11(benchmark同源)","T9(不行动也有机会成本)"],
  "red_team_attacks":[{"by":"Evidence Prosecutor","valid":true,"effect":"A 降级 V2->V1"}],
  "reality_contracts":["RC#1 算子端到端延迟两周原型窗口"],
  "calibration_items":[], "process_cost":{"verdict":"justified","delete_candidates":[]},
  "exit_ticket_status":"draft(等待原型结果)" }
```

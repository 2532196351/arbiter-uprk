"""ARBITER-UPRK L4 MCP 工具服务器（FastMCP, stdio）。

把 core.py 中"确定性可编码子集"的纯函数包装成 6 个 MCP 工具。
本服务器有界、不膨胀：只暴露下列 6 个工具，不自创额外功能。
它只自动化机器可算部分，不替代人的语义判断。

运行：python server.py （stdio 传输）。
core 逻辑可独立单测；本文件仅做 FastMCP 包装。
若环境未装 mcp 包，本文件无法启动，但 test_smoke.py 仍可全过。
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import core

mcp = FastMCP("arbiter-uprk")


@mcp.tool()
def typecheck(claims_csv_path: str, evidence_csv_path: str = "") -> dict:
    """对承重主张做类型检查（T1/T3/T4/出口闸 C1，可选 T11）。

    用途：读取 claims CSV，对 load_bearing 为真的承重主张做机检；
    若给 evidence CSV，则附加同源证据（T11）报警。
    参数：
      claims_csv_path：claims CSV 路径，列含
        epistemic_status,V_level,load_bearing,lay_check_leaf,falsifier,claim_id。
      evidence_csv_path：可选 evidence CSV 路径，列含
        evidence_id,claim_id,source_root。
    规则：
      T3 epistemic∈{推测,判断} 且 V≤V1 → blocking；
      T4 V<V3 → warn（须补证据或标"依赖信任"）；
      C1 缺 lay_check_leaf → blocking，缺 falsifier → warn；
      T1 缺 epistemic_status → blocking；
      T11 同一 source_root 多条 → warn（不算独立证据）。
    返回：{"blocking":[...],"warn":[...],"n_claims":int,"n_evidence":int,
          "verdict":"invalid" if blocking else "ok"}。
    """
    return core.typecheck(claims_csv_path, evidence_csv_path)


@mcp.tool()
def exit_ticket(run: dict) -> dict:
    """出口闸：对一次运行的 6 个硬条件做字段完整性判定。

    用途：仅检查字段完整性，不判语义充分性（语义需人/异构模型判断）。
    参数 run（dict）期望含：
      load_bearing_claims：list，每条应有 lay_check_leaf/expert_question/falsifier 之一；
      unresolved_blocking_type_errors：list；
      pseudo_evidence_flags：list；
      next_steps：list，每条应含 observable,threshold,due；
      probabilistic_claims：list，每条应有 resolve_by；
      ucca_checked：bool。
    返回：{"verdict":"valid"|"invalid",
          "conditions":[{id,pass,detail}],"reasons":[...],
          "note":"仅查字段完整性，语义充分性需人/异构模型判断"}。
    任一条件 fail → verdict="invalid"。
    """
    return core.exit_ticket(run)


@mcp.tool()
def calibration_settle(forecast_p: float, outcome: int) -> dict:
    """结算单条概率预测，返回 Brier 与对数分数。

    用途：对一条"预测 p / 结果 outcome"计算评分。
    参数：
      forecast_p：预测概率，须在 [0,1]；
      outcome：实际结果，须为 0 或 1。
    返回：{"brier":(p-o)**2,"log_score":对数损失}（log 中 f 截断到
          [1e-12,1-1e-12] 防 log(0)）。
    非法输入（p 越界或 outcome 非 0/1）抛 ValueError。
    """
    return core.calibration_settle(forecast_p, outcome)


@mcp.tool()
def calibration_scan(scorecard_csv_path: str, today: str = "") -> dict:
    """扫描记分卡：统计校准欠债、平均 Brier 与可靠性分桶。

    用途：批量读取 scorecard，给出校准健康度概览。
    参数：
      scorecard_csv_path：scorecard CSV 路径，列含
        claim_id,forecast_p,resolve_by,outcome,settled。
      today：YYYY-MM-DD；空则跳过过期判断，只按 outcome 是否已填。
    统计：
      debt = (resolve_by 已过期 或 outcome 已填) 但 settled 不为真 的条数；
      mean_brier = 已结算行的平均 Brier；
      reliability_buckets = 0-0.2,...,0.8-1.0 每桶 预测均值 vs 实际频率。
    返回：{"settled_n","debt","mean_brier","reliability_buckets":[...]}。
    """
    return core.calibration_scan(scorecard_csv_path, today)


@mcp.tool()
def reliability(ratings: list) -> dict:
    """评判者间一致性：名义 Krippendorff α 与 Gwet AC1。

    用途：对"条目×评判者"的标称评分计算一致性，并对一致悖论报警。
    参数：
      ratings：二维列表，行=条目、列=评判者，缺失用 null/None。
    返回：{"krippendorff_alpha":float,"gwet_ac1":float,
          "n_items":int,"n_raters":int,
          "paradox_flag":bool（高一致率但低 α → 提示改读 AC1），
          "caveat":"小样本仅作报警，不作精确判决；一致≠独立≠正确"}。
    """
    return core.reliability(ratings)


@mcp.tool()
def sunset_scan(process_cost_csv_path: str) -> dict:
    """流程日落扫描：筛出可删除的流程组件候选。

    用途：识别"开销过大/有害、未改变决策、未抓到错误"的组件。
    参数：
      process_cost_csv_path：cost CSV 路径，列含
        component_id,overhead_verdict,decision_changed,errors_caught。
    规则（delete_candidate）：
      overhead_verdict ∈ {excessive,harmful}
      且 decision_changed 为 no/false 且 errors_caught == 0。
    返回：{"delete_candidates":[component_id...],"rows_scanned":int}。
    """
    return core.sunset_scan(process_cost_csv_path)


@mcp.tool()
def closure_check(decision_diff: dict) -> dict:
    """封闭性判据：判定一次版本升级是否接地，封闭轮自动给 verdict 封顶。

    用途：ARBITER-UPRK 用自身架构优化自身时，必须保证每轮升级都"接地"
    （evidence 里至少有 1 个真被现实结算过的外部见证），否则退化成
    "缸中之脑"式内部空转。本工具把这条反空转不变量机检化：封闭轮的
    "改进"一律降级为 inconclusive。
    参数 decision_diff（dict）期望含：
      version：str（可选）；
      external_settlements：list[dict]，每个
        {id,resolved_on(""=未 resolve),changed_decision(可选),outcome(可选)}；
      proposed_verdict：必填，∈
        {improvement,conditional-improvement,inconclusive,regression}。
    规则：
      grounded（≥1 个 resolved_on 非空见证）→ allowed_max=improvement，不封顶；
      closed（无见证）→ allowed_max=inconclusive，improvement /
        conditional-improvement 强制降为 inconclusive，regression/inconclusive 保持。
    返回：{"closure":"grounded"|"closed","external_settlement_count":int,
          "grounded_witnesses":[id...],"proposed_verdict",
          "allowed_max_verdict","capped_verdict","note"}。
    proposed_verdict 非法抛 ValueError。
    """
    return core.closure_check(decision_diff)


if __name__ == "__main__":
    mcp.run()

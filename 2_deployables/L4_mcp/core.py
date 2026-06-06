"""ARBITER-UPRK L4 core logic (pure functions, no MCP dependency).

This module implements only the "deterministic, mechanically-codable subset"
of the ARBITER-UPRK protocol. It does NOT replace human / heterogeneous-model
semantic judgement. Every function here is a plain function and can be unit
tested by importing this module directly.

Identifiers are in English; user-facing docstrings are in Chinese.
"""

from __future__ import annotations

import csv
import math
from datetime import date
from typing import Any


# ---------------------------------------------------------------------------
# Shared parsing helpers
# ---------------------------------------------------------------------------

# load_bearing 真值接受的字面量（小写比较）。"★" 视为承重（核心★）。
_TRUE_TOKENS = {"true", "1", "yes", "是", "★", "核心★", "核心"}


def parse_v_level(raw: Any) -> int:
    """解析 V 等级。

    接受 "V2" / "v2" / "2" 等形式，返回整数等级（0..N）。
    非法或空值返回 -1。
    """
    if raw is None:
        return -1
    s = str(raw).strip()
    if not s:
        return -1
    if s[0] in ("V", "v"):
        s = s[1:]
    s = s.strip()
    try:
        return int(s)
    except ValueError:
        return -1


def parse_load_bearing(raw: Any) -> bool:
    """解析承重真值。接受 true/1/yes/是/★（大小写不敏感）。"""
    if raw is None:
        return False
    s = str(raw).strip().lower()
    if not s:
        return False
    # 原始（未转小写）也比对一次，保留 ★ / 中文。
    raw_s = str(raw).strip()
    return s in _TRUE_TOKENS or raw_s in _TRUE_TOKENS


def _read_csv(path: str) -> list[dict[str, str]]:
    """读 CSV 为 dict 列表。空路径返回空列表。"""
    if not path:
        return []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------------
# 1. typecheck
# ---------------------------------------------------------------------------

def typecheck(claims_csv_path: str, evidence_csv_path: str = "") -> dict:
    """对承重主张做 T1/T3/T4 与出口闸 C1（以及可选 T11）机检。

    仅对 load_bearing 为真的主张机检。返回 blocking / warn 列表与计数。
    verdict 为 "invalid"（存在 blocking）或 "ok"。
    """
    claims = _read_csv(claims_csv_path)
    evidence = _read_csv(evidence_csv_path)

    blocking: list[dict] = []
    warn: list[dict] = []

    speculative = {"推测", "判断"}

    for row in claims:
        if not parse_load_bearing(row.get("load_bearing")):
            continue

        claim_id = (row.get("claim_id") or "").strip()
        epistemic = (row.get("epistemic_status") or "").strip()
        v_level = parse_v_level(row.get("V_level"))
        lay_check = (row.get("lay_check_leaf") or "").strip()
        falsifier = (row.get("falsifier") or "").strip()

        # T1：缺 epistemic_status → blocking
        if not epistemic:
            blocking.append(
                {"rule": "T1", "claim_id": claim_id,
                 "detail": "承重主张缺 epistemic_status（三轴标签不完整）"}
            )

        # T3：epistemic ∈ {推测,判断} 且 V_level ≤ V1 → blocking
        if epistemic in speculative and 0 <= v_level <= 1:
            blocking.append(
                {"rule": "T3", "claim_id": claim_id,
                 "detail": f"禁止推测承重：epistemic={epistemic} 且 V{v_level}≤V1"}
            )

        # T4：V_level < V3 → warn（须补证据或标"依赖信任"）
        if 0 <= v_level < 3:
            warn.append(
                {"rule": "T4", "claim_id": claim_id,
                 "detail": f"承重主张 V{v_level}<V3，须补外部一手证据或显式标注\"依赖信任\""}
            )

        # 出口闸 C1：缺 lay_check_leaf → blocking
        if not lay_check:
            blocking.append(
                {"rule": "C1", "claim_id": claim_id,
                 "detail": "缺 lay_check_leaf（外行可查叶子），出口闸阻断"}
            )
        # 出口闸 C1：缺 falsifier → warn
        if not falsifier:
            warn.append(
                {"rule": "C1", "claim_id": claim_id,
                 "detail": "缺 falsifier（证伪者）"}
            )

    # T11：同一 source_root 出现多条 → warn（不算独立证据）
    if evidence:
        by_root: dict[str, list[str]] = {}
        for ev in evidence:
            root = (ev.get("source_root") or "").strip()
            if not root:
                continue
            by_root.setdefault(root, []).append((ev.get("claim_id") or "").strip())
        for root, claim_ids in by_root.items():
            if len(claim_ids) > 1:
                warn.append(
                    {"rule": "T11", "source_root": root,
                     "claim_ids": claim_ids,
                     "detail": f"source_root={root} 出现 {len(claim_ids)} 条证据，"
                               f"同源不算独立证据"}
                )

    return {
        "blocking": blocking,
        "warn": warn,
        "n_claims": len(claims),
        "n_evidence": len(evidence),
        "verdict": "invalid" if blocking else "ok",
    }


# ---------------------------------------------------------------------------
# 2. exit_ticket
# ---------------------------------------------------------------------------

def exit_ticket(run: dict) -> dict:
    """对一次运行的 6 个硬条件做字段完整性判定（不判语义充分性）。

    任一条件 fail → verdict="invalid"，并在 reasons 中列出。
    note 明确：仅查字段完整性，语义充分性需人/异构模型判断。
    """
    if run is None:
        run = {}

    conditions: list[dict] = []
    reasons: list[str] = []

    def add(cond_id: str, ok: bool, detail: str):
        conditions.append({"id": cond_id, "pass": ok, "detail": detail})
        if not ok:
            reasons.append(f"{cond_id}: {detail}")

    # C1：每条承重主张应有 lay_check_leaf 或 expert_question 或 falsifier 之一
    lb_claims = run.get("load_bearing_claims") or []
    bad_lb = []
    for i, c in enumerate(lb_claims):
        c = c or {}
        has_leaf = bool(str(c.get("lay_check_leaf") or "").strip())
        has_expert = bool(str(c.get("expert_question") or "").strip())
        has_fals = bool(str(c.get("falsifier") or "").strip())
        if not (has_leaf or has_expert or has_fals):
            bad_lb.append(c.get("claim_id", i))
    add("C1_load_bearing_checkable",
        len(bad_lb) == 0,
        "每条承重主张须有 lay_check_leaf/expert_question/falsifier 之一"
        + (f"；缺失：{bad_lb}" if bad_lb else ""))

    # C2：无未解决的 blocking 类型错误
    unresolved = run.get("unresolved_blocking_type_errors") or []
    add("C2_no_unresolved_blocking",
        len(unresolved) == 0,
        "存在未解决的 blocking 类型错误"
        + (f"：{unresolved}" if unresolved else "（无）"))

    # C3：无伪证据标记
    pseudo = run.get("pseudo_evidence_flags") or []
    add("C3_no_pseudo_evidence",
        len(pseudo) == 0,
        "存在伪证据标记"
        + (f"：{pseudo}" if pseudo else "（无）"))

    # C4：每个 next_step 应含 observable, threshold, due
    steps = run.get("next_steps") or []
    bad_steps = []
    for i, s in enumerate(steps):
        s = s or {}
        if not (str(s.get("observable") or "").strip()
                and str(s.get("threshold") or "").strip()
                and str(s.get("due") or "").strip()):
            bad_steps.append(i)
    add("C4_next_steps_complete",
        len(bad_steps) == 0,
        "每个 next_step 须含 observable/threshold/due"
        + (f"；不完整项：{bad_steps}" if bad_steps else ""))

    # C5：每条概率主张应有 resolve_by
    prob = run.get("probabilistic_claims") or []
    bad_prob = []
    for i, p in enumerate(prob):
        p = p or {}
        if not str(p.get("resolve_by") or "").strip():
            bad_prob.append(p.get("claim_id", i))
    add("C5_probabilistic_resolve_by",
        len(bad_prob) == 0,
        "每条概率主张须有 resolve_by"
        + (f"；缺失：{bad_prob}" if bad_prob else ""))

    # C6：ucca_checked 为真
    add("C6_ucca_checked",
        bool(run.get("ucca_checked")),
        "ucca_checked 须为真（未声明不可逆行动审查）")

    verdict = "invalid" if reasons else "valid"
    return {
        "verdict": verdict,
        "conditions": conditions,
        "reasons": reasons,
        "note": "仅查字段完整性，语义充分性需人/异构模型判断",
    }


# ---------------------------------------------------------------------------
# 3. calibration_settle
# ---------------------------------------------------------------------------

def calibration_settle(forecast_p: float, outcome: int) -> dict:
    """结算单条预测：返回 Brier 分数与对数分数。

    校验 0≤p≤1、outcome∈{0,1}；非法抛 ValueError。
    log_score 中 f 截断到 [1e-12, 1-1e-12] 防 log(0)。
    """
    p = float(forecast_p)
    if not (0.0 <= p <= 1.0):
        raise ValueError(f"forecast_p 须在 [0,1]，收到 {forecast_p}")
    if outcome not in (0, 1):
        raise ValueError(f"outcome 须为 0 或 1，收到 {outcome}")

    o = int(outcome)
    brier = (p - o) ** 2

    f = min(max(p, 1e-12), 1.0 - 1e-12)
    log_score = -(o * math.log(f) + (1 - o) * math.log(1.0 - f))

    return {"brier": brier, "log_score": log_score}


# ---------------------------------------------------------------------------
# 4. calibration_scan
# ---------------------------------------------------------------------------

def _is_truthy(raw: Any) -> bool:
    if raw is None:
        return False
    return str(raw).strip().lower() in {"true", "1", "yes", "是"}


def _parse_date(raw: str) -> date | None:
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        return date.fromisoformat(raw)
    except ValueError:
        return None


def calibration_scan(scorecard_csv_path: str, today: str = "") -> dict:
    """扫描记分卡：统计校准欠债、已结算行的平均 Brier 与可靠性分桶。

    calibration_debt = (resolve_by 已过期 或 outcome 已填) 但 settled 不为真 的条数。
    today 空则跳过过期判断，只按 outcome 是否已填。
    可靠性分桶：0-0.2,...,0.8-1.0，每桶给 预测均值 vs 实际频率。
    """
    rows = _read_csv(scorecard_csv_path)
    today_d = _parse_date(today)

    debt = 0
    settled_briers: list[float] = []

    # 五个桶 [0,0.2),[0.2,0.4),[0.4,0.6),[0.6,0.8),[0.8,1.0]（最后一桶含右端 1.0）。
    bucket_bounds = [(0.0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0)]
    bucket_pred: list[list[float]] = [[] for _ in bucket_bounds]
    bucket_out: list[list[float]] = [[] for _ in bucket_bounds]

    for row in rows:
        settled = _is_truthy(row.get("settled"))
        outcome_raw = (row.get("outcome") or "").strip()
        has_outcome = outcome_raw != ""
        resolve_by = _parse_date(row.get("resolve_by") or "")

        overdue = (today_d is not None and resolve_by is not None
                   and resolve_by < today_d)

        # 欠债：到期或已有结果，但尚未结算
        if (overdue or has_outcome) and not settled:
            debt += 1

        if not has_outcome:
            continue

        try:
            o = int(float(outcome_raw))
        except ValueError:
            continue
        if o not in (0, 1):
            continue
        try:
            f = float((row.get("forecast_p") or "").strip())
        except ValueError:
            continue
        if not (0.0 <= f <= 1.0):
            continue

        # 只对已结算行计入平均 Brier 与可靠性桶
        if settled:
            settled_briers.append((f - o) ** 2)
            for idx, (lo, hi) in enumerate(bucket_bounds):
                in_bucket = (lo <= f < hi) or (idx == len(bucket_bounds) - 1 and f == hi)
                if in_bucket:
                    bucket_pred[idx].append(f)
                    bucket_out[idx].append(float(o))
                    break

    mean_brier = (sum(settled_briers) / len(settled_briers)
                  if settled_briers else None)

    reliability_buckets = []
    for idx, (lo, hi) in enumerate(bucket_bounds):
        n = len(bucket_pred[idx])
        reliability_buckets.append({
            "range": f"{lo:.1f}-{hi:.1f}",
            "n": n,
            "mean_forecast": (sum(bucket_pred[idx]) / n) if n else None,
            "observed_freq": (sum(bucket_out[idx]) / n) if n else None,
        })

    return {
        "settled_n": len(settled_briers),
        "debt": debt,
        "mean_brier": mean_brier,
        "reliability_buckets": reliability_buckets,
    }


# ---------------------------------------------------------------------------
# 5. reliability  (Krippendorff alpha + Gwet AC1, nominal data, stdlib only)
# ---------------------------------------------------------------------------

def _normalize_ratings(ratings: list) -> tuple[list[list[Any]], int, int]:
    """规整评分矩阵：每行（条目）一个评判者列表，缺失为 None。

    返回 (matrix, n_items, n_raters)。n_raters 取最长行的列数。
    """
    matrix: list[list[Any]] = []
    n_raters = 0
    for row in (ratings or []):
        cells = list(row) if row is not None else []
        cleaned = [None if (c is None or (isinstance(c, str) and c.strip() == ""))
                   else c for c in cells]
        matrix.append(cleaned)
        n_raters = max(n_raters, len(cleaned))
    return matrix, len(matrix), n_raters


def krippendorff_alpha_nominal(ratings: list) -> float:
    """名义数据的 Krippendorff α。

    α = 1 − Do/De，名义距离 δ(a,b)=0 当 a==b 否则 1。
    采用基于"成对可比单元"的标准 coincidence 计算。
    全一致返回 ~1.0；无成对可比单元返回 float('nan')。
    """
    matrix, _, _ = _normalize_ratings(ratings)

    # 每个条目内的成对（无序对，含每对两个方向，按 Krippendorff 约定计成对）。
    # 构造 coincidence 矩阵 o[c][k]：在同一条目内、成对出现的值对计数（归一化按 m_u-1）。
    o: dict[tuple[Any, Any], float] = {}
    value_set: set[Any] = set()
    total_pairs = 0.0

    for row in matrix:
        vals = [v for v in row if v is not None]
        m_u = len(vals)
        if m_u < 2:
            continue
        for a in vals:
            value_set.add(a)
        # 成对贡献：每个有序对 (a,b), a!=b 同样计入；权重 1/(m_u-1)
        for i in range(m_u):
            for j in range(m_u):
                if i == j:
                    continue
                pair = (vals[i], vals[j])
                o[pair] = o.get(pair, 0.0) + 1.0 / (m_u - 1)
        total_pairs += m_u  # 每个可比单元贡献 m_u 到总数

    if total_pairs == 0:
        return float("nan")

    values = sorted(value_set, key=lambda x: str(x))

    # n_c：值 c 的边际（coincidence 行和）
    n_marg: dict[Any, float] = {c: 0.0 for c in values}
    for (a, b), cnt in o.items():
        n_marg[a] += cnt

    n_total = sum(n_marg.values())  # == total_pairs
    if n_total <= 0:
        return float("nan")

    # 观察不一致 Do：sum over c!=k of o[c][k]，名义 δ=1
    do_num = 0.0
    for (a, b), cnt in o.items():
        if a != b:
            do_num += cnt
    Do = do_num / n_total

    # 期望不一致 De：(1/(n-1)) * sum_{c!=k} n_c*n_k / n
    de_num = 0.0
    for c in values:
        for k in values:
            if c != k:
                de_num += n_marg[c] * n_marg[k]
    if n_total <= 1:
        return float("nan")
    De = de_num / (n_total * (n_total - 1))

    if De == 0:
        # 所有评分同值 → 完美一致
        return 1.0
    return 1.0 - Do / De


def gwet_ac1_nominal(ratings: list) -> float:
    """名义数据的 Gwet AC1（多评判者推广）。

    Pa：平均一致比例（按每条目内成对一致计）。
    Pe = 1/(q−1) · Σ π_k(1−π_k)，q 为类别数，π_k 为类别边际比例。
    AC1 = (Pa − Pe)/(1 − Pe)。
    """
    matrix, _, _ = _normalize_ratings(ratings)

    # Pa：对每个有 m_u>=2 评分的条目，计算成对一致比例，再对条目平均。
    pa_terms: list[float] = []
    # 类别计数（用于边际 π_k）：按"评分次数"统计。
    class_counts: dict[Any, float] = {}
    total_ratings = 0

    for row in matrix:
        vals = [v for v in row if v is not None]
        m_u = len(vals)
        for v in vals:
            class_counts[v] = class_counts.get(v, 0.0) + 1.0
            total_ratings += 1
        if m_u < 2:
            continue
        # 同一条目内成对一致比例
        agree = 0
        total = 0
        for i in range(m_u):
            for j in range(i + 1, m_u):
                total += 1
                if vals[i] == vals[j]:
                    agree += 1
        if total > 0:
            pa_terms.append(agree / total)

    if not pa_terms:
        return float("nan")

    Pa = sum(pa_terms) / len(pa_terms)

    classes = list(class_counts.keys())
    q = len(classes)
    if q <= 1:
        # 仅一个类别：完美一致，AC1 定义为 1.0
        return 1.0

    if total_ratings == 0:
        return float("nan")
    pi = {c: class_counts[c] / total_ratings for c in classes}
    Pe = (1.0 / (q - 1)) * sum(pi[c] * (1.0 - pi[c]) for c in classes)

    if Pe >= 1.0:
        return float("nan")
    return (Pa - Pe) / (1.0 - Pe)


def reliability(ratings: list) -> dict:
    """评判者间一致性：名义数据 Krippendorff α 与 Gwet AC1。

    ratings 为 条目×评判者 的二维列表，缺失用 None/null。
    paradox_flag：观察一致率高但 α 低（一致悖论）→ 提示改读 AC1。
    """
    matrix, n_items, n_raters = _normalize_ratings(ratings)

    alpha = krippendorff_alpha_nominal(ratings)
    ac1 = gwet_ac1_nominal(ratings)

    # 观察一致率（Pa，用于悖论判定）
    pa_terms: list[float] = []
    for row in matrix:
        vals = [v for v in row if v is not None]
        m_u = len(vals)
        if m_u < 2:
            continue
        agree = total = 0
        for i in range(m_u):
            for j in range(i + 1, m_u):
                total += 1
                if vals[i] == vals[j]:
                    agree += 1
        if total > 0:
            pa_terms.append(agree / total)
    observed_agreement = (sum(pa_terms) / len(pa_terms)) if pa_terms else float("nan")

    # 悖论：高一致率（≥0.8）但 α 低（<0.4 且非 nan）
    paradox_flag = bool(
        not math.isnan(observed_agreement)
        and observed_agreement >= 0.8
        and not (isinstance(alpha, float) and math.isnan(alpha))
        and alpha < 0.4
    )

    return {
        "krippendorff_alpha": alpha,
        "gwet_ac1": ac1,
        "n_items": n_items,
        "n_raters": n_raters,
        "paradox_flag": paradox_flag,
        "caveat": "小样本仅作报警，不作精确判决；一致≠独立≠正确",
    }


# ---------------------------------------------------------------------------
# 6. sunset_scan
# ---------------------------------------------------------------------------

def sunset_scan(process_cost_csv_path: str) -> dict:
    """扫描流程成本表，筛出可删除组件候选。

    delete_candidate 规则：overhead_verdict ∈ {excessive,harmful}
    且 decision_changed 为 no/false 且 errors_caught == 0。
    """
    rows = _read_csv(process_cost_csv_path)

    bad_verdicts = {"excessive", "harmful"}
    no_change = {"no", "false", "0", "否"}

    candidates: list[str] = []
    for row in rows:
        verdict = (row.get("overhead_verdict") or "").strip().lower()
        changed = (row.get("decision_changed") or "").strip().lower()
        caught_raw = (row.get("errors_caught") or "").strip()
        try:
            caught = int(float(caught_raw)) if caught_raw else 0
        except ValueError:
            caught = -1  # 不可解析 → 不当作 0，保守不删

        if verdict in bad_verdicts and changed in no_change and caught == 0:
            candidates.append((row.get("component_id") or "").strip())

    return {
        "delete_candidates": candidates,
        "rows_scanned": len(rows),
    }


# ---------------------------------------------------------------------------
# 7. closure_check
# ---------------------------------------------------------------------------

# verdict 秩：越高越乐观。封闭轮的封顶用此秩判断是否需降级。
_VERDICT_RANK = {
    "regression": 0,
    "inconclusive": 1,
    "conditional-improvement": 2,
    "improvement": 3,
}


def closure_check(decision_diff: dict) -> dict:
    """封闭性判据：判定一次版本升级是否"接地"，封闭轮自动给 verdict 封顶。

    接地（grounded）= external_settlements 中至少有 1 个“真见证”：resolved_on
    非空 **且** changed_decision 为真（既被现实结算过、又真的改变了某个决策）。
    仅有 resolved_on 日期不算见证——否则任意日期字符串即可把封闭轮洗成接地，
    整条反“缸中之脑”红线会被一个字符串绕过。封闭（closed）轮的“改进”一律
    降为 inconclusive，防止退化成内部空转。

    decision_diff 期望字段：
      version：str（可选）；
      external_settlements：list[dict]，每个
        {id:str, resolved_on:str("" 表示未 resolve),
         changed_decision:bool(可选), outcome:可选}；
      proposed_verdict：必填，取值 ∈
        {"improvement","conditional-improvement","inconclusive","regression"}，
        非法抛 ValueError。

    封顶逻辑：
      grounded（非封闭）：allowed_max_verdict="improvement"，capped_verdict 不动；
      closed（封闭）：allowed_max_verdict="inconclusive"，若 proposed 秩 >1
        （improvement / conditional-improvement）则封顶为 inconclusive，
        否则保持（regression、inconclusive 不动）。
    """
    if decision_diff is None:
        decision_diff = {}

    proposed_verdict = decision_diff.get("proposed_verdict")
    if proposed_verdict not in _VERDICT_RANK:
        raise ValueError(
            f"proposed_verdict 须 ∈ {sorted(_VERDICT_RANK)}，收到 {proposed_verdict!r}"
        )

    external_settlements = decision_diff.get("external_settlements") or []

    # 真见证 = resolved_on 非空 且 changed_decision 为真。仅有日期不算见证：
    # 否则任意 {resolved_on:"2026-..."} 即可伪造接地，机检点会被一个字符串绕过。
    def _is_witness(s):
        s = s or {}
        resolved = str(s.get("resolved_on") or "").strip()
        return bool(resolved) and s.get("changed_decision") is True

    witnesses = [s for s in external_settlements if _is_witness(s)]
    grounded = len(witnesses) >= 1

    if grounded:
        allowed_max_verdict = "improvement"
        capped_verdict = proposed_verdict
    else:
        allowed_max_verdict = "inconclusive"
        if _VERDICT_RANK[proposed_verdict] > _VERDICT_RANK["inconclusive"]:
            capped_verdict = "inconclusive"
        else:
            capped_verdict = proposed_verdict

    return {
        "closure": "grounded" if grounded else "closed",
        "external_settlement_count": len(external_settlements),
        "grounded_witnesses": [w["id"] for w in witnesses],
        "proposed_verdict": proposed_verdict,
        "allowed_max_verdict": allowed_max_verdict,
        "capped_verdict": capped_verdict,
        "note": "封闭轮的'改进'一律降为 inconclusive；非封闭需≥1个已 resolve 的外部结算"
                "见证，且每轮都要重新见证（非一次性证明）。",
    }

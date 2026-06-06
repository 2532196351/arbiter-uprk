"""ARBITER-UPRK core 纯函数烟雾测试。

直接 import core（不依赖 mcp 包），用构造数据断言每个函数的关键行为。
全部断言通过则打印 ALL PASS。
运行：python3 test_smoke.py
"""

from __future__ import annotations

import csv
import math
import os
import tempfile

import core


def _write_csv(rows: list[dict], fieldnames: list[str]) -> str:
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return path


# ---------------------------------------------------------------------------
# parsing helpers
# ---------------------------------------------------------------------------

def test_parsers():
    assert core.parse_v_level("V2") == 2
    assert core.parse_v_level("v3") == 3
    assert core.parse_v_level("1") == 1
    assert core.parse_v_level("") == -1
    assert core.parse_v_level("xx") == -1
    assert core.parse_v_level(None) == -1

    for t in ("true", "1", "yes", "是", "★"):
        assert core.parse_load_bearing(t) is True, t
    assert core.parse_load_bearing("no") is False
    assert core.parse_load_bearing("") is False
    print("  [ok] parsers")


# ---------------------------------------------------------------------------
# 1. typecheck
# ---------------------------------------------------------------------------

def test_typecheck_t3_blocking():
    claims = _write_csv(
        [{
            "claim_id": "c1", "epistemic_status": "推测", "V_level": "V1",
            "load_bearing": "true", "lay_check_leaf": "查后台导出",
            "falsifier": "复测超阈即假",
        }],
        ["claim_id", "epistemic_status", "V_level", "load_bearing",
         "lay_check_leaf", "falsifier"],
    )
    res = core.typecheck(claims)
    os.unlink(claims)
    rules = {b["rule"] for b in res["blocking"]}
    assert "T3" in rules, f"T3 应命中，得到 {rules}"
    assert res["verdict"] == "invalid"
    assert res["n_claims"] == 1
    # T4 应作为 warn 命中（V1 < V3）
    assert any(w["rule"] == "T4" for w in res["warn"])
    print("  [ok] typecheck T3 blocking")


def test_typecheck_clean_ok():
    claims = _write_csv(
        [{
            "claim_id": "c2", "epistemic_status": "数据", "V_level": "V3",
            "load_bearing": "★", "lay_check_leaf": "外行可查叶子",
            "falsifier": "P99>200ms 即证伪",
        }],
        ["claim_id", "epistemic_status", "V_level", "load_bearing",
         "lay_check_leaf", "falsifier"],
    )
    res = core.typecheck(claims)
    os.unlink(claims)
    assert res["blocking"] == [], f"应无 blocking，得到 {res['blocking']}"
    assert res["verdict"] == "ok"
    print("  [ok] typecheck clean ok")


def test_typecheck_missing_leaf_and_epistemic():
    claims = _write_csv(
        [{
            "claim_id": "c3", "epistemic_status": "", "V_level": "V0",
            "load_bearing": "1", "lay_check_leaf": "", "falsifier": "",
        }],
        ["claim_id", "epistemic_status", "V_level", "load_bearing",
         "lay_check_leaf", "falsifier"],
    )
    res = core.typecheck(claims)
    os.unlink(claims)
    rules = {b["rule"] for b in res["blocking"]}
    assert "T1" in rules  # 缺 epistemic_status
    assert "C1" in rules  # 缺 lay_check_leaf
    assert any(w["rule"] == "C1" for w in res["warn"])  # 缺 falsifier
    print("  [ok] typecheck missing leaf + epistemic")


def test_typecheck_t11_evidence():
    claims = _write_csv(
        [{
            "claim_id": "c4", "epistemic_status": "数据", "V_level": "V3",
            "load_bearing": "true", "lay_check_leaf": "x", "falsifier": "y",
        }],
        ["claim_id", "epistemic_status", "V_level", "load_bearing",
         "lay_check_leaf", "falsifier"],
    )
    evidence = _write_csv(
        [
            {"evidence_id": "e1", "claim_id": "c4", "source_root": "root-A"},
            {"evidence_id": "e2", "claim_id": "c4", "source_root": "root-A"},
        ],
        ["evidence_id", "claim_id", "source_root"],
    )
    res = core.typecheck(claims, evidence)
    os.unlink(claims)
    os.unlink(evidence)
    assert any(w["rule"] == "T11" for w in res["warn"]), "T11 同源应报警"
    assert res["n_evidence"] == 2
    print("  [ok] typecheck T11 same-source evidence")


def test_typecheck_skips_non_load_bearing():
    claims = _write_csv(
        [{
            "claim_id": "c5", "epistemic_status": "", "V_level": "",
            "load_bearing": "no", "lay_check_leaf": "", "falsifier": "",
        }],
        ["claim_id", "epistemic_status", "V_level", "load_bearing",
         "lay_check_leaf", "falsifier"],
    )
    res = core.typecheck(claims)
    os.unlink(claims)
    assert res["blocking"] == [] and res["warn"] == [], "非承重主张应被跳过"
    print("  [ok] typecheck skips non-load-bearing")


# ---------------------------------------------------------------------------
# 2. exit_ticket
# ---------------------------------------------------------------------------

def test_exit_ticket_valid():
    run = {
        "load_bearing_claims": [{"claim_id": "c1", "lay_check_leaf": "查导出"}],
        "unresolved_blocking_type_errors": [],
        "pseudo_evidence_flags": [],
        "next_steps": [{"observable": "退货率", "threshold": "<3%", "due": "2026-07-15"}],
        "probabilistic_claims": [{"claim_id": "c1", "resolve_by": "2026-07-15"}],
        "ucca_checked": True,
    }
    res = core.exit_ticket(run)
    assert res["verdict"] == "valid", res["reasons"]
    assert res["reasons"] == []
    assert "字段完整性" in res["note"]
    print("  [ok] exit_ticket valid")


def test_exit_ticket_invalid():
    run = {
        "load_bearing_claims": [{"claim_id": "c1"}],  # 三者皆缺 → fail
        "unresolved_blocking_type_errors": ["T4-c1"],  # → fail
        "pseudo_evidence_flags": [],
        "next_steps": [{"observable": "退货率"}],  # 缺 threshold/due → fail
        "probabilistic_claims": [{"claim_id": "c1"}],  # 缺 resolve_by → fail
        "ucca_checked": False,  # → fail
    }
    res = core.exit_ticket(run)
    assert res["verdict"] == "invalid"
    failed = {c["id"] for c in res["conditions"] if not c["pass"]}
    assert "C1_load_bearing_checkable" in failed
    assert "C2_no_unresolved_blocking" in failed
    assert "C4_next_steps_complete" in failed
    assert "C5_probabilistic_resolve_by" in failed
    assert "C6_ucca_checked" in failed
    assert len(res["reasons"]) >= 5
    print("  [ok] exit_ticket invalid")


# ---------------------------------------------------------------------------
# 3. calibration_settle
# ---------------------------------------------------------------------------

def test_calibration_settle():
    r = core.calibration_settle(0.8, 1)
    assert abs(r["brier"] - 0.04) < 1e-12, r["brier"]
    assert abs(r["log_score"] - (-math.log(0.8))) < 1e-12, r["log_score"]

    r0 = core.calibration_settle(0.2, 0)
    assert abs(r0["brier"] - 0.04) < 1e-12

    # 防 log(0)
    redge = core.calibration_settle(0.0, 1)
    assert redge["log_score"] > 0 and math.isfinite(redge["log_score"])

    for bad in [(-0.1, 1), (1.1, 0)]:
        try:
            core.calibration_settle(*bad)
            assert False, f"应抛 ValueError: {bad}"
        except ValueError:
            pass
    try:
        core.calibration_settle(0.5, 2)
        assert False, "outcome=2 应抛 ValueError"
    except ValueError:
        pass
    print("  [ok] calibration_settle")


# ---------------------------------------------------------------------------
# 4. calibration_scan
# ---------------------------------------------------------------------------

def test_calibration_scan():
    rows = [
        # 已结算、有结果
        {"claim_id": "c1", "forecast_p": "0.9", "resolve_by": "2026-01-01",
         "outcome": "1", "settled": "true"},
        {"claim_id": "c2", "forecast_p": "0.1", "resolve_by": "2026-01-01",
         "outcome": "0", "settled": "true"},
        # 已过期但未结算 → debt
        {"claim_id": "c3", "forecast_p": "0.5", "resolve_by": "2026-01-01",
         "outcome": "", "settled": "false"},
        # 有结果但未结算 → debt
        {"claim_id": "c4", "forecast_p": "0.7", "resolve_by": "2030-01-01",
         "outcome": "1", "settled": "no"},
    ]
    path = _write_csv(
        rows,
        ["claim_id", "forecast_p", "resolve_by", "outcome", "settled"],
    )
    res = core.calibration_scan(path, today="2026-06-06")
    os.unlink(path)
    assert res["settled_n"] == 2, res
    assert res["debt"] == 2, res
    # c1: (0.9-1)^2=0.01 ; c2: (0.1-0)^2=0.01 → mean 0.01
    assert abs(res["mean_brier"] - 0.01) < 1e-12, res["mean_brier"]
    assert len(res["reliability_buckets"]) == 5
    # 0.8-1.0 桶含 c1，0.0-0.2 桶含 c2
    last = res["reliability_buckets"][-1]
    assert last["n"] == 1 and abs(last["mean_forecast"] - 0.9) < 1e-12
    print("  [ok] calibration_scan")


# ---------------------------------------------------------------------------
# 5. reliability
# ---------------------------------------------------------------------------

def test_reliability_perfect_agreement():
    ratings = [["A", "A", "A"], ["B", "B", "B"], ["A", "A", "A"]]
    res = core.reliability(ratings)
    assert abs(res["krippendorff_alpha"] - 1.0) < 1e-9, res["krippendorff_alpha"]
    assert abs(res["gwet_ac1"] - 1.0) < 1e-9, res["gwet_ac1"]
    assert res["n_items"] == 3 and res["n_raters"] == 3
    assert res["paradox_flag"] is False
    print("  [ok] reliability perfect agreement (alpha~1)")


def test_reliability_disagreement_lower():
    # 完全随机式分歧 → alpha 应明显 < 1
    ratings = [["A", "B"], ["B", "A"], ["A", "B"], ["B", "A"]]
    res = core.reliability(ratings)
    assert res["krippendorff_alpha"] < 0.5, res["krippendorff_alpha"]
    print("  [ok] reliability disagreement -> low alpha")


def test_reliability_paradox():
    # 高边际不平衡 + 高观察一致 → AC1 高、alpha 可能低（悖论）
    # 大量条目全评 "A"，少量分歧
    ratings = [["A", "A"]] * 9 + [["A", "B"]]
    res = core.reliability(ratings)
    assert res["gwet_ac1"] > res["krippendorff_alpha"], (
        res["gwet_ac1"], res["krippendorff_alpha"])
    # 观察一致率高
    print(f"  [ok] reliability paradox (ac1={res['gwet_ac1']:.3f} "
          f"alpha={res['krippendorff_alpha']:.3f} paradox={res['paradox_flag']})")


def test_reliability_missing_values():
    ratings = [["A", "A", None], ["B", None, "B"], ["A", "A", "A"]]
    res = core.reliability(ratings)
    assert math.isfinite(res["krippendorff_alpha"])
    assert abs(res["krippendorff_alpha"] - 1.0) < 1e-9
    print("  [ok] reliability handles missing values")


# ---------------------------------------------------------------------------
# 6. sunset_scan
# ---------------------------------------------------------------------------

def test_sunset_scan():
    rows = [
        # 候选：excessive + no + 0
        {"component_id": "comp1", "overhead_verdict": "excessive",
         "decision_changed": "no", "errors_caught": "0"},
        # 候选：harmful + false + 0
        {"component_id": "comp2", "overhead_verdict": "harmful",
         "decision_changed": "false", "errors_caught": "0"},
        # 非候选：抓到过错误
        {"component_id": "comp3", "overhead_verdict": "excessive",
         "decision_changed": "no", "errors_caught": "2"},
        # 非候选：改变了决策
        {"component_id": "comp4", "overhead_verdict": "harmful",
         "decision_changed": "yes", "errors_caught": "0"},
        # 非候选：开销可接受
        {"component_id": "comp5", "overhead_verdict": "acceptable",
         "decision_changed": "no", "errors_caught": "0"},
    ]
    path = _write_csv(
        rows,
        ["component_id", "overhead_verdict", "decision_changed", "errors_caught"],
    )
    res = core.sunset_scan(path)
    os.unlink(path)
    assert res["delete_candidates"] == ["comp1", "comp2"], res["delete_candidates"]
    assert res["rows_scanned"] == 5
    print("  [ok] sunset_scan")


# ---------------------------------------------------------------------------
# 7. closure_check
# ---------------------------------------------------------------------------

def test_closure_check_closed_caps_improvement():
    # 封闭：全部 resolved_on="" 且 proposed=improvement → closed，封顶为 inconclusive
    diff = {
        "version": "v9",
        "external_settlements": [
            {"id": "s1", "resolved_on": ""},
            {"id": "s2", "resolved_on": ""},
        ],
        "proposed_verdict": "improvement",
    }
    res = core.closure_check(diff)
    assert res["closure"] == "closed", res
    assert res["capped_verdict"] == "inconclusive", res
    assert res["allowed_max_verdict"] == "inconclusive"
    assert res["grounded_witnesses"] == []
    assert res["external_settlement_count"] == 2
    print("  [ok] closure_check closed caps improvement")


def test_closure_check_grounded_keeps_verdict():
    # 接地：含 1 个 resolved_on 非空 + proposed=conditional-improvement → 不动
    diff = {
        "external_settlements": [
            {"id": "s1", "resolved_on": ""},
            {"id": "s2", "resolved_on": "2026-05-01", "changed_decision": True},
        ],
        "proposed_verdict": "conditional-improvement",
    }
    res = core.closure_check(diff)
    assert res["closure"] == "grounded", res
    assert res["capped_verdict"] == "conditional-improvement", res
    assert res["allowed_max_verdict"] == "improvement"
    assert res["grounded_witnesses"] == ["s2"]
    print("  [ok] closure_check grounded keeps verdict")


def test_closure_check_closed_keeps_regression():
    # 封闭但 proposed=regression → 保持 regression（不上提）
    diff = {
        "external_settlements": [{"id": "s1", "resolved_on": ""}],
        "proposed_verdict": "regression",
    }
    res = core.closure_check(diff)
    assert res["closure"] == "closed", res
    assert res["capped_verdict"] == "regression", res
    # 非法 verdict 抛 ValueError
    try:
        core.closure_check({"proposed_verdict": "great"})
        assert False, "非法 proposed_verdict 应抛 ValueError"
    except ValueError:
        pass
    print("  [ok] closure_check closed keeps regression")


def test_closure_check_resolved_only_is_not_witness():
    # 回归(T1)：仅 resolved_on 非空、缺/否 changed_decision → 不算见证 → closed
    diff = {
        "external_settlements": [{"id": "fake", "resolved_on": "2026-05-01"}],
        "proposed_verdict": "improvement",
    }
    res = core.closure_check(diff)
    assert res["closure"] == "closed", res
    assert res["capped_verdict"] == "inconclusive", res
    assert res["grounded_witnesses"] == [], res
    diff2 = {
        "external_settlements": [
            {"id": "f2", "resolved_on": "2026-05-01", "changed_decision": False}
        ],
        "proposed_verdict": "improvement",
    }
    assert core.closure_check(diff2)["closure"] == "closed"
    print("  [ok] closure_check resolved_on alone is NOT a witness (T1 regression)")


# ---------------------------------------------------------------------------
# runner
# ---------------------------------------------------------------------------

def main():
    tests = [
        test_parsers,
        test_typecheck_t3_blocking,
        test_typecheck_clean_ok,
        test_typecheck_missing_leaf_and_epistemic,
        test_typecheck_t11_evidence,
        test_typecheck_skips_non_load_bearing,
        test_exit_ticket_valid,
        test_exit_ticket_invalid,
        test_calibration_settle,
        test_calibration_scan,
        test_reliability_perfect_agreement,
        test_reliability_disagreement_lower,
        test_reliability_paradox,
        test_reliability_missing_values,
        test_sunset_scan,
        test_closure_check_closed_caps_improvement,
        test_closure_check_grounded_keeps_verdict,
        test_closure_check_closed_keeps_regression,
        test_closure_check_resolved_only_is_not_witness,
    ]
    for t in tests:
        t()
    print("ALL PASS")


if __name__ == "__main__":
    main()

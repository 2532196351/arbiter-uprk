#!/usr/bin/env python3
"""ARBITER-UPRK 确定性 lint —— 机检 T3/T4/T11 与出口闸字段完整性。

只检查"字段是否在"，不检查"语义是否充分"——后者仍需人或异构模型判断。
用法:
    python typecheck.py claims.csv [evidence.csv]

claims.csv 期望列(子集即可):
    claim_id,text,epistemic_status,V_level,load_bearing,lay_check_leaf,falsifier
evidence.csv(可选)期望列:
    evidence_id,claim_id,source_root
"""
import csv, sys

SPEC = {"推测", "判断"}            # T3 关注的低保障地位
def vnum(v):
    v = (v or "").strip().upper().lstrip("V")
    return int(v) if v.isdigit() else -1

def truthy(x):
    return (x or "").strip().lower() in {"true", "1", "yes", "y", "是", "★"}

def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    claims = load(sys.argv[1])
    evid = load(sys.argv[2]) if len(sys.argv) > 2 else []
    blocking, warn = [], []

    for r in claims:
        cid = r.get("claim_id", "?")
        lb = truthy(r.get("load_bearing"))
        if not lb:
            continue
        status = (r.get("epistemic_status") or "").strip()
        v = vnum(r.get("V_level"))
        # T3: 推测/判断且 V<=1 不得承重
        if status in SPEC and v <= 1:
            blocking.append(f"[T3] {cid}: 承重★主张为'{status}'且 V{v}≤V1，不得承担核心承重（升级证据或降承重）。")
        # T4: 核心承重须 >=V3
        if v < 3:
            warn.append(f"[T4] {cid}: 承重★主张仅 V{v if v>=0 else '?'}<V3，未达外部核实；须补证据或显式标'依赖信任'。")
        # 出口闸 C1: 承重主张必须有外行可查叶子 + 证伪者
        if not (r.get("lay_check_leaf") or "").strip():
            blocking.append(f"[ExitTicket C1] {cid}: 承重★主张缺 lay_check_leaf（外行可查的叶子）。")
        if not (r.get("falsifier") or "").strip():
            warn.append(f"[ExitTicket C1] {cid}: 承重★主张缺 falsifier（最便宜的证伪者）。")
        # T1: 标签完整性
        if not status:
            blocking.append(f"[T1] {cid}: 承重★主张缺 epistemic_status 标签。")

    # T11: 证据同源 → 不算独立
    roots = {}
    for e in evid:
        root = (e.get("source_root") or "").strip()
        if not root:
            continue
        roots.setdefault(root, []).append(e.get("evidence_id", "?"))
    for root, ids in roots.items():
        if len(ids) > 1:
            warn.append(f"[T11] 证据 {', '.join(ids)} 共享 source_root='{root}'，不算独立证据，勿据此造共识。")

    print(f"=== ARBITER-UPRK typecheck: {len(claims)} claims, {len(evid)} evidence ===")
    print(f"\nBLOCKING ({len(blocking)})  —— 未解决则出口闸判 run invalid：")
    for b in blocking: print("  " + b)
    if not blocking: print("  （无）")
    print(f"\nWARN ({len(warn)}):")
    for w in warn: print("  " + w)
    if not warn: print("  （无）")
    sys.exit(1 if blocking else 0)

if __name__ == "__main__":
    main()

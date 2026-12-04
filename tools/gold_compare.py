"""Compare Round 2 annotations against Team-Gold and compute QC 2 Release/Hold/Rework decision."""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import iaa_video as iaa

CLIP_OWNERS = {
    "c03": "Nguyen Huy Vuong",
    "c04": "Nguyen Huy Vuong",
    "c05": "Trinh Duc Manh",
    "c06": "Trinh Duc Manh",
    "c07": "Nguyen The Phach",
    "c08": "Nguyen The Phach",
    "c09": "La Thai Hoa",
    "c10": "Phan Le Hoang Phuc",
}


def f1_to_rubric_points(f1: float) -> float:
    """Rubric scale (13 pts max): <=0.50 -> 0, >=0.85 -> 13, linear between."""
    if f1 <= 0.50:
        return 0.0
    if f1 >= 0.85:
        return 13.0
    return (f1 - 0.50) / (0.85 - 0.50) * 13.0


def evaluate_gold(export_dir: Path, clips: list[str], annotators: list[str]) -> dict:
    print(f"=== TEAM-GOLD COMPARISON ({clips}, annotators={annotators}) ===")
    per_ann = {}
    all_f1, all_kap, all_idsw = [], [], []
    for ann in annotators:
        f1s, kaps, idsws = [], [], []
        clip_details = []
        for cid in clips:
            ax = export_dir / f"bfts_{cid}_{ann}_v1.xml"
            gx = export_dir / f"bfts_{cid}_gold.xml"
            res = iaa.compare_pair(ax, gx)
            f1s.append(res["f1"])
            kaps.append(res["kappa"])
            idsws.append(res["id_switch"])
            clip_details.append(f"{cid}:F1={res['f1']:.3f}")
        mf1 = float(np.mean(f1s))
        mkap = float(np.mean(kaps))
        sidsw = int(sum(idsws))
        pts13 = f1_to_rubric_points(mf1)
        all_f1.append(mf1)
        all_kap.append(mkap)
        all_idsw.append(sidsw)
        per_ann[ann] = {"f1": mf1, "kappa": mkap, "id_switch": sidsw, "pts13": pts13}
        print(
            f"  {ann:8s} | F1={mf1:.3f} ({', '.join(clip_details)}) | Kappa={mkap:.3f} "
            f"| ID_sw={sidsw} | Rubric={pts13:.1f}/13.0"
        )
    team_f1 = float(np.mean(all_f1))
    team_kap = float(np.mean(all_kap))
    team_pts = f1_to_rubric_points(team_f1)
    print("-" * 72)
    print(
        f"  TEAM AVG | F1={team_f1:.3f} | Kappa={team_kap:.3f} | ID_sw={sum(all_idsw)} "
        f"| Gold Score={team_pts:.1f}/13.0"
    )
    return {
        "per_annotator": per_ann,
        "team_f1": team_f1,
        "team_kappa": team_kap,
        "team_id_switch": int(sum(all_idsw)),
        "team_score_13": team_pts,
    }


def evaluate_qc2(qc2_path: Path, sources_path: Path) -> dict:
    with qc2_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    label_rows = [r for r in rows if r.get("class", "").strip() != "dataset"]
    qcd_rows = [r for r in rows if r.get("class", "").strip() == "dataset"]

    sev_counts = Counter(r.get("severity", "").strip().lower() for r in rows)
    qcd_err_cnt = sum(
        1 for r in rows
        if r.get("error_code", "").strip().upper().startswith("QCD-")
        and r.get("severity", "").strip().lower() != "ok"
    )
    qcd25_missing = sum(
        1 for r in rows
        if r.get("error_code", "").strip().upper() == "QCD-25"
        and r.get("severity", "").strip().lower() == "nang"
    )

    # Check self-review rule in description "[Reviewer: ...]"
    self_reviews = []
    for r in label_rows:
        cid = r.get("clip", "").strip()
        owner = CLIP_OWNERS.get(cid, "")
        desc = r.get("description", "")
        if owner and f"Reviewer: {owner}" in desc:
            self_reviews.append(r["sample_id"])

    n_labels = len(label_rows)
    n_nang = sev_counts["nang"]
    n_chinh = sev_counts["chinh"]
    n_nhe = sev_counts["nhe"]
    chinh_pct = (n_chinh / n_labels * 100.0) if n_labels else 0.0

    # Sources license validity check
    with sources_path.open("r", encoding="utf-8-sig", newline="") as f:
        src_rows = list(csv.DictReader(f))
    missing_src = [r["clip_id"] for r in src_rows if not r.get("licence_or_consent", "").strip()]

    # Mục 7 Decision Tree (evaluated in exact order)
    if n_labels < 60:
        decision = "Hold (Sample < 60)"
        reason = f"Only {n_labels} label samples (< 60 required)"
    elif qcd25_missing > 0 or missing_src:
        decision = "Hold"
        reason = f"Missing source license QCD-25 ({missing_src})"
    elif n_nang > 0:
        decision = "Rework"
        reason = f"{n_nang} critical error(s) (severity=nang)"
    elif chinh_pct > 5.0:
        decision = "Rework"
        reason = f"Major error rate {chinh_pct:.2f}% > 5.0% threshold"
    else:
        decision = "Release"
        reason = f"{n_labels} samples (>=60), 0 nang, {n_chinh} chinh ({chinh_pct:.2f}% <= 5.0%), {n_nhe} nhe, 0 pending Hold"

    print(f"\n=== QC2 AUDIT ({qc2_path.name}) ===")
    print(
        f"  Label samples: {n_labels} (>=60: {'PASS' if n_labels >= 60 else 'FAIL'}) "
        f"| Dataset QCD rows: {len(qcd_rows)} | Self-reviews: {len(self_reviews)}"
    )
    print(
        f"  Severity: ok={sev_counts['ok']}, nang={n_nang}, chinh={n_chinh} ({chinh_pct:.2f}%), "
        f"nhe={n_nhe} | Active QCD errors={qcd_err_cnt}"
    )
    print(f"  Decision : {decision} -- {reason}")
    return {
        "n_labels": n_labels,
        "n_nang": n_nang,
        "n_chinh": n_chinh,
        "chinh_pct": chinh_pct,
        "n_nhe": n_nhe,
        "qcd_errors": qcd_err_cnt,
        "self_reviews": self_reviews,
        "decision": decision,
        "reason": reason,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Compare R2 vs Team-Gold and run QC 2 decision audit.")
    ap.add_argument("--export-dir", type=Path, default=Path("cvat_export"))
    ap.add_argument("--qc2", type=Path, default=Path("qc2_sheet.csv"))
    ap.add_argument("--sources", type=Path, default=Path("sources.csv"))
    args = ap.parse_args()

    g_res = evaluate_gold(args.export_dir, ["c01", "c02"], ["hoa", "phuc", "phach"])
    q_res = evaluate_qc2(args.qc2, args.sources)
    if g_res["team_score_13"] < 13.0 or q_res["decision"] != "Release" or q_res["self_reviews"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

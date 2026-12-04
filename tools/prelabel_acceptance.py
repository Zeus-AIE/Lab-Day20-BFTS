"""Evaluate pre-label acceptance rate (Accept / Edit / Delete / Missed / ID-switch) on Task 2 clip c03."""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import iaa_video as iaa


def _track_obs_map(xml_path: Path) -> dict[int, list[iaa.ShapeObs]]:
    by_frame = iaa.parse_cvat_video_xml(xml_path)
    tracks: dict[int, list[iaa.ShapeObs]] = defaultdict(list)
    for f in sorted(by_frame.keys()):
        for obs in by_frame[f]:
            tracks[obs.track_id].append(obs)
    return dict(tracks)


def _match_track_iou(pre_obs: list[iaa.ShapeObs], gt_tracks: dict[int, list[iaa.ShapeObs]]) -> list[tuple[int, float, float, float]]:
    """Return sorted [(gt_tid, mean_iou, mean_px_dev, attr_agree)] for matching label."""
    lbl = pre_obs[0].label
    pre_by_f = {o.frame: o for o in pre_obs}
    results = []
    for gtid, gobs in gt_tracks.items():
        if gobs[0].label != lbl:
            continue
        gt_by_f = {o.frame: o for o in gobs}
        common = sorted(set(pre_by_f) & set(gt_by_f))
        if not common:
            continue
        ious, px_devs, attr_hits = [], [], []
        for f in common:
            po, go = pre_by_f[f], gt_by_f[f]
            ious.append(iaa.mask_iou(iaa.rasterize_shape(po), iaa.rasterize_shape(go)))
            if po.shape_type == "polyline":
                px_devs.append(iaa.polyline_deviation_px(po.points, go.points))
            attr_hits.append(1.0 if iaa.attr_signature(po) == iaa.attr_signature(go) else 0.0)
        mean_iou = float(np.mean(ious))
        if mean_iou >= 0.35 or (px_devs and float(np.mean(px_devs)) <= 12.0):
            results.append((
                gtid,
                mean_iou,
                float(np.mean(px_devs)) if px_devs else 0.0,
                float(np.mean(attr_hits)),
            ))
    results.sort(key=lambda x: (-x[1], x[2]))
    return results


def evaluate_prelabel(pre_xml: Path, clean_xml: Path) -> dict:
    pre_tracks = _track_obs_map(pre_xml)
    clean_tracks = _track_obs_map(clean_xml)

    rows = []
    matched_gt_ids: set[int] = set()
    gt_to_pre: dict[int, list[int]] = defaultdict(list)

    for ptid in sorted(pre_tracks):
        pobs = pre_tracks[ptid]
        lbl = pobs[0].label
        f0, f1 = pobs[0].frame + 1, pobs[-1].frame + 1
        matches = _match_track_iou(pobs, clean_tracks)
        if not matches or len(pobs) <= 2:
            decision = "Delete (Xoa)"
            best_gt = None
            cov = 0.0
            iou = 0.0
            px = 0.0
            attr_acc = 0.0
        else:
            best_gt, iou, px, attr_acc = matches[0]
            matched_gt_ids.add(best_gt)
            gt_to_pre[best_gt].append(ptid)
            gt_len = len(clean_tracks[best_gt])
            cov = len(pobs) / max(1, gt_len)
            # Accept if geometry & frame coverage & attribute agreement all pass strict threshold
            if cov >= 0.85 and iou >= 0.72 and attr_acc >= 0.85 and (pobs[0].shape_type != "polyline" or px <= 4.5):
                decision = "Accept (Giu)"
            else:
                decision = "Edit (Sua)"
        rows.append({
            "pre_tid": ptid,
            "label": lbl,
            "frames": f"f{f0:03d}-f{f1:03d} ({len(pobs)}f)",
            "decision": decision,
            "matched_gt": best_gt,
            "iou": iou,
            "px_dev": px,
            "attr_acc": attr_acc,
        })

    # Count prelabel tracks merged into same clean GT track -> ID switches
    id_switches = sum(max(0, len(pids) - 1) for pids in gt_to_pre.values())
    missed = [gtid for gtid in sorted(clean_tracks) if gtid not in matched_gt_ids]

    accept_n = sum(1 for r in rows if r["decision"].startswith("Accept"))
    edit_n = sum(1 for r in rows if r["decision"].startswith("Edit"))
    del_n = sum(1 for r in rows if r["decision"].startswith("Delete"))
    tot = len(rows)

    print(f"=== PRELABEL ACCEPTANCE ({pre_xml.name} vs {clean_xml.name}) ===")
    for r in rows:
        gt_s = f"GT T{r['matched_gt']:02d}" if r["matched_gt"] is not None else "-"
        print(
            f"  T{r['pre_tid']:02d} | {r['label']:10s} | {r['frames']:16s} | {r['decision']:13s} "
            f"| match={gt_s:6s} IoU={r['iou']:.2f} dev={r['px_dev']:4.1f}px attr={r['attr_acc']*100:3.0f}%"
        )
    print("-" * 72)
    print(
        f"Total prelabel tracks: {tot} | Accept: {accept_n} ({accept_n/tot*100:.1f}%) "
        f"| Edit: {edit_n} ({edit_n/tot*100:.1f}%) | Delete: {del_n} ({del_n/tot*100:.1f}%) "
        f"| Usable (Accept+Edit): {(accept_n+edit_n)/tot*100:.1f}%"
    )
    print(f"ID switches merged: {id_switches} | Missed GT tracks: {len(missed)} ({['T'+f'{g:02d}' for g in missed]})")

    return {
        "total": tot,
        "accept": accept_n,
        "edit": edit_n,
        "delete": del_n,
        "id_switches": id_switches,
        "missed": missed,
        "rows": rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate Task 2 pre-label acceptance on c03.")
    ap.add_argument("--pre", type=Path, default=Path("cvat_export/prelabel/bfts_c03_prelabel.xml"))
    ap.add_argument("--clean", type=Path, default=Path("cvat_export/bfts_c03_vuong.xml"))
    args = ap.parse_args()
    evaluate_prelabel(args.pre, args.clean)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

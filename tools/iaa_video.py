"""Compute video annotation Inter-Annotator Agreement (IAA) from CVAT for video 1.1 XMLs.

Metrics (per Lab Day 20 / iaa_report.md):
  1. F1 (IoU >= 0.5) per pair and per class
  2. Polyline deviation (px, symmetric point-to-segment distance)
  3. Cohen's Kappa on matched attributes
  4. ID Switch (pairwise track-ID mapping switches across frames)
  5. Flicker (attribute A->B->A oscillation across consecutive frames)
"""

from __future__ import annotations

import argparse
import itertools
import math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

IMG_W = 1280
IMG_H = 720
POLYLINE_MASK_THICKNESS = 20  # px buffer for polyline IoU >= 0.5 matching


@dataclass
class ShapeObs:
    track_id: int
    label: str
    shape_type: str  # "polygon" | "polyline" | "box"
    frame: int
    points: np.ndarray  # (N, 2) float32
    occluded: bool
    attrs: dict[str, str] = field(default_factory=dict)


def parse_cvat_video_xml(xml_path: Path) -> dict[int, list[ShapeObs]]:
    """Return {frame_idx: [ShapeObs, ...]} skipping outside='1'."""
    root = ET.parse(xml_path).getroot()
    by_frame: dict[int, list[ShapeObs]] = defaultdict(list)

    for track in root.findall("track"):
        tid = int(track.attrib["id"])
        label = track.attrib["label"]
        for ch in track:
            if ch.tag not in ("polygon", "polyline", "box"):
                continue
            if ch.attrib.get("outside", "0") == "1":
                continue
            frame = int(ch.attrib["frame"])
            occluded = ch.attrib.get("occluded", "0") == "1"
            attrs = {
                a.attrib["name"]: (a.text or "").strip()
                for a in ch.findall("attribute")
            }
            if ch.tag == "box":
                x1 = float(ch.attrib["xtl"])
                y1 = float(ch.attrib["ytl"])
                x2 = float(ch.attrib["xbr"])
                y2 = float(ch.attrib["ybr"])
                pts = np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]], dtype=np.float32)
            else:
                raw = ch.attrib.get("points", "")
                pairs = [p.split(",") for p in raw.split(";") if p.strip()]
                pts = np.array([[float(x), float(y)] for x, y in pairs], dtype=np.float32)
            by_frame[frame].append(
                ShapeObs(
                    track_id=tid,
                    label=label,
                    shape_type=ch.tag,
                    frame=frame,
                    points=pts,
                    occluded=occluded,
                    attrs=attrs,
                )
            )
    return by_frame


def rasterize_shape(obs: ShapeObs) -> np.ndarray:
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    if len(obs.points) == 0:
        return mask
    pts_int = np.round(obs.points).astype(np.int32).reshape((-1, 1, 2))
    if obs.shape_type in ("polygon", "box"):
        cv2.fillPoly(mask, [pts_int], 1)
    else:
        cv2.polylines(mask, [pts_int], isClosed=False, color=1, thickness=POLYLINE_MASK_THICKNESS)
    return mask


def mask_iou(m1: np.ndarray, m2: np.ndarray) -> float:
    inter = int(np.count_nonzero(m1 & m2))
    if inter == 0:
        return 0.0
    union = int(np.count_nonzero(m1 | m2))
    return inter / union if union > 0 else 0.0


def sample_polyline(pts: np.ndarray, step_px: float = 10.0) -> np.ndarray:
    if len(pts) <= 1:
        return pts
    sampled = [pts[0]]
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        dist = float(np.linalg.norm(p1 - p0))
        n_steps = max(1, int(math.ceil(dist / step_px)))
        for s in range(1, n_steps + 1):
            sampled.append(p0 + (p1 - p0) * (s / n_steps))
    return np.array(sampled, dtype=np.float32)


def point_to_segments_dist(pts: np.ndarray, seg_pts: np.ndarray) -> np.ndarray:
    """Min Euclidean distance from each point in pts (M,2) to polyline seg_pts (K,2)."""
    if len(seg_pts) == 1:
        return np.linalg.norm(pts - seg_pts[0], axis=1)
    a = seg_pts[:-1]  # (S, 2)
    b = seg_pts[1:]   # (S, 2)
    ab = b - a        # (S, 2)
    ab_len2 = np.sum(ab * ab, axis=1)  # (S,)
    ab_len2_safe = np.where(ab_len2 > 1e-9, ab_len2, 1.0)

    # Broadcast: pts (M, 1, 2) - a (1, S, 2)
    ap = pts[:, None, :] - a[None, :, :]
    t = np.sum(ap * ab[None, :, :], axis=2) / ab_len2_safe[None, :]
    t = np.clip(t, 0.0, 1.0)
    proj = a[None, :, :] + t[:, :, None] * ab[None, :, :]
    dists = np.linalg.norm(pts[:, None, :] - proj, axis=2)
    return np.min(dists, axis=1)


def polyline_deviation_px(pts_a: np.ndarray, pts_b: np.ndarray) -> float:
    sa = sample_polyline(pts_a)
    sb = sample_polyline(pts_b)
    if len(sa) == 0 or len(sb) == 0:
        return 0.0
    d_ab = point_to_segments_dist(sa, pts_b)
    d_ba = point_to_segments_dist(sb, pts_a)
    return float((np.mean(d_ab) + np.mean(d_ba)) / 2.0)


def cohen_kappa(labels_a: list[str], labels_b: list[str]) -> float:
    n = len(labels_a)
    if n == 0:
        return 1.0
    po = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / n
    ca = Counter(labels_a)
    cb = Counter(labels_b)
    cats = set(ca.keys()) | set(cb.keys())
    pe = sum((ca[k] / n) * (cb[k] / n) for k in cats)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    return (po - pe) / (1.0 - pe)


def attr_signature(obs: ShapeObs) -> str:
    if obs.label == "lane":
        style = obs.attrs.get("style", "unknown")
        color = obs.attrs.get("color", "unknown")
        occ = obs.attrs.get("occluded", str(obs.occluded).lower())
        return f"style={style}|color={color}|occ={occ}"
    occ = obs.attrs.get("occluded", str(obs.occluded).lower())
    return f"occ={occ}"


def count_flicker(by_frame: dict[int, list[ShapeObs]]) -> tuple[int, int]:
    """Return (flicker_events, total_transitions) across all tracks in one XML."""
    per_track: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for f in sorted(by_frame.keys()):
        for obs in by_frame[f]:
            per_track[obs.track_id].append((f, attr_signature(obs)))

    flickers = 0
    transitions = 0
    for tid, seq in per_track.items():
        seq.sort(key=lambda x: x[0])
        vals = [v for _, v in seq]
        if len(vals) < 2:
            continue
        transitions += len(vals) - 1
        for i in range(len(vals) - 2):
            if vals[i] != vals[i + 1] and vals[i + 2] == vals[i]:
                flickers += 1
    return flickers, transitions


def compare_pair(xml_a: Path, xml_b: Path, iou_thresh: float = 0.5) -> dict:
    fa = parse_cvat_video_xml(xml_a)
    fb = parse_cvat_video_xml(xml_b)
    all_frames = sorted(set(fa.keys()) | set(fb.keys()))

    tp_by_cls = Counter()
    fp_by_cls = Counter()
    fn_by_cls = Counter()
    dev_by_cls: dict[str, list[float]] = defaultdict(list)
    attr_a_by_cls: dict[str, list[str]] = defaultdict(list)
    attr_b_by_cls: dict[str, list[str]] = defaultdict(list)

    # Track ID mapping consistency across frames
    prev_map_ab: dict[int, int] = {}
    prev_map_ba: dict[int, int] = {}
    id_switches = 0
    per_frame_f1 = []

    for f in all_frames:
        objs_a = fa.get(f, [])
        objs_b = fb.get(f, [])
        classes = sorted({o.label for o in objs_a} | {o.label for o in objs_b})

        f_tp = f_fp = f_fn = 0
        for cls in classes:
            la = [o for o in objs_a if o.label == cls]
            lb = [o for o in objs_b if o.label == cls]
            masks_a = [rasterize_shape(o) for o in la]
            masks_b = [rasterize_shape(o) for o in lb]

            candidates = []
            for i, ma in enumerate(masks_a):
                for j, mb in enumerate(masks_b):
                    iou = mask_iou(ma, mb)
                    if iou >= iou_thresh:
                        candidates.append((iou, i, j))
            candidates.sort(reverse=True, key=lambda x: x[0])

            used_a, used_b = set(), set()
            for iou, i, j in candidates:
                if i in used_a or j in used_b:
                    continue
                used_a.add(i)
                used_b.add(j)
                oa, ob = la[i], lb[j]
                tp_by_cls[cls] += 1
                f_tp += 1

                if oa.shape_type == "polyline":
                    dev_by_cls[cls].append(polyline_deviation_px(oa.points, ob.points))
                attr_a_by_cls[cls].append(attr_signature(oa))
                attr_b_by_cls[cls].append(attr_signature(ob))

                if oa.track_id in prev_map_ab and prev_map_ab[oa.track_id] != ob.track_id:
                    id_switches += 1
                if ob.track_id in prev_map_ba and prev_map_ba[ob.track_id] != oa.track_id:
                    id_switches += 1
                prev_map_ab[oa.track_id] = ob.track_id
                prev_map_ba[ob.track_id] = oa.track_id

            fp = len(la) - len(used_a)
            fn = len(lb) - len(used_b)
            fp_by_cls[cls] += fp
            fn_by_cls[cls] += fn
            f_fp += fp
            f_fn += fn

        denom = 2 * f_tp + f_fp + f_fn
        per_frame_f1.append((f, (2 * f_tp / denom) if denom else 1.0, f_tp, f_fp, f_fn))

    tot_tp = sum(tp_by_cls.values())
    tot_fp = sum(fp_by_cls.values())
    tot_fn = sum(fn_by_cls.values())
    f1_total = (2 * tot_tp / (2 * tot_tp + tot_fp + tot_fn)) if (2 * tot_tp + tot_fp + tot_fn) else 1.0

    all_attr_a = [v for cls in attr_a_by_cls for v in attr_a_by_cls[cls]]
    all_attr_b = [v for cls in attr_b_by_cls for v in attr_b_by_cls[cls]]
    kappa_total = cohen_kappa(all_attr_a, all_attr_b)

    lane_devs = dev_by_cls.get("lane", [])
    all_poly_devs = [d for cls in dev_by_cls for d in dev_by_cls[cls]]

    fl_a, tr_a = count_flicker(fa)
    fl_b, tr_b = count_flicker(fb)
    flicker_count = fl_a + fl_b
    flicker_rate = (flicker_count / (tr_a + tr_b) * 100.0) if (tr_a + tr_b) > 0 else 0.0

    per_class = {}
    for cls in sorted(set(tp_by_cls) | set(fp_by_cls) | set(fn_by_cls)):
        tp, fp, fn = tp_by_cls[cls], fp_by_cls[cls], fn_by_cls[cls]
        d = 2 * tp + fp + fn
        per_class[cls] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "f1": (2 * tp / d) if d else 1.0,
            "poly_px": float(np.mean(dev_by_cls[cls])) if dev_by_cls[cls] else None,
            "kappa": cohen_kappa(attr_a_by_cls[cls], attr_b_by_cls[cls]) if attr_a_by_cls[cls] else None,
        }

    return {
        "f1": f1_total,
        "tp": tot_tp,
        "fp": tot_fp,
        "fn": tot_fn,
        "lane_px": float(np.mean(lane_devs)) if lane_devs else None,
        "poly_px": float(np.mean(all_poly_devs)) if all_poly_devs else None,
        "kappa": kappa_total,
        "id_switch": id_switches,
        "flicker": flicker_count,
        "flicker_rate": flicker_rate,
        "per_class": per_class,
        "worst_frames": sorted(per_frame_f1, key=lambda x: x[1])[:5],
    }


def main():
    parser = argparse.ArgumentParser(description="Compute IAA metrics for BFTS overlap clips.")
    parser.add_argument("--export-dir", type=Path, default=Path("cvat_export"))
    parser.add_argument("--version", default="v0", choices=["v0", "v1"])
    parser.add_argument("--clips", nargs="+", default=["c01", "c02"])
    parser.add_argument(
        "--annotators",
        nargs="+",
        default=None,
        help="Defaults to vuong manh phach (v0) or hoa phuc phach (v1)",
    )
    args = parser.parse_args()

    annotators = args.annotators or (["vuong", "manh", "phach"] if args.version == "v0" else ["hoa", "phuc", "phach"])
    pairs = list(itertools.combinations(annotators, 2))

    print(f"=== IAA {args.version.upper()} | Clips: {args.clips} | Annotators: {annotators} ===")
    pair_agg = defaultdict(list)
    cls_agg = defaultdict(lambda: defaultdict(list))

    for clip in args.clips:
        print(f"\n--- Clip {clip} ---")
        for a, b in pairs:
            xa = args.export_dir / f"bfts_{clip}_{a}_{args.version}.xml"
            xb = args.export_dir / f"bfts_{clip}_{b}_{args.version}.xml"
            if not xa.exists() or not xb.exists():
                print(f"  [SKIP] Missing {xa.name} or {xb.name}")
                continue
            res = compare_pair(xa, xb)
            pair_key = f"{a}-{b}"
            pair_agg[pair_key].append(res)
            lane_str = f"{res['lane_px']:.2f}px" if res["lane_px"] is not None else "N/A"
            print(
                f"  {pair_key:15s} | F1={res['f1']:.3f} (TP={res['tp']},FP={res['fp']},FN={res['fn']}) "
                f"| lane_px={lane_str} | kappa={res['kappa']:.3f} | ID_sw={res['id_switch']} | flicker={res['flicker']} ({res['flicker_rate']:.2f}%)"
            )
            for cls, cinfo in res["per_class"].items():
                cls_agg[cls]["f1"].append(cinfo["f1"])
                if cinfo["poly_px"] is not None:
                    cls_agg[cls]["poly_px"].append(cinfo["poly_px"])
                if cinfo["kappa"] is not None:
                    cls_agg[cls]["kappa"].append(cinfo["kappa"])
            worst = ", ".join(f"f{f:02d}({f1:.2f})" for f, f1, *_ in res["worst_frames"][:3])
            print(f"    worst frames: {worst}")

    print("\n=== SUMMARY BY PAIR (AVG across clips) ===")
    all_f1, all_lpx, all_kap, all_idsw, all_fl = [], [], [], [], []
    for pair_key, items in pair_agg.items():
        f1 = float(np.mean([x["f1"] for x in items]))
        lpx_vals = [x["lane_px"] for x in items if x["lane_px"] is not None]
        lpx = float(np.mean(lpx_vals)) if lpx_vals else 0.0
        kap = float(np.mean([x["kappa"] for x in items]))
        idsw = int(sum(x["id_switch"] for x in items))
        fl = int(sum(x["flicker"] for x in items))
        fl_rate = float(np.mean([x["flicker_rate"] for x in items]))
        all_f1.append(f1)
        all_lpx.append(lpx)
        all_kap.append(kap)
        all_idsw.append(idsw)
        all_fl.append(fl_rate)
        print(f"  {pair_key:15s} | F1={f1:.3f} | lane_px={lpx:.2f} | kappa={kap:.3f} | ID_sw={idsw} | flicker={fl} ({fl_rate:.2f}%)")

    if all_f1:
        print(
            f"  {'TEAM AVG':15s} | F1={np.mean(all_f1):.3f} | lane_px={np.mean(all_lpx):.2f} "
            f"| kappa={np.mean(all_kap):.3f} | ID_sw={sum(all_idsw)} | flicker_rate={np.mean(all_fl):.2f}%"
        )

    print("\n=== SUMMARY BY CLASS (AVG across pairs & clips) ===")
    for cls, d in sorted(cls_agg.items()):
        f1 = float(np.mean(d["f1"]))
        px = f"{np.mean(d['poly_px']):.2f}" if d["poly_px"] else "-"
        kap = f"{np.mean(d['kappa']):.3f}" if d["kappa"] else "-"
        print(f"  {cls:12s} | F1={f1:.3f} | poly_px={px} | kappa={kap}")


if __name__ == "__main__":
    main()

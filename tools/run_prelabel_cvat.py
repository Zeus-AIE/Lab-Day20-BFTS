"""SOTA Traffic-Pretrained GPU pre-label generator exporting CVAT for video 1.1 XML.

Two sequential RTX 3060-safe GPU stages (~3 GB peak VRAM):
  - Stage A: Flagship Ultralytics YOLO (yolo26x.pt, fallback yolo11x.pt) for
    traffic_light (COCO 9), stop_sign (COCO 11), and occluder detection
    (person/bicycle/car/motorcycle/bus/truck — used ONLY for `occluded` attribute).
  - Stage B: facebook/mask2former-swin-large-mapillary-vistas-panoptic (216M Swin-Large
    pretrained on 25k Mapillary Vistas street-level traffic scenes) covering all
    5 optimal Road v2.0 classes:
      1. drivable      (polygon: Road + Service Lane + Bike Lane)
      2. lane          (polyline: Lane Marking - General, HSV white/yellow, solid/dashed)
      3. crosswalk     (polygon: Crosswalk - Plain + Lane Marking - Crosswalk)
      4. traffic_light (box: fused YOLO + Mapillary + smoothed HSV color)
      5. traffic_sign  (box: fused YOLO + Mapillary Front Sign + HSV QCVN41 group)
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from xml.dom import minidom

import cv2
import numpy as np
import torch
from PIL import Image
from scipy.optimize import linear_sum_assignment
from transformers import AutoImageProcessor, Mask2FormerForUniversalSegmentation
from ultralytics import YOLO

IMG_W = 1280
IMG_H = 720
MAPILLARY_MODEL_ID = "facebook/mask2former-swin-large-mapillary-vistas-panoptic"

# Mapillary Vistas Panoptic IDs (verified from model config.json)
MAP_DRIVABLE_IDS = {7, 13, 14}  # Bike Lane, Road, Service Lane
MAP_CROSSWALK_IDS = {8, 23}  # Crosswalk - Plain, Lane Marking - Crosswalk
MAP_LANE_ID = 24  # Lane Marking - General
MAP_TRAFFIC_LIGHT_ID = 48  # Traffic Light
MAP_TRAFFIC_SIGN_FRONT_ID = 50  # Traffic Sign (Front)

OCCLUDER_COCO_CLASSES = {0, 1, 2, 3, 5, 7}  # person, bicycle, car, motorcycle, bus, truck


@dataclass
class BoxObs:
    frame: int
    x1: float
    y1: float
    x2: float
    y2: float
    source: str
    attrs: dict[str, str] = field(default_factory=dict)


@dataclass
class TrackObj:
    track_id: int
    label: str
    shape_type: str  # "box", "polygon", "polyline"
    observations: list[dict] = field(default_factory=list)


def bbox_iou(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def intersection_ratio(target_box: tuple[float, float, float, float], occ_box: tuple[float, float, float, float]) -> float:
    tx1, ty1, tx2, ty2 = target_box
    ox1, oy1, ox2, oy2 = occ_box
    ix1, iy1 = max(tx1, ox1), max(ty1, oy1)
    ix2, iy2 = min(tx2, ox2), min(ty2, oy2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    t_area = max(1.0, (tx2 - tx1) * (ty2 - ty1))
    return inter / t_area


def is_occluded_by_any(
    box: tuple[float, float, float, float],
    occluders: list[tuple[float, float, float, float]],
    thresh: float,
) -> bool:
    return any(intersection_ratio(box, occ) >= thresh for occ in occluders)


def clamp_box(x1: float, y1: float, x2: float, y2: float) -> tuple[float, float, float, float]:
    cx1 = max(0.0, min(float(IMG_W - 1), float(x1)))
    cy1 = max(0.0, min(float(IMG_H - 1), float(y1)))
    cx2 = max(cx1 + 1.0, min(float(IMG_W), float(x2)))
    cy2 = max(cy1 + 1.0, min(float(IMG_H), float(y2)))
    return cx1, cy1, cx2, cy2


def box_norm_dist(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ax, ay = 0.5 * (a[0] + a[2]), 0.5 * (a[1] + a[3])
    bx, by = 0.5 * (b[0] + b[2]), 0.5 * (b[1] + b[3])
    diag_a = math.hypot(a[2] - a[0], a[3] - a[1])
    diag_b = math.hypot(b[2] - b[0], b[3] - b[1])
    scale = max(18.0, 0.5 * (diag_a + diag_b))
    return math.hypot(ax - bx, ay - by) / scale


def estimate_traffic_light_color(img_bgr: np.ndarray, box: tuple[float, float, float, float]) -> str:
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    crop = img_bgr[max(0, y1) : min(IMG_H, y2), max(0, x1) : min(IMG_W, x2)]
    if crop.size == 0 or crop.shape[0] < 6 or crop.shape[1] < 6:
        return "unknown"
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    bright = (v >= 145) & (s >= 75)
    red_cnt = int(np.sum(bright & ((h <= 12) | (h >= 165))))
    yel_cnt = int(np.sum(bright & (h >= 15) & (h <= 34)))
    grn_cnt = int(np.sum(bright & (h >= 38) & (h <= 96)))
    counts = {"red": red_cnt, "yellow": yel_cnt, "green": grn_cnt}
    best_col, best_val = max(counts.items(), key=lambda kv: kv[1])
    return best_col if best_val >= 6 else "unknown"


def estimate_sign_group(img_bgr: np.ndarray, box: tuple[float, float, float, float]) -> str:
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    crop = img_bgr[max(0, y1) : min(IMG_H, y2), max(0, x1) : min(IMG_W, x2)]
    if crop.size == 0 or crop.shape[0] < 8 or crop.shape[1] < 8:
        return "unknown"
    ch, cw = crop.shape[:2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    n_pix = float(ch * cw)
    red_r = np.sum(((h <= 12) | (h >= 165)) & (s >= 65) & (v >= 65)) / n_pix
    yel_r = np.sum((h >= 15) & (h <= 36) & (s >= 75) & (v >= 85)) / n_pix
    blu_r = np.sum((h >= 94) & (h <= 132) & (s >= 70) & (v >= 60)) / n_pix
    aspect = cw / max(1.0, float(ch))

    if yel_r >= 0.14 and red_r >= 0.08:
        return "danger"
    if red_r >= 0.14 and blu_r < 0.15:
        return "prohibitory"
    if blu_r >= 0.22:
        return "mandatory" if (0.70 <= aspect <= 1.35 and ch * cw <= 4200) else "informative"
    return "unknown"


def smooth_traffic_light_colors(tracks: list[TrackObj]) -> None:
    """Prevent flicker (QCV-22) on traffic_light tracks by collapsing short flips."""
    for tr in tracks:
        obs_list = [o for o in tr.observations if o.get("outside", 0) == 0]
        if not obs_list:
            continue
        raw_cols = [o["attrs"].get("color", "unknown") for o in obs_list]
        known = [c for c in raw_cols if c != "unknown"]
        if not known:
            continue
        majority = Counter(known).most_common(1)[0][0]
        # Fill unknowns with nearest/majority
        filled = [c if c != "unknown" else majority for c in raw_cols]
        # Keep a state change only if it holds >= 3 consecutive frames
        smoothed = list(filled)
        runs: list[tuple[str, int, int]] = []
        i = 0
        while i < len(filled):
            j = i + 1
            while j < len(filled) and filled[j] == filled[i]:
                j += 1
            runs.append((filled[i], i, j))
            i = j
        long_runs = [r for r in runs if (r[2] - r[1]) >= 3]
        if len(long_runs) <= 1:
            smoothed = [majority] * len(filled)
        else:
            for r_idx, (col, s_i, e_i) in enumerate(runs):
                if (e_i - s_i) < 3:
                    repl = runs[r_idx - 1][0] if r_idx > 0 else runs[r_idx + 1][0]
                    for k in range(s_i, e_i):
                        smoothed[k] = repl
        for o, c in zip(obs_list, smoothed):
            o["attrs"]["color"] = c


def link_box_tracks_hungarian(
    per_frame_dets: list[list[BoxObs]],
    label: str,
    max_age: int = 3,
    min_iou: float = 0.15,
    max_norm_dist: float = 1.2,
    drop_short_tiny: bool = True,
) -> list[TrackObj]:
    """Link box detections across frames 0..19 via Hungarian assignment."""
    active: list[dict] = []
    finished: list[TrackObj] = []
    next_id = 0

    for fidx, dets in enumerate(per_frame_dets):
        eligible = [i for i, st in enumerate(active) if (fidx - st["last_frame"]) <= max_age]
        matched_active: set[int] = set()
        matched_dets: set[int] = set()

        if eligible and dets:
            cost = np.full((len(eligible), len(dets)), 1e6, dtype=np.float64)
            for ri, ai in enumerate(eligible):
                pbox = active[ai]["last_box"]
                for ci, det in enumerate(dets):
                    dbox = (det.x1, det.y1, det.x2, det.y2)
                    iou = bbox_iou(pbox, dbox)
                    nd = box_norm_dist(pbox, dbox)
                    if iou >= min_iou or nd <= max_norm_dist:
                        cost[ri, ci] = (1.0 - iou) + 0.35 * nd
            row_ind, col_ind = linear_sum_assignment(cost)
            for ri, ci in zip(row_ind, col_ind):
                if cost[ri, ci] < 1e5:
                    ai = eligible[ri]
                    det = dets[ci]
                    matched_active.add(ai)
                    matched_dets.add(ci)
                    active[ai]["last_frame"] = fidx
                    active[ai]["last_box"] = (det.x1, det.y1, det.x2, det.y2)
                    active[ai]["track"].observations.append(
                        {
                            "frame": fidx,
                            "outside": 0,
                            "box": (det.x1, det.y1, det.x2, det.y2),
                            "attrs": dict(det.attrs),
                        }
                    )

        # Retire expired tracks
        still_active: list[dict] = []
        for ai, st in enumerate(active):
            if ai in matched_active or (fidx - st["last_frame"]) < max_age:
                still_active.append(st)
            else:
                finished.append(st["track"])
        active = still_active

        for ci, det in enumerate(dets):
            if ci in matched_dets:
                continue
            tr = TrackObj(track_id=next_id, label=label, shape_type="box")
            next_id += 1
            tr.observations.append(
                {
                    "frame": fidx,
                    "outside": 0,
                    "box": (det.x1, det.y1, det.x2, det.y2),
                    "attrs": dict(det.attrs),
                }
            )
            active.append(
                {"last_frame": fidx, "last_box": (det.x1, det.y1, det.x2, det.y2), "track": tr}
            )

    for st in active:
        finished.append(st["track"])

    if drop_short_tiny:
        kept: list[TrackObj] = []
        for tr in finished:
            if len(tr.observations) >= 2:
                kept.append(tr)
            else:
                x1, y1, x2, y2 = tr.observations[0]["box"]
                if (x2 - x1) * (y2 - y1) >= 500.0:
                    kept.append(tr)
        finished = kept

    return finished


def lane_polyline_from_mask(
    comp_mask: np.ndarray,
    bbox: tuple[int, int, int, int],
    img_bgr: np.ndarray,
) -> tuple[list[tuple[float, float]], str, str, float]:
    """Extract ordered 6-10 pt centerline polyline, HSV color, style, and pixel length."""
    x, y, bw, bh = bbox
    ys, xs = np.where(comp_mask > 0)
    if len(xs) < 20:
        return [], "white", "dashed", 0.0

    span = max(bw, bh)
    n_pts = max(6, min(10, span // 22))
    pts: list[tuple[float, float]] = []

    if bh >= bw:
        edges = np.linspace(float(ys.min()), float(ys.max()), n_pts + 1)
        for bi in range(n_pts):
            lo, hi = edges[bi], edges[bi + 1]
            sel = (ys >= lo) & (ys <= hi) if bi == n_pts - 1 else (ys >= lo) & (ys < hi)
            if np.any(sel):
                pts.append((float(np.median(xs[sel])), float(np.median(ys[sel]))))
    else:
        edges = np.linspace(float(xs.min()), float(xs.max()), n_pts + 1)
        for bi in range(n_pts):
            lo, hi = edges[bi], edges[bi + 1]
            sel = (xs >= lo) & (xs <= hi) if bi == n_pts - 1 else (xs >= lo) & (xs < hi)
            if np.any(sel):
                pts.append((float(np.median(xs[sel])), float(np.median(ys[sel]))))

    if len(pts) < 2:
        return [], "white", "dashed", 0.0

    clamped = [(max(0.0, min(float(IMG_W), px)), max(0.0, min(float(IMG_H), py))) for px, py in pts]
    arc_len = sum(
        math.hypot(clamped[k + 1][0] - clamped[k][0], clamped[k + 1][1] - clamped[k][1])
        for k in range(len(clamped) - 1)
    )
    style = "solid" if arc_len >= 110.0 else "dashed"

    hsv_pix = cv2.cvtColor(img_bgr[ys, xs].reshape(-1, 1, 3), cv2.COLOR_BGR2HSV).reshape(-1, 3)
    yel = np.sum((hsv_pix[:, 0] >= 14) & (hsv_pix[:, 0] <= 36) & (hsv_pix[:, 1] >= 55) & (hsv_pix[:, 2] >= 85))
    color = "yellow" if (yel / len(hsv_pix)) >= 0.28 else "white"

    return clamped, color, style, arc_len


def link_poly_tracks(
    per_frame_items: list[list[dict]],
    label: str,
    shape_type: str,
    max_age: int = 2,
    min_iou: float = 0.15,
    max_norm_dist: float = 0.90,
    min_keep_frames: int = 2,
    min_single_metric: float = 45.0,
) -> list[TrackObj]:
    """Link polyline or polygon items across frames via Hungarian matching."""
    active: list[dict] = []
    finished: list[TrackObj] = []
    next_id = 0

    for fidx, items in enumerate(per_frame_items):
        eligible = [i for i, st in enumerate(active) if (fidx - st["last_frame"]) <= max_age]
        matched_active: set[int] = set()
        matched_items: set[int] = set()

        if eligible and items:
            cost = np.full((len(eligible), len(items)), 1e6, dtype=np.float64)
            for ri, ai in enumerate(eligible):
                pbox = active[ai]["last_box"]
                for ci, it in enumerate(items):
                    dbox = it["bbox"]
                    iou = bbox_iou(pbox, dbox)
                    nd = box_norm_dist(pbox, dbox)
                    if iou >= min_iou or nd <= max_norm_dist:
                        cost[ri, ci] = (1.0 - iou) + 0.40 * nd
            row_ind, col_ind = linear_sum_assignment(cost)
            for ri, ci in zip(row_ind, col_ind):
                if cost[ri, ci] < 1e5:
                    ai = eligible[ri]
                    it = items[ci]
                    matched_active.add(ai)
                    matched_items.add(ci)
                    active[ai]["last_frame"] = fidx
                    active[ai]["last_box"] = it["bbox"]
                    active[ai]["metrics"].append(it["metric"])
                    active[ai]["track"].observations.append(
                        {
                            "frame": fidx,
                            "outside": 0,
                            "points": it["points"],
                            "attrs": dict(it["attrs"]),
                        }
                    )

        still_active: list[dict] = []
        for ai, st in enumerate(active):
            if ai in matched_active or (fidx - st["last_frame"]) < max_age:
                still_active.append(st)
            else:
                finished.append(st)
        active = still_active

        for ci, it in enumerate(items):
            if ci in matched_items:
                continue
            tr = TrackObj(track_id=next_id, label=label, shape_type=shape_type)
            next_id += 1
            tr.observations.append(
                {
                    "frame": fidx,
                    "outside": 0,
                    "points": it["points"],
                    "attrs": dict(it["attrs"]),
                }
            )
            active.append(
                {
                    "last_frame": fidx,
                    "last_box": it["bbox"],
                    "metrics": [it["metric"]],
                    "track": tr,
                }
            )

    for st in active:
        finished.append(st)

    kept_tracks: list[TrackObj] = []
    for st in finished:
        tr = st["track"]
        if len(tr.observations) >= min_keep_frames or max(st["metrics"]) >= min_single_metric:
            # Smooth static attributes across track
            if label == "lane":
                maj_col = Counter(o["attrs"]["color"] for o in tr.observations).most_common(1)[0][0]
                maj_sty = Counter(o["attrs"]["style"] for o in tr.observations).most_common(1)[0][0]
                for o in tr.observations:
                    o["attrs"]["color"] = maj_col
                    o["attrs"]["style"] = maj_sty
            kept_tracks.append(tr)
    return kept_tracks


def extract_drivable_polygon(road_mask: np.ndarray) -> tuple[list[tuple[float, float]], np.ndarray] | None:
    contours, _ = cv2.findContours(road_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < 2500:
        return None
    peri = cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, 0.006 * peri, True)
    if len(approx) < 4:
        approx = cv2.approxPolyDP(largest, 0.003 * peri, True)
    pts = [
        (max(0.0, min(float(IMG_W), float(p[0]))), max(0.0, min(float(IMG_H), float(p[1]))))
        for p in approx.reshape(-1, 2)
    ]
    if len(pts) < 3:
        return None
    mask_poly = np.zeros_like(road_mask)
    cv2.drawContours(mask_poly, [largest], -1, 1, thickness=-1)
    return pts, mask_poly


def extract_crosswalk_polygons(
    cw_mask: np.ndarray,
    occluders: list[tuple[float, float, float, float]],
) -> list[dict]:
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    closed = cv2.morphologyEx(cw_mask, cv2.MORPH_CLOSE, kernel)
    num_lbl, _, stats, _ = cv2.connectedComponentsWithStats(closed, connectivity=8)
    out: list[dict] = []
    for lid in range(1, num_lbl):
        x, y, bw, bh, area = [int(v) for v in stats[lid]]
        if area < 1500:
            continue
        sub = (closed == lid).astype(np.uint8)
        contours, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            continue
        cnt = max(contours, key=cv2.contourArea)
        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.012 * peri, True)
        if len(approx) < 4:
            continue
        pts = [
            (max(0.0, min(float(IMG_W), float(p[0]))), max(0.0, min(float(IMG_H), float(p[1]))))
            for p in approx.reshape(-1, 2)
        ]
        bbox = clamp_box(x, y, x + bw, y + bh)
        occ = is_occluded_by_any(bbox, occluders, thresh=0.05)
        out.append(
            {
                "points": pts,
                "bbox": bbox,
                "metric": float(area),
                "attrs": {"occluded": "true" if occ else "false"},
            }
        )
    return out


def build_cvat_xml(task_name: str, num_frames: int, tracks: list[TrackObj]) -> str:
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "name").text = task_name
    ET.SubElement(task, "size").text = str(num_frames)
    ET.SubElement(task, "mode").text = "interpolation"
    labels_el = ET.SubElement(task, "labels")

    label_defs = [
        (
            "lane",
            "polyline",
            [
                ("style", "select", "dashed\nsolid\ndouble\nunknown"),
                ("color", "select", "white\nyellow\nunknown"),
                ("occluded", "checkbox", "false"),
            ],
        ),
        ("drivable", "polygon", [("occluded", "checkbox", "false")]),
        (
            "traffic_light",
            "box",
            [
                ("color", "select", "unknown\nred\nyellow\ngreen\noff"),
                ("occluded", "checkbox", "false"),
            ],
        ),
        (
            "traffic_sign",
            "box",
            [
                ("group", "select", "unknown\nprohibitory\ndanger\nmandatory\ninformative"),
                ("occluded", "checkbox", "false"),
            ],
        ),
        ("crosswalk", "polygon", [("occluded", "checkbox", "false")]),
    ]
    for lname, ltype, attrs in label_defs:
        lel = ET.SubElement(labels_el, "label")
        ET.SubElement(lel, "name").text = lname
        ET.SubElement(lel, "type").text = ltype
        attrs_el = ET.SubElement(lel, "attributes")
        for aname, itype, vals in attrs:
            ael = ET.SubElement(attrs_el, "attribute")
            ET.SubElement(ael, "name").text = aname
            ET.SubElement(ael, "mutable").text = "True"
            ET.SubElement(ael, "input_type").text = itype
            ET.SubElement(ael, "default_value").text = vals.splitlines()[0]
            ET.SubElement(ael, "values").text = vals

    def emit_shape(parent: ET.Element, tr: TrackObj, obs: dict, frame_val: int, outside_val: int) -> None:
        occ_flag = "1" if obs.get("attrs", {}).get("occluded") == "true" else "0"
        if tr.shape_type == "box":
            x1, y1, x2, y2 = obs["box"]
            sel = ET.SubElement(
                parent,
                "box",
                {
                    "frame": str(frame_val),
                    "outside": str(outside_val),
                    "occluded": occ_flag,
                    "keyframe": "1",
                    "xtl": f"{x1:.2f}",
                    "ytl": f"{y1:.2f}",
                    "xbr": f"{x2:.2f}",
                    "ybr": f"{y2:.2f}",
                    "z_order": "0",
                },
            )
        elif tr.shape_type == "polygon":
            pts_str = ";".join(f"{px:.1f},{py:.1f}" for px, py in obs["points"])
            sel = ET.SubElement(
                parent,
                "polygon",
                {
                    "frame": str(frame_val),
                    "outside": str(outside_val),
                    "occluded": occ_flag,
                    "keyframe": "1",
                    "points": pts_str,
                    "z_order": "0",
                },
            )
        elif tr.shape_type == "polyline":
            pts_str = ";".join(f"{px:.1f},{py:.1f}" for px, py in obs["points"])
            sel = ET.SubElement(
                parent,
                "polyline",
                {
                    "frame": str(frame_val),
                    "outside": str(outside_val),
                    "occluded": occ_flag,
                    "keyframe": "1",
                    "points": pts_str,
                    "z_order": "0",
                },
            )
        else:
            raise ValueError(f"Unsupported shape_type: {tr.shape_type}")

        for aname, aval in obs.get("attrs", {}).items():
            ET.SubElement(sel, "attribute", {"name": aname}).text = str(aval)

    for tr in tracks:
        tel = ET.SubElement(
            root,
            "track",
            {"id": str(tr.track_id), "label": tr.label, "source": "auto"},
        )
        obs_sorted = sorted(tr.observations, key=lambda o: o["frame"])
        for obs in obs_sorted:
            emit_shape(tel, tr, obs, obs["frame"], obs.get("outside", 0))

        last_obs = obs_sorted[-1]
        if last_obs.get("outside", 0) == 0 and last_obs["frame"] < num_frames - 1:
            emit_shape(tel, tr, last_obs, last_obs["frame"] + 1, 1)

    rough = ET.tostring(root, encoding="utf-8")
    parsed = minidom.parseString(rough)
    return parsed.toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")


def validate_xml(xml_path: Path, expected_frames: int = 20) -> int:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    if root.tag != "annotations":
        raise ValueError(f"{xml_path}: root tag != annotations")
    tracks = root.findall("track")
    for tr in tracks:
        for el in list(tr):
            fr = int(el.attrib["frame"])
            if not (0 <= fr < expected_frames):
                raise ValueError(f"{xml_path}: frame {fr} out of bounds")
            if el.tag == "box":
                xtl, ytl = float(el.attrib["xtl"]), float(el.attrib["ytl"])
                xbr, ybr = float(el.attrib["xbr"]), float(el.attrib["ybr"])
                if not (0.0 <= xtl < xbr <= IMG_W and 0.0 <= ytl < ybr <= IMG_H):
                    raise ValueError(f"{xml_path}: invalid box coords {(xtl, ytl, xbr, ybr)}")
            elif el.tag in ("polygon", "polyline"):
                pts = [tuple(map(float, p.split(","))) for p in el.attrib["points"].split(";")]
                min_pts = 3 if el.tag == "polygon" else 2
                if len(pts) < min_pts:
                    raise ValueError(f"{xml_path}: too few points in {el.tag}: {len(pts)}")
                for px, py in pts:
                    if not (0.0 <= px <= IMG_W and 0.0 <= py <= IMG_H):
                        raise ValueError(f"{xml_path}: point out of bounds {(px, py)}")
    return len(tracks)


def render_preview(cid: str, frame_paths: list[Path], tracks: list[TrackObj], out_path: Path) -> None:
    sample_indices = [0, 6, 13, 19]
    panels: list[np.ndarray] = []
    colors = {
        "drivable": (255, 190, 40),
        "lane": (0, 255, 255),
        "crosswalk": (230, 80, 220),
        "traffic_light": (40, 235, 90),
        "traffic_sign": (0, 140, 255),
    }

    for fidx in sample_indices:
        img = cv2.imread(str(frame_paths[fidx]))
        overlay = img.copy()
        for tr in tracks:
            obs = next((o for o in tr.observations if o["frame"] == fidx and o.get("outside", 0) == 0), None)
            if obs is None:
                continue
            col = colors.get(tr.label, (200, 200, 200))
            if tr.shape_type == "polygon":
                pts = np.array([[int(round(px)), int(round(py))] for px, py in obs["points"]], dtype=np.int32)
                alpha_fill = col
                cv2.fillPoly(overlay, [pts], alpha_fill)
                cv2.polylines(img, [pts], True, col, 3)
                cx = int(np.mean(pts[:, 0]))
                cy = max(35, min(IMG_H - 20, int(np.min(pts[:, 1])) + 26))
                tag = f"T{tr.track_id:02d} {tr.label}"
                if obs["attrs"].get("occluded") == "true":
                    tag += " [occ]"
                cv2.putText(img, tag, (max(10, cx - 70), cy), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            elif tr.shape_type == "polyline":
                pts = np.array([[int(round(px)), int(round(py))] for px, py in obs["points"]], dtype=np.int32)
                lcol = (0, 230, 255) if obs["attrs"].get("color") == "yellow" else (255, 255, 0)
                cv2.polylines(img, [pts], False, lcol, 4)
                mx, my = pts[len(pts) // 2]
                cv2.putText(
                    img,
                    f"T{tr.track_id:02d} lane",
                    (max(8, int(mx) - 25), max(24, int(my) - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.50,
                    lcol,
                    2,
                )
            else:
                x1, y1, x2, y2 = [int(round(v)) for v in obs["box"]]
                cv2.rectangle(img, (x1, y1), (x2, y2), col, 3)
                extra = obs["attrs"].get("color") or obs["attrs"].get("group") or ""
                lbl = f"T{tr.track_id:02d} {tr.label[:5]}({extra[:3]})"
                ty = max(22, y1 - 6)
                cv2.rectangle(img, (x1, ty - 17), (min(IMG_W, x1 + len(lbl) * 9 + 6), ty + 4), col, -1)
                cv2.putText(img, lbl, (x1 + 3, ty - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (15, 23, 42), 2)

        blended = cv2.addWeighted(overlay, 0.24, img, 0.76, 0)
        cv2.rectangle(blended, (12, 12), (270, 48), (15, 23, 42), -1)
        cv2.putText(
            blended,
            f"{cid} f{fidx+1:03d} (idx={fidx})",
            (22, 37),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.70,
            (255, 255, 255),
            2,
        )
        panels.append(cv2.resize(blended, (960, 540)))

    grid = np.vstack([np.hstack([panels[0], panels[1]]), np.hstack([panels[2], panels[3]])])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), grid, [cv2.IMWRITE_JPEG_QUALITY, 90])


def load_stage_a_yolo(weights_dir: Path) -> tuple[YOLO, str]:
    weights_dir.mkdir(parents=True, exist_ok=True)
    for model_name in ("yolo26x.pt", "yolo11x.pt"):
        try:
            wpath = weights_dir / model_name
            print(f"Stage A: Loading {model_name} on CUDA...")
            model = YOLO(str(wpath))
            return model, model_name
        except Exception as exc:
            print(f"WARNING: Failed to load {model_name}: {exc}")
    raise RuntimeError("Both yolo26x.pt and yolo11x.pt failed to load")


def run_stage_a(
    clip_ids: list[str],
    workspace: Path,
    weights_dir: Path,
    device: str,
) -> tuple[str, dict[str, dict]]:
    yolo, yolo_name = load_stage_a_yolo(weights_dir)
    cache: dict[str, dict] = {}
    target_classes = sorted(OCCLUDER_COCO_CLASSES | {9, 11})

    for cid in clip_ids:
        frame_paths = sorted((workspace / "frames" / cid).glob("*.jpg"))
        if len(frame_paths) != 20:
            raise RuntimeError(f"{cid}: expected 20 JPGs, got {len(frame_paths)}")
        tl_frames: list[list[tuple[float, float, float, float]]] = []
        stop_frames: list[list[tuple[float, float, float, float]]] = []
        occ_frames: list[list[tuple[float, float, float, float]]] = []

        for fp in frame_paths:
            res = yolo.predict(
                str(fp),
                conf=0.25,
                classes=target_classes,
                imgsz=1280,
                half=(device == "cuda"),
                device=device,
                verbose=False,
            )[0]
            tl_list, stop_list, occ_list = [], [], []
            if res.boxes is not None and len(res.boxes) > 0:
                xyxy = res.boxes.xyxy.cpu().numpy()
                cls_arr = res.boxes.cls.cpu().numpy().astype(int)
                for box, cls_id in zip(xyxy, cls_arr):
                    cb = clamp_box(*box)
                    if (cb[2] - cb[0]) < 8 or (cb[3] - cb[1]) < 8:
                        continue
                    if cls_id == 9:
                        tl_list.append(cb)
                    elif cls_id == 11:
                        stop_list.append(cb)
                    elif cls_id in OCCLUDER_COCO_CLASSES:
                        occ_list.append(cb)
            tl_frames.append(tl_list)
            stop_frames.append(stop_list)
            occ_frames.append(occ_list)

        cache[cid] = {
            "frame_paths": frame_paths,
            "yolo_tl": tl_frames,
            "yolo_stop": stop_frames,
            "occluders": occ_frames,
        }
        print(f"  [Stage A {yolo_name}] {cid}: done 20 frames")

    del yolo
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    return yolo_name, cache


def infer_panoptic_one(
    pil_img: Image.Image,
    processor: AutoImageProcessor,
    model: Mask2FormerForUniversalSegmentation,
    device: str,
    low_vram_fallback: list[bool],
) -> tuple[np.ndarray, list[dict]]:
    def _forward(img_in: Image.Image, custom_size: dict | None = None) -> tuple[np.ndarray, list[dict]]:
        if custom_size is not None:
            inputs = processor(images=img_in, size=custom_size, return_tensors="pt").to(device)
        else:
            inputs = processor(images=img_in, return_tensors="pt").to(device)
        with torch.no_grad():
            if device == "cuda":
                with torch.amp.autocast("cuda", dtype=torch.float16):
                    outputs = model(**inputs)
            else:
                outputs = model(**inputs)
        pan = processor.post_process_panoptic_segmentation(
            outputs,
            target_sizes=[(IMG_H, IMG_W)],
            threshold=0.45,
            mask_threshold=0.50,
        )[0]
        return pan["segmentation"].cpu().numpy(), pan["segments_info"]

    if low_vram_fallback[0]:
        return _forward(pil_img, {"shortest_edge": 640, "longest_edge": 1024})
    try:
        return _forward(pil_img, {"shortest_edge": 720, "longest_edge": 1280})
    except torch.cuda.OutOfMemoryError:
        print("WARNING: CUDA OOM at 736x1280, switching to 640x1024 input")
        if device == "cuda":
            torch.cuda.empty_cache()
        low_vram_fallback[0] = True
        return _forward(pil_img, {"shortest_edge": 640, "longest_edge": 1024})


def run_stage_b(
    clip_ids: list[str],
    stage_a_cache: dict[str, dict],
    workspace: Path,
    weights_dir: Path,
    device: str,
    yolo_name: str,
    preview_c01: Path | None,
    preview_c03: Path | None,
) -> list[dict]:
    local_backbone = weights_dir / "mapillary_swinl_panoptic"
    backbone_src = str(local_backbone) if (local_backbone / "model.safetensors").exists() else MAPILLARY_MODEL_ID
    print(f"Stage B: Loading {backbone_src} on {device}...")
    processor = AutoImageProcessor.from_pretrained(backbone_src)
    model = Mask2FormerForUniversalSegmentation.from_pretrained(backbone_src).to(device).eval()

    low_vram_fallback = [False]
    out_dir = workspace / "cvat_export" / "prelabel"
    out_dir.mkdir(parents=True, exist_ok=True)
    summaries: list[dict] = []

    for cid in clip_ids:
        entry = stage_a_cache[cid]
        frame_paths: list[Path] = entry["frame_paths"]
        yolo_tl = entry["yolo_tl"]
        yolo_stop = entry["yolo_stop"]
        occluders_all = entry["occluders"]

        drivable_track = TrackObj(track_id=0, label="drivable", shape_type="polygon")
        last_good_pts = None
        in_gap = False

        lane_per_frame: list[list[dict]] = []
        cw_per_frame: list[list[dict]] = []
        tl_per_frame: list[list[BoxObs]] = []
        sign_per_frame: list[list[BoxObs]] = []

        for fidx, fp in enumerate(frame_paths):
            img_bgr = cv2.imread(str(fp))
            pil_img = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
            seg_map, seg_infos = infer_panoptic_one(pil_img, processor, model, device, low_vram_fallback)

            id2cls = {info["id"]: info["label_id"] for info in seg_infos}
            occs = occluders_all[fidx]

            # Build semantic union masks
            drivable_ids = [sid for sid, lid in id2cls.items() if lid in MAP_DRIVABLE_IDS]
            road_mask = np.isin(seg_map, drivable_ids).astype(np.uint8) if drivable_ids else np.zeros((IMG_H, IMG_W), np.uint8)

            cw_ids = [sid for sid, lid in id2cls.items() if lid in MAP_CROSSWALK_IDS]
            cw_mask = np.isin(seg_map, cw_ids).astype(np.uint8) if cw_ids else np.zeros((IMG_H, IMG_W), np.uint8)

            lane_ids = [sid for sid, lid in id2cls.items() if lid == MAP_LANE_ID]
            lane_mask = np.isin(seg_map, lane_ids).astype(np.uint8) if lane_ids else np.zeros((IMG_H, IMG_W), np.uint8)

            # 1. drivable polygon
            driv_res = extract_drivable_polygon(road_mask)
            if driv_res is not None:
                d_pts, d_mask = driv_res
                d_area = max(1, int(np.sum(d_mask)))
                # Compute true pixel overlap with Stage-A occluders >= 15%
                occ_canvas = np.zeros_like(d_mask)
                for ox1, oy1, ox2, oy2 in occs:
                    occ_canvas[int(oy1) : int(oy2), int(ox1) : int(ox2)] = 1
                driv_occ = (np.sum(d_mask & occ_canvas) / d_area) >= 0.15
                drivable_track.observations.append(
                    {"frame": fidx, "outside": 0, "points": d_pts, "attrs": {"occluded": "true" if driv_occ else "false"}}
                )
                last_good_pts = d_pts
                in_gap = False
            elif last_good_pts is not None and not in_gap:
                drivable_track.observations.append(
                    {"frame": fidx, "outside": 1, "points": last_good_pts, "attrs": {"occluded": "false"}}
                )
                in_gap = True

            # 2. lane polylines
            lane_closed = cv2.morphologyEx(
                lane_mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            )
            num_l, l_lbls, l_stats, _ = cv2.connectedComponentsWithStats(lane_closed, connectivity=8)
            frame_lanes: list[dict] = []
            for lid in range(1, num_l):
                lx, ly, lw, lh, larea = [int(v) for v in l_stats[lid]]
                if larea < 120 or max(lw, lh) < 22:
                    continue
                comp_mask = (l_lbls == lid).astype(np.uint8)
                pts, lcol, lsty, arc_len = lane_polyline_from_mask(comp_mask, (lx, ly, lw, lh), img_bgr)
                if len(pts) < 2:
                    continue
                lbbox = clamp_box(lx - 4, ly - 4, lx + lw + 4, ly + lh + 4)
                locc = is_occluded_by_any(lbbox, occs, thresh=0.10)
                frame_lanes.append(
                    {
                        "points": pts,
                        "bbox": clamp_box(lx, ly, lx + lw, ly + lh),
                        "metric": arc_len,
                        "attrs": {"style": lsty, "color": lcol, "occluded": "true" if locc else "false"},
                    }
                )
            lane_per_frame.append(frame_lanes)

            # 3. crosswalk polygons
            cw_per_frame.append(extract_crosswalk_polygons(cw_mask, occs))

            # 4. traffic_light (fused YOLO COCO 9 + Mapillary 48)
            frame_tls: list[BoxObs] = []
            for yb in yolo_tl[fidx]:
                col = estimate_traffic_light_color(img_bgr, yb)
                tocc = is_occluded_by_any(yb, occs, thresh=0.15)
                frame_tls.append(
                    BoxObs(fidx, *yb, "yolo", {"color": col, "occluded": "true" if tocc else "false"})
                )
            for info in seg_infos:
                if info["label_id"] != MAP_TRAFFIC_LIGHT_ID or info.get("score", 0.0) < 0.45:
                    continue
                ys_m, xs_m = np.where(seg_map == info["id"])
                if len(xs_m) == 0:
                    continue
                mb = clamp_box(float(xs_m.min()), float(ys_m.min()), float(xs_m.max() + 1), float(ys_m.max() + 1))
                if (mb[2] - mb[0]) < 10 or (mb[3] - mb[1]) < 10:
                    continue
                if any(bbox_iou(mb, (t.x1, t.y1, t.x2, t.y2)) >= 0.35 for t in frame_tls):
                    continue
                col = estimate_traffic_light_color(img_bgr, mb)
                tocc = is_occluded_by_any(mb, occs, thresh=0.15)
                frame_tls.append(
                    BoxObs(fidx, *mb, "mapillary", {"color": col, "occluded": "true" if tocc else "false"})
                )
            tl_per_frame.append(frame_tls)

            # 5. traffic_sign (fused YOLO COCO 11 + Mapillary 50 Front Sign)
            frame_signs: list[BoxObs] = []
            for sb in yolo_stop[fidx]:
                socc = is_occluded_by_any(sb, occs, thresh=0.15)
                frame_signs.append(
                    BoxObs(fidx, *sb, "yolo_stop", {"group": "prohibitory", "occluded": "true" if socc else "false"})
                )
            for info in seg_infos:
                if info["label_id"] != MAP_TRAFFIC_SIGN_FRONT_ID or info.get("score", 0.0) < 0.45:
                    continue
                ys_m, xs_m = np.where(seg_map == info["id"])
                if len(xs_m) < 160:
                    continue
                sb = clamp_box(float(xs_m.min()), float(ys_m.min()), float(xs_m.max() + 1), float(ys_m.max() + 1))
                if (sb[2] - sb[0]) < 12 or (sb[3] - sb[1]) < 12:
                    continue
                if any(bbox_iou(sb, (s.x1, s.y1, s.x2, s.y2)) >= 0.35 for s in frame_signs):
                    continue
                grp = estimate_sign_group(img_bgr, sb)
                socc = is_occluded_by_any(sb, occs, thresh=0.15)
                frame_signs.append(
                    BoxObs(fidx, *sb, "mapillary", {"group": grp, "occluded": "true" if socc else "false"})
                )
            sign_per_frame.append(frame_signs)

        # Link tracks across 20 frames
        lane_tracks = link_poly_tracks(
            lane_per_frame, "lane", "polyline", max_age=2, min_iou=0.15, max_norm_dist=0.85, min_keep_frames=2, min_single_metric=55.0
        )
        cw_tracks = link_poly_tracks(
            cw_per_frame, "crosswalk", "polygon", max_age=3, min_iou=0.20, max_norm_dist=0.90, min_keep_frames=2, min_single_metric=3500.0
        )
        tl_tracks = link_box_tracks_hungarian(
            tl_per_frame, "traffic_light", max_age=3, min_iou=0.15, max_norm_dist=1.2, drop_short_tiny=True
        )
        smooth_traffic_light_colors(tl_tracks)
        sign_tracks = link_box_tracks_hungarian(
            sign_per_frame, "traffic_sign", max_age=3, min_iou=0.15, max_norm_dist=1.2, drop_short_tiny=True
        )
        for tr in sign_tracks:
            known_g = [o["attrs"]["group"] for o in tr.observations if o["attrs"]["group"] != "unknown"]
            if known_g:
                maj_g = Counter(known_g).most_common(1)[0][0]
                for o in tr.observations:
                    o["attrs"]["group"] = maj_g

        all_tracks: list[TrackObj] = []
        if drivable_track.observations:
            all_tracks.append(drivable_track)
        all_tracks.extend(cw_tracks)
        all_tracks.extend(tl_tracks)
        all_tracks.extend(sign_tracks)
        all_tracks.extend(lane_tracks)

        for new_id, tr in enumerate(all_tracks):
            tr.track_id = new_id

        xml_path = out_dir / f"team5_{cid}_prelabel.xml"
        xml_text = build_cvat_xml(f"team5_{cid}_prelabel", len(frame_paths), all_tracks)
        xml_path.write_text(xml_text, encoding="utf-8")
        validated_cnt = validate_xml(xml_path, expected_frames=len(frame_paths))

        if cid == "c01" and preview_c01 is not None:
            render_preview("c01", frame_paths, all_tracks, preview_c01)
        if cid == "c03" and preview_c03 is not None:
            render_preview("c03", frame_paths, all_tracks, preview_c03)

        by_lbl = {
            "drivable": 1 if drivable_track.observations else 0,
            "lane": len(lane_tracks),
            "crosswalk": len(cw_tracks),
            "traffic_light": len(tl_tracks),
            "traffic_sign": len(sign_tracks),
        }
        details = []
        for tr in all_tracks:
            vis = [o for o in tr.observations if o.get("outside", 0) == 0]
            first_attrs = vis[0]["attrs"] if vis else {}
            details.append(
                {
                    "track_id": tr.track_id,
                    "label": tr.label,
                    "shape_type": tr.shape_type,
                    "visible_frames": len(vis),
                    "first_frame": vis[0]["frame"] if vis else None,
                    "last_frame": vis[-1]["frame"] if vis else None,
                    "sample_attrs": first_attrs,
                }
            )
        summaries.append(
            {
                "clip_id": cid,
                "xml_file": xml_path.name,
                "stage_a_yolo": yolo_name,
                "stage_b_backbone": MAPILLARY_MODEL_ID,
                "low_vram_fallback_used": low_vram_fallback[0],
                "total_tracks": validated_cnt,
                "by_label": by_lbl,
                "tracks": details,
            }
        )
        print(
            f"  [Stage B Swin-L Mapillary] {cid}: tracks={validated_cnt} "
            f"(driv={by_lbl['drivable']}, lane={by_lbl['lane']}, cw={by_lbl['crosswalk']}, "
            f"tl={by_lbl['traffic_light']}, sign={by_lbl['traffic_sign']}) -> {xml_path.name}"
        )

    del model
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    return summaries


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--weights-dir", type=Path, default=Path.home() / ".cache" / "lab20_models")
    parser.add_argument("--clips", type=str, default="all")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--preview-c01", type=Path, default=None)
    parser.add_argument("--preview-c03", type=Path, default=None)
    parser.add_argument("--summary-json", type=Path, default=None)
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Running on device={device} (VRAM={torch.cuda.get_device_properties(0).total_memory/(1024**3):.2f} GB)" if device == "cuda" else "Running on CPU")

    clip_ids = [f"c{i:02d}" for i in range(1, 11)] if (args.all or args.clips == "all") else [c.strip() for c in args.clips.split(",") if c.strip()]

    yolo_name, cache = run_stage_a(clip_ids, args.workspace, args.weights_dir, device)
    summaries = run_stage_b(clip_ids, cache, args.workspace, args.weights_dir, device, yolo_name, args.preview_c01, args.preview_c03)

    if args.summary_json is not None:
        args.summary_json.parent.mkdir(parents=True, exist_ok=True)
        args.summary_json.write_text(json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved summary to {args.summary_json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

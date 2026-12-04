"""4-Model Domain-Specialized + Foundation Ensemble Pre-label Generator (CVAT for video 1.1 XML).

Sequential RTX 3060-safe (6 GB VRAM) 4-stage pipeline tailored per Road v2.0 class
(`drivable`, `lane`, `road_curb`, `stop_line`):
  - Stage A: YOLO26x (`yolo26x.pt`, `imgsz=1280`, CUDA) — dynamic traffic occluders
    ONLY (person/bicycle/car/motorcycle/bus/truck; NEVER exported, used strictly for
    `occluded="true"` and dynamic obstacle exclusion).
  - Stage B: YOLOP (`hustvl/YOLOP`, BDD100K 100k driving scenes, `640x384`, CUDA) —
    dedicated autonomous-driving Drivable Area (`da_seg`) + Lane Line (`ll_seg`) specialist.
  - Stage C: Meta SAM 3 (`D:/App/sam3.pt`, FP16, CUDA) — open-vocabulary semantic
    segmentation prompted per road class (`drivable road surface`, `road curb`,
    `lane marking`, `white stop line across road`).
  - Stage D: Mask2Former Swin-Large (`facebook/mask2former-swin-large-mapillary-vistas-panoptic`,
    216M, `736x1280`, FP16) — 25k street-level traffic panoptic backbone (`Road`, `Curb`,
    `Curb Cut`, `Barrier/Guard Rail`, `Lane Marking`, `Crosswalk`, `Traffic Light`) +
    class-specific multi-model fusion + Hungarian video tracking across 20 frames.
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import sys
import types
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
from ultralytics.models.sam import SAM3SemanticPredictor

IMG_W = 1280
IMG_H = 720
MAPILLARY_MODEL_ID = "facebook/mask2former-swin-large-mapillary-vistas-panoptic"
DEFAULT_SAM3_WEIGHTS = Path(r"D:\App\sam3.pt")

# Mapillary Vistas Panoptic IDs (verified from model config.json)
MAP_CURB_IDS = {2, 9}  # Curb, Curb Cut
MAP_BARRIER_IDS = {4, 5}  # Guard Rail, Barrier (bridge/median concrete edges e.g. c04)
MAP_ROAD_CORE_IDS = {7, 13, 14}  # Bike Lane, Road, Service Lane
MAP_CROSSWALK_IDS = {8, 23}  # Crosswalk - Plain, Lane Marking - Crosswalk
MAP_LANE_ID = 24  # Lane Marking - General
MAP_TRAFFIC_LIGHT_ID = 48  # Intersection context cue ONLY (never exported)
MAP_DRIVABLE_UNION_IDS = MAP_ROAD_CORE_IDS | MAP_CROSSWALK_IDS | {MAP_LANE_ID}
MAP_OCCLUDER_IDS = {19, 20, 21, 22, 52, 54, 55, 57, 61}  # Person, riders, vehicles

OCCLUDER_COCO_CLASSES = {0, 1, 2, 3, 5, 7}  # person, bicycle, car, motorcycle, bus, truck
SAM3_PROMPTS = [
    "drivable road surface",       # 0
    "road curb",                   # 1
    "lane marking",                # 2
    "white stop line across road", # 3
]

# Clip-specific non-annotatable HUD y-cutoff (c05 has 70mai GPS/speed/date HUD at y >= 672)
CLIP_HUD_MAX_Y = {"c05": 670}


@dataclass
class TrackObj:
    track_id: int
    label: str
    shape_type: str  # "polygon" or "polyline"
    observations: list[dict] = field(default_factory=list)


def pack_mask(mask: np.ndarray) -> np.ndarray:
    return np.packbits((mask > 0).astype(np.uint8).reshape(-1))


def unpack_mask(packed: np.ndarray) -> np.ndarray:
    return np.unpackbits(packed, count=IMG_H * IMG_W).reshape((IMG_H, IMG_W))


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


def clamp_pt(px: float, py: float, max_y: int = IMG_H) -> tuple[float, float]:
    return (
        max(0.0, min(float(IMG_W), float(px))),
        max(0.0, min(float(max_y), float(py))),
    )


def box_norm_dist(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ax, ay = 0.5 * (a[0] + a[2]), 0.5 * (a[1] + a[3])
    bx, by = 0.5 * (b[0] + b[2]), 0.5 * (b[1] + b[3])
    diag_a = math.hypot(a[2] - a[0], a[3] - a[1])
    diag_b = math.hypot(b[2] - b[0], b[3] - b[1])
    scale = max(20.0, 0.5 * (diag_a + diag_b))
    return math.hypot(ax - bx, ay - by) / scale


def polyline_length(pts: list[tuple[float, float]]) -> float:
    return sum(
        math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
        for k in range(len(pts) - 1)
    )


def simplify_polyline(pts: list[tuple[float, float]], eps: float = 3.0) -> list[tuple[float, float]]:
    if len(pts) <= 2:
        return pts
    arr = np.array(pts, dtype=np.float32).reshape(-1, 1, 2)
    approx = cv2.approxPolyDP(arr, eps, False).reshape(-1, 2)
    out = [(float(p[0]), float(p[1])) for p in approx]
    return out if len(out) >= 2 else [pts[0], pts[-1]]


def pca_polyline_from_mask(
    comp_mask: np.ndarray,
    max_y: int = IMG_H,
    min_pts: int = 4,
    max_pts: int = 12,
    step_px: float = 26.0,
) -> tuple[list[tuple[float, float]], float, float, float]:
    """Extract smooth ordered centerline polyline via PCA principal axis binning."""
    ys, xs = np.where(comp_mask > 0)
    if len(xs) < 16:
        return [], 0.0, 90.0, 1.0

    coords = np.column_stack([xs.astype(np.float64), ys.astype(np.float64)])
    mean = coords.mean(axis=0)
    centered = coords - mean
    cov = np.cov(centered.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    major_val = max(1e-6, float(eigvals[1]))
    minor_val = max(1e-6, float(eigvals[0]))
    v1 = eigvecs[:, 1]
    elong = math.sqrt(major_val / minor_val)

    angle_deg = abs(math.degrees(math.atan2(v1[1], v1[0])))
    if angle_deg > 90.0:
        angle_deg = 180.0 - angle_deg

    if angle_deg >= 35.0:
        if v1[1] < 0:
            v1 = -v1
    else:
        if v1[0] < 0:
            v1 = -v1

    proj = centered @ v1
    t_min, t_max = float(proj.min()), float(proj.max())
    span = t_max - t_min
    if span < 12.0:
        return [], 0.0, angle_deg, elong

    n_bins = max(min_pts, min(max_pts, int(round(span / step_px)) + 1))
    edges = np.linspace(t_min, t_max, n_bins + 1)
    pts: list[tuple[float, float]] = []
    for bi in range(n_bins):
        lo, hi = edges[bi], edges[bi + 1]
        sel = (proj >= lo) & (proj <= hi) if bi == n_bins - 1 else (proj >= lo) & (proj < hi)
        if np.any(sel):
            px = float(np.median(xs[sel]))
            py = float(np.median(ys[sel]))
            pts.append(clamp_pt(px, py, max_y=max_y))

    if len(pts) < 2:
        return [], 0.0, angle_deg, elong

    pts = simplify_polyline(pts, eps=2.5)
    arc_len = polyline_length(pts)
    return pts, arc_len, angle_deg, elong


def classify_lane_attributes(
    comp_mask: np.ndarray,
    pts: list[tuple[float, float]],
    arc_len: float,
    img_bgr: np.ndarray,
) -> tuple[str, str]:
    """Return (color, style) for a lane polyline."""
    ys, xs = np.where(comp_mask > 0)
    hsv_pix = cv2.cvtColor(img_bgr[ys, xs].reshape(-1, 1, 3), cv2.COLOR_BGR2HSV).reshape(-1, 3)
    yel = np.sum((hsv_pix[:, 0] >= 14) & (hsv_pix[:, 0] <= 38) & (hsv_pix[:, 1] >= 50) & (hsv_pix[:, 2] >= 75))
    color = "yellow" if (yel / max(1, len(hsv_pix))) >= 0.24 else "white"

    mean_width = float(len(xs)) / max(1.0, arc_len)
    is_double = False
    if arc_len >= 120.0 and mean_width >= 15.0 and len(pts) >= 2:
        mid_i = len(pts) // 2
        p0 = np.array(pts[max(0, mid_i - 1)], dtype=np.float64)
        p1 = np.array(pts[min(len(pts) - 1, mid_i + 1)], dtype=np.float64)
        d = p1 - p0
        dn = np.linalg.norm(d)
        if dn > 1.0:
            perp = np.array([-d[1] / dn, d[0] / dn])
            center = np.array(pts[mid_i], dtype=np.float64)
            gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
            samples = []
            for s in range(-18, 19):
                sx = int(round(center[0] + perp[0] * s))
                sy = int(round(center[1] + perp[1] * s))
                if 0 <= sx < IMG_W and 0 <= sy < IMG_H:
                    samples.append(float(gray[sy, sx]))
            if len(samples) >= 25:
                arr = np.array(samples)
                med = float(np.median(arr))
                bright = arr > (med + 22.0)
                transitions = int(np.sum((~bright[:-1]) & bright[1:]))
                if transitions >= 2:
                    is_double = True

    if is_double:
        style = "double"
    elif arc_len >= 115.0:
        style = "solid"
    else:
        style = "dashed"
    return color, style


def fuse_drivable_polygon(
    map_road: np.ndarray,
    sam3_road: np.ndarray,
    yolop_da: np.ndarray,
    occ_mask: np.ndarray,
    max_y: int = IMG_H,
) -> tuple[list[tuple[float, float]], np.ndarray] | None:
    """Weighted 3-model ensemble for drivable road surface (Mask2Former + SAM 3 + YOLOP)."""
    score = (
        0.45 * map_road.astype(np.float32)
        + 0.40 * sam3_road.astype(np.float32)
        + 0.15 * yolop_da.astype(np.float32)
    )
    fused = (score >= 0.42).astype(np.uint8)
    # Subtract dynamic vehicle/pedestrian masks so drivable wraps tightly around traffic
    fused = (fused & (1 - np.clip(occ_mask, 0, 1))).astype(np.uint8)
    if max_y < IMG_H:
        fused[max_y:, :] = 0
    fused[: int(0.38 * IMG_H), :] = 0

    # Smooth micro cracks while keeping crisp boundaries
    closed = cv2.morphologyEx(fused, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    closed = cv2.morphologyEx(closed, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < 2500:
        return None
    peri = cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, 0.0048 * peri, True)
    if len(approx) < 4:
        approx = cv2.approxPolyDP(largest, 0.003 * peri, True)
    pts = [clamp_pt(float(p[0]), float(p[1]), max_y=max_y) for p in approx.reshape(-1, 2)]
    if len(pts) < 3:
        return None
    mask_poly = np.zeros_like(fused)
    cv2.drawContours(mask_poly, [largest], -1, 1, thickness=-1)
    return pts, mask_poly


def extract_curb_polylines(
    sam3_curb: np.ndarray,
    map_curb: np.ndarray,
    barrier_mask: np.ndarray,
    drivable_mask: np.ndarray,
    occluders: list[tuple[float, float, float, float]],
    occ_mask: np.ndarray,
    max_y: int = IMG_H,
) -> tuple[list[dict], np.ndarray]:
    """Fuse SAM 3 high-conf curbs + Mapillary Curb/CurbCut + bridge concrete barrier base."""
    curb_union = ((sam3_curb > 0) | (map_curb > 0)).astype(np.uint8)
    bmask = barrier_mask.copy()
    if max_y < IMG_H:
        curb_union[max_y:, :] = 0
        bmask[max_y:, :] = 0
    curb_union[: int(0.42 * IMG_H), :] = 0
    bmask[: int(0.48 * IMG_H), :] = 0

    road_near = cv2.dilate(drivable_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
    road_contact = cv2.dilate(drivable_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    occ_dil = cv2.dilate(occ_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    road_or_occ_near = cv2.dilate(drivable_mask | occ_dil, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))

    # Smooth close to prevent fragmented curbs at night / behind poles
    curb_clean = cv2.morphologyEx(curb_union, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))

    out: list[dict] = []
    covered_mask = np.zeros_like(curb_clean)

    num_c, c_lbls, c_stats, _ = cv2.connectedComponentsWithStats(curb_clean, connectivity=8)
    for lid in range(1, num_c):
        cx, cy, cw, ch, carea = [int(v) for v in c_stats[lid]]
        if carea < 220 or max(cw, ch) < 55:
            continue
        comp = (c_lbls == lid).astype(np.uint8)
        if int(np.sum(comp & road_near)) < 30 and int(np.sum(comp & road_or_occ_near)) < 90:
            continue

        # Prefer the crisp road-facing base line where curb touches drivable road
        contact_strip = comp & road_contact
        if int(np.sum(contact_strip)) >= 50:
            pts, arc_len, _, _ = pca_polyline_from_mask(contact_strip, max_y=max_y, min_pts=4, max_pts=12, step_px=30.0)
            if arc_len < 45.0:
                pts, arc_len, _, _ = pca_polyline_from_mask(comp, max_y=max_y, min_pts=4, max_pts=12, step_px=30.0)
        else:
            pts, arc_len, _, _ = pca_polyline_from_mask(comp, max_y=max_y, min_pts=4, max_pts=12, step_px=30.0)

        if len(pts) < 2 or arc_len < 55.0:
            continue

        cbbox = clamp_box(cx - 4, cy - 4, cx + cw + 4, cy + ch + 4)
        occ_pix = int(np.sum(comp & occ_dil)) / max(1, carea)
        cocc = (occ_pix >= 0.12) or is_occluded_by_any(cbbox, occluders, thresh=0.10)
        out.append(
            {
                "points": pts,
                "bbox": clamp_box(cx, cy, cx + cw, cy + ch),
                "metric": arc_len,
                "attrs": {"occluded": "true" if cocc else "false"},
            }
        )
        covered_mask |= cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))

    # Fallback for bridge/highway concrete barriers touching road where Mapillary/SAM3 mark Guard Rail/Barrier (e.g. c04)
    barrier_edge = (bmask & road_contact) & (1 - np.clip(covered_mask, 0, 1))
    barrier_edge = cv2.morphologyEx(barrier_edge, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    num_b, b_lbls, b_stats, _ = cv2.connectedComponentsWithStats(barrier_edge, connectivity=8)
    for lid in range(1, num_b):
        bx, by, bw, bh, barea = [int(v) for v in b_stats[lid]]
        if barea < 220 or max(bw, bh) < 75:
            continue
        comp = (b_lbls == lid).astype(np.uint8)
        pts, arc_len, _, elong = pca_polyline_from_mask(comp, max_y=max_y, min_pts=4, max_pts=10, step_px=34.0)
        if len(pts) < 2 or arc_len < 75.0 or elong < 2.2:
            continue
        bbbox = clamp_box(bx - 4, by - 4, bx + bw + 4, by + bh + 4)
        bocc = is_occluded_by_any(bbbox, occluders, thresh=0.10)
        out.append(
            {
                "points": pts,
                "bbox": clamp_box(bx, by, bx + bw, by + bh),
                "metric": arc_len,
                "attrs": {"occluded": "true" if bocc else "false"},
            }
        )
        covered_mask |= cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))

    return out, (curb_clean | bmask).astype(np.uint8)


def extract_lanes_and_stoplines(
    map_lane: np.ndarray,
    sam3_lane: np.ndarray,
    sam3_stop: np.ndarray,
    yolop_ll: np.ndarray,
    cw_mask: np.ndarray,
    curb_barrier_mask: np.ndarray,
    drivable_mask: np.ndarray,
    img_bgr: np.ndarray,
    occluders: list[tuple[float, float, float, float]],
    occ_mask: np.ndarray,
    has_intersection_cue: bool,
    max_y: int = IMG_H,
) -> tuple[list[dict], list[dict]]:
    """Fuse Mapillary + SAM 3 + YOLOP for `lane` and `stop_line` with strict geometry verification."""
    cw_dil = cv2.dilate(cw_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    curb_dil = cv2.dilate(curb_barrier_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    road_dil = cv2.dilate(drivable_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    occ_dil = cv2.dilate(occ_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))

    # 1. Build clean 3-model lane mask:
    #    - Mapillary Lane (24) + SAM 3 high-conf lane (minus Crosswalk so zebra bars never leak!)
    #    - YOLOP BDD100K Lane Line Head (minus Crosswalk & Curb, verified by bright/yellow paint OR bridging core lane)
    core_lane = ((map_lane > 0) | (sam3_lane > 0)).astype(np.uint8)
    core_lane = (core_lane & (1 - np.clip(cw_dil, 0, 1)) & road_dil & (1 - np.clip(occ_mask, 0, 1))).astype(np.uint8)

    # Bright painted-road verification mask for YOLOP lane recovery (prevents hallucinating lanes on plain asphalt)
    hsv_full = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    v_full = hsv_full[:, :, 2].astype(np.float32)
    s_full = hsv_full[:, :, 1].astype(np.float32)
    h_full = hsv_full[:, :, 0]
    road_pixels = drivable_mask > 0
    road_v_med = float(np.median(v_full[road_pixels])) if int(np.sum(road_pixels)) > 500 else 100.0
    painted_white = (v_full >= max(118.0, road_v_med + 26.0)) & (s_full <= 75.0)
    painted_yellow = (h_full >= 14) & (h_full <= 38) & (s_full >= 48.0) & (v_full >= 75.0)
    painted_mask = (painted_white | painted_yellow).astype(np.uint8)

    yolop_clean = (
        (yolop_ll > 0)
        & (cw_dil == 0)
        & (curb_dil == 0)
        & (drivable_mask > 0)
        & (occ_mask == 0)
    ).astype(np.uint8)
    core_near = cv2.dilate(core_lane, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    yolop_verified = (yolop_clean & ((painted_mask > 0) | (core_near > 0))).astype(np.uint8)
    # Keep only elongated YOLOP recovery segments
    yolop_verified = cv2.morphologyEx(yolop_verified, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))

    fused_lane_mask = (core_lane | yolop_verified).astype(np.uint8)
    fused_lane_mask[: int(0.43 * IMG_H), :] = 0
    if max_y < IMG_H:
        fused_lane_mask[max_y:, :] = 0

    lane_closed = cv2.morphologyEx(fused_lane_mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    num_l, l_lbls, l_stats, _ = cv2.connectedComponentsWithStats(lane_closed, connectivity=8)

    lanes: list[dict] = []
    stop_candidates: list[dict] = []

    def try_add_stop_candidate(comp_mask: np.ndarray, lx: int, ly: int, lw: int, lh: int, larea: int, from_sam3: bool = False) -> bool:
        pts, arc_len, angle_deg, _ = pca_polyline_from_mask(comp_mask, max_y=max_y, min_pts=3, max_pts=8, step_px=36.0)
        if len(pts) < 2 or arc_len < 68.0:
            return False
        ys, xs = np.where(comp_mask > 0)
        cy = float(np.mean(ys))
        y_span = float(ys.max() - ys.min())
        hsv_pix = hsv_full[ys, xs]
        yel_ratio = float(np.sum((hsv_pix[:, 0] >= 14) & (hsv_pix[:, 0] <= 38) & (hsv_pix[:, 1] >= 50) & (hsv_pix[:, 2] >= 75))) / max(1, len(hsv_pix))
        cw_overlap = float(np.sum(comp_mask & cw_dil)) / max(1, larea)
        curb_overlap = float(np.sum(comp_mask & curb_dil)) / max(1, larea)
        road_overlap = float(np.sum(comp_mask & road_dil)) / max(1, larea)

        cnts, _ = cv2.findContours(comp_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        rect_w, rect_h = float(lw), float(lh)
        if cnts:
            _, (rw, rh), _ = cv2.minAreaRect(max(cnts, key=cv2.contourArea))
            rect_w, rect_h = max(rw, rh), min(rw, rh)
        rect_aspect = rect_w / max(1.0, rect_h)

        max_angle = 5.0 if from_sam3 else 4.5
        ok = (
            angle_deg <= max_angle
            and lw >= 70
            and y_span <= 26.0
            and (lw / max(1.0, float(lh))) >= 3.8
            and rect_aspect >= 3.8
            and rect_h <= 30.0
            and cy >= 0.50 * IMG_H
            and road_overlap >= 0.65
            and yel_ratio < 0.20
            and cw_overlap < 0.38
            and curb_overlap < 0.35
            and (has_intersection_cue or (from_sam3 and angle_deg <= 3.0 and lw >= 110) or (angle_deg <= 2.5 and lw >= 140))
        )
        if not ok:
            return False

        sbbox = clamp_box(lx, ly, lx + lw, ly + lh)
        if any(bbox_iou(sbbox, sc["bbox"]) >= 0.25 for sc in stop_candidates):
            return True
        occ_pix = float(np.sum(comp_mask & occ_dil)) / max(1, larea)
        socc = (occ_pix >= 0.10) or is_occluded_by_any(clamp_box(lx - 6, ly - 8, lx + lw + 6, ly + lh + 8), occluders, thresh=0.08)
        stop_candidates.append(
            {
                "points": pts,
                "bbox": sbbox,
                "metric": arc_len,
                "y_mean": cy,
                "x_min": float(lx),
                "x_max": float(lx + lw),
                "attrs": {"occluded": "true" if socc else "false"},
            }
        )
        return True

    # 2. First check dedicated SAM 3 "white stop line across road" masks (strictly inside road + flat horizontal)
    s3_stop = (sam3_stop > 0).astype(np.uint8)
    s3_stop[: int(0.49 * IMG_H), :] = 0
    if max_y < IMG_H:
        s3_stop[max_y:, :] = 0
    s3_stop = (s3_stop & road_dil & (1 - np.clip(cw_dil, 0, 1)) & (1 - np.clip(curb_dil, 0, 1))).astype(np.uint8)
    num_s3, s3_lbls, s3_stats, _ = cv2.connectedComponentsWithStats(s3_stop, connectivity=8)
    for sid in range(1, num_s3):
        sx, sy, sw, sh, sarea = [int(v) for v in s3_stats[sid]]
        if sarea < 140 or sw < 70:
            continue
        try_add_stop_candidate((s3_lbls == sid).astype(np.uint8), sx, sy, sw, sh, sarea, from_sam3=True)

    # 3. Classify each fused road marking component into `stop_line` vs `lane`
    for lid in range(1, num_l):
        lx, ly, lw, lh, larea = [int(v) for v in l_stats[lid]]
        if larea < 110 or max(lw, lh) < 22:
            continue
        comp_mask = (l_lbls == lid).astype(np.uint8)
        if int(np.sum(comp_mask & road_dil)) < 25:
            continue

        if try_add_stop_candidate(comp_mask, lx, ly, lw, lh, larea, from_sam3=False):
            continue

        pts, arc_len, angle_deg, elong = pca_polyline_from_mask(comp_mask, max_y=max_y, min_pts=4, max_pts=10, step_px=24.0)
        if len(pts) < 2 or arc_len < 24.0:
            continue
        # Reject short horizontal arrow/text fragments, keep outer perspective edge lanes
        if angle_deg <= 14.0 and arc_len < 78.0:
            continue
        if elong < 1.8 and arc_len < 60.0:
            continue

        lcol, lsty = classify_lane_attributes(comp_mask, pts, arc_len, img_bgr)
        lbbox = clamp_box(lx - 4, ly - 4, lx + lw + 4, ly + lh + 4)
        occ_pix = float(np.sum(comp_mask & occ_dil)) / max(1, larea)
        locc = (occ_pix >= 0.12) or is_occluded_by_any(lbbox, occluders, thresh=0.10)
        lanes.append(
            {
                "points": pts,
                "bbox": clamp_box(lx, ly, lx + lw, ly + lh),
                "metric": arc_len,
                "attrs": {"style": lsty, "color": lcol, "occluded": "true" if locc else "false"},
            }
        )

    # 4. Pre-crosswalk intersection stop_line booster (YOLOP horizontal bar + white-paint ridge right below Crosswalk)
    if int(np.sum(cw_mask)) >= 1500:
        cw_ys, _ = np.where(cw_mask > 0)
        cw_bottom = int(np.percentile(cw_ys, 92))
        y1_roi = max(int(0.51 * IMG_H), cw_bottom - 4)
        y2_roi = min(max_y - 4, cw_bottom + 95)
        if y2_roi - y1_roi >= 18:
            road_roi = (
                (drivable_mask[y1_roi:y2_roi, :] > 0)
                & (cw_dil[y1_roi:y2_roi, :] == 0)
                & (occ_mask[y1_roi:y2_roi, :] == 0)
                & (curb_dil[y1_roi:y2_roi, :] == 0)
            )
            if int(np.sum(road_roi)) >= 800:
                v_roi = v_full[y1_roi:y2_roi, :]
                s_roi = s_full[y1_roi:y2_roi, :]
                roi_med = float(np.median(v_roi[road_roi]))
                white_thr = max(128.0, roi_med + 36.0)
                # Accept either crisp bright-white paint OR YOLOP horizontal line reinforced by bright paint
                bright_bar = road_roi & (v_roi >= white_thr) & (s_roi <= 64.0)
                yolop_bar = road_roi & (yolop_ll[y1_roi:y2_roi, :] > 0) & (v_roi >= max(110.0, roi_med + 18.0)) & (s_roi <= 72.0)
                combo_bar = (bright_bar | yolop_bar).astype(np.uint8)
                horiz = cv2.morphologyEx(combo_bar, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (31, 3)))
                horiz = cv2.morphologyEx(horiz, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (29, 5)))
                num_h, h_lbls, h_stats, _ = cv2.connectedComponentsWithStats(horiz, connectivity=8)
                for hid in range(1, num_h):
                    hx, hy, hw, hh, harea = [int(v) for v in h_stats[hid]]
                    if hw < 90 or hh > 22 or (hw / max(1.0, float(hh))) < 5.0 or harea < 260:
                        continue
                    hy_abs = hy + y1_roi
                    comp_h = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
                    comp_h[y1_roi:y2_roi, :][h_lbls == hid] = 1
                    try_add_stop_candidate(comp_h, hx, hy_abs, hw, hh, harea, from_sam3=False)

    # 5. Merge collinear horizontal stop_line segments split by a motorbike/pedestrian into 1 track + occluded=true
    stop_candidates.sort(key=lambda d: (d["y_mean"], d["x_min"]))
    merged_stops: list[dict] = []
    for cand in stop_candidates:
        merged = False
        for prev in merged_stops:
            if abs(cand["y_mean"] - prev["y_mean"]) <= 20.0 and (cand["x_min"] - prev["x_max"]) <= 220.0:
                all_pts = sorted(prev["points"] + cand["points"], key=lambda p: p[0])
                all_pts = simplify_polyline(all_pts, eps=3.0)
                prev["points"] = all_pts
                prev["x_min"] = min(prev["x_min"], cand["x_min"])
                prev["x_max"] = max(prev["x_max"], cand["x_max"])
                prev["y_mean"] = float(np.mean([p[1] for p in all_pts]))
                prev["bbox"] = clamp_box(
                    min(prev["bbox"][0], cand["bbox"][0]),
                    min(prev["bbox"][1], cand["bbox"][1]),
                    max(prev["bbox"][2], cand["bbox"][2]),
                    max(prev["bbox"][3], cand["bbox"][3]),
                )
                prev["metric"] = polyline_length(all_pts)
                prev["attrs"]["occluded"] = "true"
                merged = True
                break
        if not merged:
            merged_stops.append(cand)

    stop_lines = [
        {"points": s["points"], "bbox": s["bbox"], "metric": s["metric"], "attrs": s["attrs"]}
        for s in merged_stops
    ]
    return lanes, stop_lines


def link_poly_tracks(
    per_frame_items: list[list[dict]],
    label: str,
    shape_type: str,
    max_age: int = 3,
    min_iou: float = 0.15,
    max_norm_dist: float = 0.85,
    min_keep_frames: int = 2,
    min_single_metric: float = 80.0,
) -> list[TrackObj]:
    """Link polyline/polygon detections across frames 0..19 via Hungarian matching."""
    active: list[dict] = []
    finished: list[dict] = []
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
            if label == "lane":
                maj_col = Counter(o["attrs"]["color"] for o in tr.observations).most_common(1)[0][0]
                maj_sty = Counter(o["attrs"]["style"] for o in tr.observations).most_common(1)[0][0]
                for o in tr.observations:
                    o["attrs"]["color"] = maj_col
                    o["attrs"]["style"] = maj_sty
            kept_tracks.append(tr)
    return kept_tracks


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
        ("road_curb", "polyline", [("occluded", "checkbox", "false")]),
        ("drivable", "polygon", [("occluded", "checkbox", "false")]),
        ("stop_line", "polyline", [("occluded", "checkbox", "false")]),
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
        pts_str = ";".join(f"{px:.1f},{py:.1f}" for px, py in obs["points"])
        sel = ET.SubElement(
            parent,
            tr.shape_type,
            {
                "frame": str(frame_val),
                "outside": str(outside_val),
                "occluded": occ_flag,
                "keyframe": "1",
                "points": pts_str,
                "z_order": "0",
            },
        )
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
    allowed_labels = {"lane", "road_curb", "drivable", "stop_line"}
    tree = ET.parse(xml_path)
    root = tree.getroot()
    if root.tag != "annotations":
        raise ValueError(f"{xml_path}: root tag != annotations")
    tracks = root.findall("track")
    for tr in tracks:
        if tr.attrib.get("label") not in allowed_labels:
            raise ValueError(f"{xml_path}: unexpected label {tr.attrib.get('label')}")
        for el in list(tr):
            fr = int(el.attrib["frame"])
            if not (0 <= fr < expected_frames):
                raise ValueError(f"{xml_path}: frame {fr} out of bounds")
            if el.tag not in ("polygon", "polyline"):
                raise ValueError(f"{xml_path}: unexpected shape {el.tag}")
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
        "drivable": (94, 197, 34),   # green
        "lane": (248, 189, 56),      # sky cyan
        "road_curb": (11, 158, 245), # amber/orange
        "stop_line": (68, 68, 239),  # bright red
    }

    for fidx in sample_indices:
        img = cv2.imread(str(frame_paths[fidx]))
        overlay = img.copy()
        for tr in tracks:
            obs = next((o for o in tr.observations if o["frame"] == fidx and o.get("outside", 0) == 0), None)
            if obs is None:
                continue
            col = colors.get(tr.label, (200, 200, 200))
            pts = np.array([[int(round(px)), int(round(py))] for px, py in obs["points"]], dtype=np.int32)
            if tr.shape_type == "polygon":
                cv2.fillPoly(overlay, [pts], col)
                cv2.polylines(img, [pts], True, col, 3)
                cx = int(np.mean(pts[:, 0]))
                cy = max(35, min(IMG_H - 20, int(np.min(pts[:, 1])) + 28))
                tag = f"T{tr.track_id:02d} drivable"
                if obs["attrs"].get("occluded") == "true":
                    tag += " [occ]"
                cv2.putText(img, tag, (max(10, cx - 75), cy), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            else:
                if tr.label == "lane":
                    lcol = (0, 235, 255) if obs["attrs"].get("color") == "yellow" else col
                    thick = 4
                    tag = f"T{tr.track_id:02d} lane({obs['attrs'].get('style', '')[:3]})"
                elif tr.label == "road_curb":
                    lcol = col
                    thick = 5
                    tag = f"T{tr.track_id:02d} curb"
                else:
                    lcol = col
                    thick = 6
                    tag = f"T{tr.track_id:02d} stop_line"
                if obs["attrs"].get("occluded") == "true":
                    tag += "[occ]"
                cv2.polylines(img, [pts], False, lcol, thick)
                mx, my = pts[len(pts) // 2]
                cv2.putText(
                    img,
                    tag,
                    (max(8, int(mx) - 35), max(24, int(my) - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.50,
                    lcol,
                    2,
                )

        blended = cv2.addWeighted(overlay, 0.22, img, 0.78, 0)
        cv2.rectangle(blended, (12, 12), (430, 48), (15, 23, 42), -1)
        cv2.putText(
            blended,
            f"{cid} f{fidx+1:03d} (4-Model Ensemble + SAM3)",
            (22, 37),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.62,
            (255, 255, 255),
            2,
        )
        panels.append(cv2.resize(blended, (960, 540)))

    grid = np.vstack([np.hstack([panels[0], panels[1]]), np.hstack([panels[2], panels[3]])])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), grid, [cv2.IMWRITE_JPEG_QUALITY, 90])


# ---------------------------------------------------------------------------
# Stage A: YOLO26x dynamic occluder detection ONLY
# ---------------------------------------------------------------------------
def run_stage_a_yolo(
    clip_ids: list[str],
    workspace: Path,
    weights_dir: Path,
    device: str,
) -> tuple[str, dict[str, dict]]:
    weights_dir.mkdir(parents=True, exist_ok=True)
    yolo = None
    yolo_name = ""
    for model_name in ("yolo26x.pt", "yolo11x.pt"):
        try:
            wpath = weights_dir / model_name
            print(f"[Stage A] Loading {model_name} (occluders only)...")
            yolo = YOLO(str(wpath))
            yolo_name = model_name
            break
        except Exception as exc:
            print(f"WARNING: Failed to load {model_name}: {exc}")
    if yolo is None:
        raise RuntimeError("Both yolo26x.pt and yolo11x.pt failed to load")

    cache: dict[str, dict] = {}
    target_classes = sorted(OCCLUDER_COCO_CLASSES)
    for cid in clip_ids:
        frame_paths = sorted((workspace / "frames" / cid).glob("*.jpg"))
        if len(frame_paths) != 20:
            raise RuntimeError(f"{cid}: expected 20 JPGs, got {len(frame_paths)}")
        occ_frames: list[list[tuple[float, float, float, float]]] = []
        for fp in frame_paths:
            res = yolo.predict(
                str(fp),
                conf=0.25,
                classes=target_classes,
                imgsz=1280,
                device=device,
                verbose=False,
            )[0]
            occ_list = []
            if res.boxes is not None and len(res.boxes) > 0:
                for box in res.boxes.xyxy.cpu().numpy():
                    cb = clamp_box(*box)
                    if (cb[2] - cb[0]) >= 8 and (cb[3] - cb[1]) >= 8:
                        occ_list.append(cb)
            occ_frames.append(occ_list)
        cache[cid] = {"frame_paths": frame_paths, "occluders": occ_frames}
        print(f"  [Stage A {yolo_name}] {cid}: 20 frames cached")

    del yolo
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    return yolo_name, cache


# ---------------------------------------------------------------------------
# Stage B: YOLOP (BDD100K specialized Drivable Area + Lane Line model)
# ---------------------------------------------------------------------------
def run_stage_b_yolop(
    clip_ids: list[str],
    cache: dict[str, dict],
    weights_dir: Path,
    device: str,
) -> bool:
    yolop_root = weights_dir / "YOLOP"
    ckpt_path = yolop_root / "weights" / "End-to-end.pth"
    if not ckpt_path.exists():
        print(f"WARNING: YOLOP weights not found at {ckpt_path}; skipping Stage B.")
        for cid in clip_ids:
            empty = pack_mask(np.zeros((IMG_H, IMG_W), np.uint8))
            cache[cid]["yolop_da"] = [empty] * 20
            cache[cid]["yolop_ll"] = [empty] * 20
        return False

    if "prefetch_generator" not in sys.modules:
        pg = types.ModuleType("prefetch_generator")
        pg.BackgroundGenerator = object
        sys.modules["prefetch_generator"] = pg
    if str(yolop_root) not in sys.path:
        sys.path.insert(0, str(yolop_root))
    from lib.models.YOLOP import get_net

    print(f"[Stage B] Loading YOLOP (BDD100K) from {ckpt_path}...")
    model = get_net(None)
    ckpt = torch.load(str(ckpt_path), map_location=device, weights_only=False)
    model.load_state_dict(ckpt["state_dict"])
    model = model.to(device).eval()

    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    for cid in clip_ids:
        da_list: list[np.ndarray] = []
        ll_list: list[np.ndarray] = []
        for fp in cache[cid]["frame_paths"]:
            bgr = cv2.imread(str(fp))
            resized = cv2.resize(bgr, (640, 360), interpolation=cv2.INTER_LINEAR)
            padded = cv2.copyMakeBorder(resized, 12, 12, 0, 0, cv2.BORDER_CONSTANT, value=(114, 114, 114))
            rgb = cv2.cvtColor(padded, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
            rgb = (rgb - mean) / std
            ten = torch.from_numpy(rgb.transpose(2, 0, 1)).unsqueeze(0).to(device)
            with torch.no_grad():
                _, da_out, ll_out = model(ten)
            da_prob = torch.softmax(da_out, dim=1)[0, 1, 12:372, :].cpu().numpy()
            ll_prob = torch.softmax(ll_out, dim=1)[0, 1, 12:372, :].cpu().numpy()
            da_full = (cv2.resize(da_prob, (IMG_W, IMG_H), interpolation=cv2.INTER_LINEAR) >= 0.50).astype(np.uint8)
            ll_full = (cv2.resize(ll_prob, (IMG_W, IMG_H), interpolation=cv2.INTER_LINEAR) >= 0.52).astype(np.uint8)
            da_list.append(pack_mask(da_full))
            ll_list.append(pack_mask(ll_full))
        cache[cid]["yolop_da"] = da_list
        cache[cid]["yolop_ll"] = ll_list
        print(f"  [Stage B YOLOP BDD100K] {cid}: 20 frames cached")

    del model, ckpt
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    return True


# ---------------------------------------------------------------------------
# Stage C: Meta SAM 3 (Text-prompted Semantic Segmentation per Road Class)
# ---------------------------------------------------------------------------
def run_stage_c_sam3(
    clip_ids: list[str],
    cache: dict[str, dict],
    sam3_weights: Path,
    device: str,
    sam3_imgsz: int = 784,
) -> tuple[bool, int]:
    if not sam3_weights.exists():
        print(f"WARNING: SAM 3 weights not found at {sam3_weights}; skipping Stage C.")
        for cid in clip_ids:
            empty = pack_mask(np.zeros((IMG_H, IMG_W), np.uint8))
            cache[cid]["sam3_road"] = [empty] * 20
            cache[cid]["sam3_curb"] = [empty] * 20
            cache[cid]["sam3_lane"] = [empty] * 20
            cache[cid]["sam3_stop"] = [empty] * 20
        return False, 0

    print(f"[Stage C] Loading SAM 3 from {sam3_weights} (imgsz={sam3_imgsz}, FP16)...")
    active_imgsz = sam3_imgsz

    def make_pred(isz: int) -> SAM3SemanticPredictor:
        p = SAM3SemanticPredictor(
            overrides=dict(
                conf=0.20,
                task="segment",
                mode="predict",
                model=str(sam3_weights),
                imgsz=isz,
                half=(device == "cuda"),
                device=device,
                save=False,
                verbose=False,
            )
        )
        p.setup_model()
        return p

    predictor = make_pred(active_imgsz)

    for cid in clip_ids:
        s_road: list[np.ndarray] = []
        s_curb: list[np.ndarray] = []
        s_lane: list[np.ndarray] = []
        s_stop: list[np.ndarray] = []

        for fp in cache[cid]["frame_paths"]:
            try:
                predictor.set_image(str(fp))
                res = predictor(text=SAM3_PROMPTS)[0]
            except torch.cuda.OutOfMemoryError:
                print(f"WARNING: SAM 3 OOM at imgsz={active_imgsz}, falling back to 644...")
                del predictor
                gc.collect()
                torch.cuda.empty_cache()
                active_imgsz = 644
                predictor = make_pred(active_imgsz)
                predictor.set_image(str(fp))
                res = predictor(text=SAM3_PROMPTS)[0]

            m_road = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
            m_curb = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
            m_lane = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
            m_stop = np.zeros((IMG_H, IMG_W), dtype=np.uint8)

            if res.masks is not None and res.boxes is not None and len(res.masks) > 0:
                masks_np = res.masks.data.cpu().numpy()
                cls_np = res.boxes.cls.cpu().numpy().astype(int)
                conf_np = res.boxes.conf.cpu().numpy()
                for m_raw, c_id, cf in zip(masks_np, cls_np, conf_np):
                    if m_raw.shape != (IMG_H, IMG_W):
                        m_bin = (cv2.resize(m_raw.astype(np.float32), (IMG_W, IMG_H), interpolation=cv2.INTER_NEAREST) > 0.5)
                    else:
                        m_bin = m_raw > 0.5
                    # Per-class calibrated confidence thresholds verified from visual probes
                    if c_id == 0 and cf >= 0.25:
                        m_road[m_bin] = 1
                    elif c_id == 1 and cf >= 0.38:
                        m_curb[m_bin] = 1
                    elif c_id == 2 and cf >= 0.44:
                        m_lane[m_bin] = 1
                    elif c_id == 3 and cf >= 0.22:
                        m_stop[m_bin] = 1

            s_road.append(pack_mask(m_road))
            s_curb.append(pack_mask(m_curb))
            s_lane.append(pack_mask(m_lane))
            s_stop.append(pack_mask(m_stop))

        cache[cid]["sam3_road"] = s_road
        cache[cid]["sam3_curb"] = s_curb
        cache[cid]["sam3_lane"] = s_lane
        cache[cid]["sam3_stop"] = s_stop
        print(f"  [Stage C SAM 3 imgsz={active_imgsz}] {cid}: 20 frames cached")

    del predictor
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    return True, active_imgsz


# ---------------------------------------------------------------------------
# Stage D: Mask2Former Swin-Large (Mapillary Vistas) + 4-Model Ensemble Fusion
# ---------------------------------------------------------------------------
def infer_panoptic_one(
    pil_img: Image.Image,
    processor: AutoImageProcessor,
    model: Mask2FormerForUniversalSegmentation,
    device: str,
    low_vram_fallback: list[bool],
) -> tuple[np.ndarray, list[dict]]:
    def _forward(img_in: Image.Image, custom_size: dict) -> tuple[np.ndarray, list[dict]]:
        inputs = processor(images=img_in, size=custom_size, return_tensors="pt").to(device)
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
        print("WARNING: Mask2Former OOM at 736x1280, switching to 640x1024 input")
        if device == "cuda":
            torch.cuda.empty_cache()
        low_vram_fallback[0] = True
        return _forward(pil_img, {"shortest_edge": 640, "longest_edge": 1024})


def run_stage_d_mapillary_and_fuse(
    clip_ids: list[str],
    cache: dict[str, dict],
    workspace: Path,
    weights_dir: Path,
    device: str,
    yolo_name: str,
    used_yolop: bool,
    used_sam3: bool,
    sam3_imgsz: int,
    preview_dir: Path | None,
) -> list[dict]:
    local_backbone = weights_dir / "mapillary_swinl_panoptic"
    backbone_src = str(local_backbone) if (local_backbone / "model.safetensors").exists() else MAPILLARY_MODEL_ID
    print(f"[Stage D] Loading Mask2Former Swin-L Mapillary from {backbone_src}...")
    processor = AutoImageProcessor.from_pretrained(backbone_src)
    model = Mask2FormerForUniversalSegmentation.from_pretrained(backbone_src).to(device).eval()

    low_vram_fallback = [False]
    out_dir = workspace / "cvat_export" / "prelabel"
    out_dir.mkdir(parents=True, exist_ok=True)
    summaries: list[dict] = []

    for cid in clip_ids:
        entry = cache[cid]
        frame_paths: list[Path] = entry["frame_paths"]
        occluders_all = entry["occluders"]
        max_y = CLIP_HUD_MAX_Y.get(cid, IMG_H)

        drivable_track = TrackObj(track_id=0, label="drivable", shape_type="polygon")
        last_good_pts = None
        in_gap = False

        lane_per_frame: list[list[dict]] = []
        curb_per_frame: list[list[dict]] = []
        stop_per_frame: list[list[dict]] = []

        for fidx, fp in enumerate(frame_paths):
            img_bgr = cv2.imread(str(fp))
            pil_img = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
            seg_map, seg_infos = infer_panoptic_one(pil_img, processor, model, device, low_vram_fallback)

            id2cls = {info["id"]: info["label_id"] for info in seg_infos}
            occs = occluders_all[fidx]

            def build_mask(class_ids: set[int]) -> np.ndarray:
                sids = [sid for sid, lid in id2cls.items() if lid in class_ids]
                return np.isin(seg_map, sids).astype(np.uint8) if sids else np.zeros((IMG_H, IMG_W), np.uint8)

            map_road = build_mask(MAP_DRIVABLE_UNION_IDS)
            cw_mask = build_mask(MAP_CROSSWALK_IDS)
            map_lane = build_mask({MAP_LANE_ID})
            map_curb = build_mask(MAP_CURB_IDS)
            barrier_mask = build_mask(MAP_BARRIER_IDS)
            occ_mask = build_mask(MAP_OCCLUDER_IDS)

            yolop_da = unpack_mask(entry["yolop_da"][fidx])
            yolop_ll = unpack_mask(entry["yolop_ll"][fidx])
            sam3_road = unpack_mask(entry["sam3_road"][fidx])
            sam3_curb = unpack_mask(entry["sam3_curb"][fidx])
            sam3_lane = unpack_mask(entry["sam3_lane"][fidx])
            sam3_stop = unpack_mask(entry["sam3_stop"][fidx])

            # 1. Fused drivable polygon (Mask2Former + SAM 3 + YOLOP - dynamic vehicles)
            driv_res = fuse_drivable_polygon(map_road, sam3_road, yolop_da, occ_mask, max_y=max_y)
            if driv_res is not None:
                d_pts, d_mask = driv_res
                d_area = max(1, int(np.sum(d_mask)))
                occ_canvas = occ_mask.copy()
                for ox1, oy1, ox2, oy2 in occs:
                    occ_canvas[int(oy1) : int(oy2), int(ox1) : int(ox2)] = 1
                driv_occ = (np.sum(d_mask & occ_canvas) / d_area) >= 0.14
                drivable_track.observations.append(
                    {"frame": fidx, "outside": 0, "points": d_pts, "attrs": {"occluded": "true" if driv_occ else "false"}}
                )
                last_good_pts = d_pts
                in_gap = False
                active_drivable = d_mask
            else:
                active_drivable = map_road
                if last_good_pts is not None and not in_gap:
                    drivable_track.observations.append(
                        {"frame": fidx, "outside": 1, "points": last_good_pts, "attrs": {"occluded": "false"}}
                    )
                    in_gap = True

            # 2. Fused road_curb polylines (SAM 3 + Mapillary Curb/CurbCut + Bridge Barrier)
            f_curbs, curb_barrier_union = extract_curb_polylines(
                sam3_curb, map_curb, barrier_mask, active_drivable, occs, occ_mask, max_y=max_y
            )
            curb_per_frame.append(f_curbs)

            # 3. Fused lane + 4. stop_line polylines (Mapillary + SAM 3 + YOLOP)
            has_tl = any(info["label_id"] == MAP_TRAFFIC_LIGHT_ID and info.get("score", 0.0) >= 0.50 for info in seg_infos)
            has_intersection_cue = has_tl or (int(np.sum(cw_mask)) >= 1200)
            f_lanes, f_stops = extract_lanes_and_stoplines(
                map_lane,
                sam3_lane,
                sam3_stop,
                yolop_ll,
                cw_mask,
                curb_barrier_union,
                active_drivable,
                img_bgr,
                occs,
                occ_mask,
                has_intersection_cue=has_intersection_cue,
                max_y=max_y,
            )
            lane_per_frame.append(f_lanes)
            stop_per_frame.append(f_stops)

        # Link tracks across 20 frames
        curb_tracks = link_poly_tracks(
            curb_per_frame, "road_curb", "polyline", max_age=3, min_iou=0.12, max_norm_dist=0.85, min_keep_frames=2, min_single_metric=120.0
        )
        lane_tracks = link_poly_tracks(
            lane_per_frame, "lane", "polyline", max_age=2, min_iou=0.15, max_norm_dist=0.85, min_keep_frames=2, min_single_metric=70.0
        )
        stop_tracks = link_poly_tracks(
            stop_per_frame, "stop_line", "polyline", max_age=3, min_iou=0.15, max_norm_dist=0.85, min_keep_frames=2, min_single_metric=9999.0
        )

        all_tracks: list[TrackObj] = []
        if drivable_track.observations:
            all_tracks.append(drivable_track)
        all_tracks.extend(stop_tracks)
        all_tracks.extend(curb_tracks)
        all_tracks.extend(lane_tracks)

        for new_id, tr in enumerate(all_tracks):
            tr.track_id = new_id

        xml_path = out_dir / f"team5_{cid}_prelabel.xml"
        xml_text = build_cvat_xml(f"team5_{cid}_prelabel", len(frame_paths), all_tracks)
        xml_path.write_text(xml_text, encoding="utf-8")
        validated_cnt = validate_xml(xml_path, expected_frames=len(frame_paths))

        if preview_dir is not None:
            render_preview(cid, frame_paths, all_tracks, preview_dir / f"{cid}_ensemble_4cls.jpg")

        by_lbl = {
            "drivable": 1 if drivable_track.observations else 0,
            "lane": len(lane_tracks),
            "road_curb": len(curb_tracks),
            "stop_line": len(stop_tracks),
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
                "models": {
                    "stage_a_occluder": yolo_name,
                    "stage_b_driving": "hustvl/YOLOP (BDD100K)" if used_yolop else "disabled",
                    "stage_c_foundation": f"Meta SAM 3 (sam3.pt, imgsz={sam3_imgsz})" if used_sam3 else "disabled",
                    "stage_d_panoptic": MAPILLARY_MODEL_ID,
                },
                "low_vram_fallback_used": low_vram_fallback[0],
                "total_tracks": validated_cnt,
                "by_label": by_lbl,
                "tracks": details,
            }
        )
        print(
            f"  [Stage D 4-Model Ensemble] {cid}: tracks={validated_cnt} "
            f"(driv={by_lbl['drivable']}, lane={by_lbl['lane']}, curb={by_lbl['road_curb']}, "
            f"stop={by_lbl['stop_line']}) -> {xml_path.name}"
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
    parser.add_argument("--sam3-weights", type=Path, default=DEFAULT_SAM3_WEIGHTS)
    parser.add_argument("--sam3-imgsz", type=int, default=784)
    parser.add_argument("--clips", type=str, default="all")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--preview-dir", type=Path, default=None)
    parser.add_argument("--summary-json", type=Path, default=None)
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Running 4-Model Road Ensemble on device={device} (VRAM={torch.cuda.get_device_properties(0).total_memory/(1024**3):.2f} GB)" if device == "cuda" else "Running on CPU")

    clip_ids = [f"c{i:02d}" for i in range(1, 11)] if (args.all or args.clips == "all") else [c.strip() for c in args.clips.split(",") if c.strip()]

    yolo_name, cache = run_stage_a_yolo(clip_ids, args.workspace, args.weights_dir, device)
    used_yolop = run_stage_b_yolop(clip_ids, cache, args.weights_dir, device)
    used_sam3, sam3_imgsz = run_stage_c_sam3(clip_ids, cache, args.sam3_weights, device, sam3_imgsz=args.sam3_imgsz)
    summaries = run_stage_d_mapillary_and_fuse(
        clip_ids, cache, args.workspace, args.weights_dir, device,
        yolo_name, used_yolop, used_sam3, sam3_imgsz, args.preview_dir,
    )

    if args.summary_json is not None:
        args.summary_json.parent.mkdir(parents=True, exist_ok=True)
        args.summary_json.write_text(json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved ensemble summary to {args.summary_json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

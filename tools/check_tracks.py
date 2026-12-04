"""Automated CVAT for video 1.1 track auditor (QCV-21..24, schema & format) for Lab Day 20 - BFTS."""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import numpy as np

ALLOWED_LABELS = {"drivable", "lane", "road_curb", "stop_line"}
FORBIDDEN_LABELS = {"car", "motorbike", "motorcycle", "person", "bicycle", "bus", "truck", "pedestrian"}
NUM_FRAMES = 20


def _parse_pts(raw: str) -> np.ndarray:
    pts = []
    for p in raw.split(";"):
        p = p.strip()
        if not p:
            continue
        xs, ys = p.split(",")
        pts.append([float(xs), float(ys)])
    return np.array(pts, dtype=np.float32) if pts else np.zeros((0, 2), dtype=np.float32)


def _attr_sig(label: str, ch: ET.Element) -> str:
    attrs = {a.attrib["name"]: (a.text or "").strip() for a in ch.findall("attribute")}
    occ_xml = ch.attrib.get("occluded", "0") == "1"
    occ_str = attrs.get("occluded", str(occ_xml).lower())
    if label == "lane":
        return f"{attrs.get('style', '?')}|{attrs.get('color', '?')}|{occ_str}"
    return occ_str


def audit_xml(xml_path: Path, strict_clean: bool = False) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        root = ET.parse(xml_path).getroot()
    except Exception as e:
        return {"file": xml_path.name, "tracks": 0, "errors": [f"XML parse error: {e}"], "warnings": []}

    tracks = root.findall("track")
    images = root.findall("image")
    if len(images) > 0 or len(tracks) == 0:
        errors.append(f"Format is not CVAT for video 1.1 (tracks={len(tracks)}, images={len(images)})")
        return {"file": xml_path.name, "tracks": len(tracks), "errors": errors, "warnings": warnings}

    for tr in tracks:
        tid = int(tr.attrib.get("id", -1))
        lbl = tr.attrib.get("label", "?")
        if lbl in FORBIDDEN_LABELS or lbl not in ALLOWED_LABELS:
            errors.append(f"[Schema] T{tid:02d} invalid/forbidden label '{lbl}'")

        vis: list[tuple[int, ET.Element, np.ndarray]] = []
        for ch in tr:
            if ch.tag not in ("polygon", "polyline", "box"):
                continue
            f = int(ch.attrib["frame"])
            if f < 0 or f >= NUM_FRAMES:
                errors.append(f"[QCV-24] T{tid:02d} frame={f} out of 0..{NUM_FRAMES-1}")
            if ch.attrib.get("outside", "0") == "1":
                continue
            pts = _parse_pts(ch.attrib.get("points", "")) if ch.tag != "box" else np.zeros((0, 2), dtype=np.float32)
            vis.append((f, ch, pts))

            # QCV-24 attribute vs XML occluded sync
            occ_xml = ch.attrib.get("occluded", "0") == "1"
            attrs = {a.attrib["name"]: (a.text or "").strip().lower() for a in ch.findall("attribute")}
            if "occluded" in attrs and attrs["occluded"] != ("true" if occ_xml else "false"):
                msg = f"[QCV-24] T{tid:02d} ({lbl}) f{f:02d}: occluded XML={occ_xml} != attr={attrs['occluded']}"
                errors.append(msg)

        if not vis:
            continue
        vis.sort(key=lambda x: x[0])

        # QCV-21: detect ultra-short 1-frame noise or internal frame gaps
        if len(vis) <= 2:
            msg = f"[QCV-21/24] T{tid:02d} ({lbl}) ultra-short fragment ({len(vis)}f: f{vis[0][0]:02d}..{vis[-1][0]:02d})"
            (errors if strict_clean else warnings).append(msg)

        frames_only = [x[0] for x in vis]
        for i in range(1, len(frames_only)):
            if frames_only[i] - frames_only[i - 1] > 1:
                msg = f"[QCV-24] T{tid:02d} ({lbl}) internal gap between f{frames_only[i-1]:02d} and f{frames_only[i]:02d}"
                (errors if strict_clean else warnings).append(msg)

        # QCV-22: attribute flicker A -> B -> A
        sigs = [_attr_sig(lbl, x[1]) for x in vis]
        for i in range(len(sigs) - 2):
            if sigs[i] != sigs[i + 1] and sigs[i] == sigs[i + 2]:
                errors.append(
                    f"[QCV-22] T{tid:02d} ({lbl}) flicker at f{frames_only[i]:02d}->{frames_only[i+1]:02d}->{frames_only[i+2]:02d}: "
                    f"{sigs[i]} -> {sigs[i+1]} -> {sigs[i+2]}"
                )

        # QCV-23: abnormal consecutive-frame geometry jump (using polyline symmetric deviation / IoU continuity)
        if len(vis) >= 3:
            pts_seq = [x[2] for x in vis if len(x[2]) >= 2]
            if len(pts_seq) >= 3:
                # Sample median point shift per step and detect sudden isolated spike > 3x median (+25px slack)
                # Use bounding-box center & scale continuity so vertex re-indexing doesn't trigger false spikes
                boxes = np.array(
                    [[np.min(p[:, 0]), np.min(p[:, 1]), np.max(p[:, 0]), np.max(p[:, 1])] for p in pts_seq],
                    dtype=np.float32,
                )
                steps = np.linalg.norm(boxes[1:] - boxes[:-1], axis=1)
                if len(steps) >= 2:
                    med_step = float(np.median(steps))
                    acc_box = np.abs(steps[1:] - steps[:-1])
                    max_jump = float(np.max(acc_box))
                    if max_jump > max(45.0, 3.0 * med_step + 25.0):
                        bad_idx = int(np.argmax(acc_box)) + 1
                        warnings.append(
                            f"[QCV-23] T{tid:02d} ({lbl}) bbox jump={max_jump:.1f}px around f{frames_only[bad_idx]:02d}"
                        )

    return {"file": xml_path.name, "tracks": len(tracks), "errors": errors, "warnings": warnings}


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit CVAT XML tracks (QCV-21..24) for Lab Day 20 BFTS.")
    ap.add_argument("--export-dir", type=Path, default=Path("cvat_export"))
    ap.add_argument("--all", action="store_true", help="Audit all *.xml files in cvat_export/")
    ap.add_argument("--strict-v1", action="store_true", help="Fail if any non-v0 file has QCV errors or 1-2f warnings")
    args = ap.parse_args()

    xmls = sorted(args.export_dir.glob("*.xml"))
    total_err = 0
    total_warn = 0
    print(f"=== TRACK AUDIT ({len(xmls)} XML files in {args.export_dir}) ===")
    for p in xmls:
        is_v0 = p.name.endswith("_v0.xml")
        res = audit_xml(p, strict_clean=(args.strict_v1 and not is_v0))
        e_cnt, w_cnt = len(res["errors"]), len(res["warnings"])
        total_err += e_cnt
        total_warn += w_cnt
        status = "PASS" if (e_cnt == 0 and (is_v0 or w_cnt == 0)) else f"E={e_cnt},W={w_cnt}"
        print(f"  {p.name:28s} | tracks={res['tracks']:2d} | {status}")
        for m in res["errors"]:
            print(f"    ERR : {m}")
        for m in res["warnings"]:
            print(f"    WARN: {m}")
    print("-" * 64)
    print(f"Total files: {len(xmls)} | Errors: {total_err} | Warnings: {total_warn}")
    return 1 if total_err > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())

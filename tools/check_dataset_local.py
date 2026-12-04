"""Local dataset and QCD-25/QCD-27 auditor for Lab Day 20 - Team 5."""

from __future__ import annotations

import csv
import os
import re
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

EXPECTED_COLUMNS = [
    "clip_id",
    "video_file",
    "source_type",
    "url_or_owner",
    "licence_or_consent",
    "recorded_date",
    "location",
    "start_time",
    "scene",
    "conditions",
    "overlap",
    "note",
]

REQUIRED_SCENES = {
    "giao lo co den": 2,
    "duong co vach ro": 2,
    "hem / vach mo": 2,
    "nhieu bien bao": 2,
}

VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
FRAME_NAME_RE = re.compile(r"^team5_(c\d{2})_(\d{3})\.jpg$")


def audit_workspace(root: Path) -> int:
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Zero video files inside repo
    bad_videos = [
        str(p.relative_to(root))
        for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in VIDEO_EXTS
    ]
    if bad_videos:
        errors.append(f"Found forbidden raw video files in repo: {bad_videos}")

    # 2. Audit sources.csv (QCD-25)
    sources_path = root / "sources.csv"
    if not sources_path.exists():
        errors.append("Missing sources.csv")
        rows: list[dict[str, str]] = []
    else:
        with sources_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            cols = list(reader.fieldnames or [])
            rows = list(reader)
        if cols != EXPECTED_COLUMNS:
            errors.append(f"sources.csv columns mismatch: got {cols}, expected {EXPECTED_COLUMNS}")

    expected_clips = [f"c{i:02d}" for i in range(1, 11)]
    row_clips = [r.get("clip_id", "").strip() for r in rows]
    if row_clips != expected_clips:
        errors.append(f"sources.csv clip_id list mismatch: got {row_clips}, expected {expected_clips}")

    scene_counts: Counter[str] = Counter()
    night_rain_count = 0
    overlap_clips: list[str] = []

    for r in rows:
        cid = r.get("clip_id", "?")
        if not r.get("url_or_owner", "").strip():
            errors.append(f"[QCD-25] {cid}: empty url_or_owner")
        if not r.get("licence_or_consent", "").strip():
            errors.append(f"[QCD-25] {cid}: empty licence_or_consent")
        if not r.get("start_time", "").strip():
            errors.append(f"[QCD-25] {cid}: empty start_time")
        scene = r.get("scene", "").strip()
        scene_counts[scene] += 1
        cond = r.get("conditions", "").strip().lower()
        if any(k in cond for k in ("dem", "mua")):
            night_rain_count += 1
        if r.get("overlap", "").strip().lower() == "yes":
            overlap_clips.append(cid)

    for scene_name, min_cnt in REQUIRED_SCENES.items():
        if scene_counts[scene_name] < min_cnt:
            errors.append(
                f"Scene '{scene_name}' count={scene_counts[scene_name]} < required {min_cnt}"
            )
    if night_rain_count < 1:
        warnings.append("Recommended >= 1 night/rain clip, found 0")
    if overlap_clips != ["c01", "c02"]:
        errors.append(f"Expected overlap clips ['c01', 'c02'], got {overlap_clips}")

    # 3. Audit frames/c01..c10 (QCD-27)
    frames_root = root / "frames"
    total_frames = 0
    min_global_mae = float("inf")
    worst_pair = ""

    for cid in expected_clips:
        clip_dir = frames_root / cid
        if not clip_dir.is_dir():
            errors.append(f"[QCD-27] Missing clip directory: frames/{cid}")
            continue
        jpgs = sorted(p for p in clip_dir.iterdir() if p.is_file() and p.suffix.lower() == ".jpg")
        other_files = [p.name for p in clip_dir.iterdir() if not p.name.lower().endswith(".jpg")]
        if other_files:
            errors.append(f"[QCD-27] Unexpected non-JPG files in frames/{cid}: {other_files}")
        if len(jpgs) != 20:
            errors.append(f"[QCD-27] frames/{cid} has {len(jpgs)} JPGs, expected 20")
            continue

        prev_gray = None
        min_clip_mae = float("inf")
        for idx, img_path in enumerate(jpgs, start=1):
            m = FRAME_NAME_RE.match(img_path.name)
            if not m or m.group(1) != cid or int(m.group(2)) != idx:
                errors.append(
                    f"[QCD-27] Bad filename '{img_path.name}' in frames/{cid}, expected team5_{cid}_{idx:03d}.jpg"
                )
            img = cv2.imread(str(img_path))
            if img is None:
                errors.append(f"[QCD-27] Unreadable image: {img_path}")
                continue
            h, w = img.shape[:2]
            if w != 1280:
                errors.append(f"[QCD-27] {img_path.name} width={w}, expected 1280")
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
            if prev_gray is not None:
                mae = float(np.mean(np.abs(gray - prev_gray)))
                min_clip_mae = min(min_clip_mae, mae)
                if mae < min_global_mae:
                    min_global_mae = mae
                    worst_pair = f"{cid} f{idx-1:03d}->f{idx:03d}"
                if mae <= 1.0:
                    errors.append(
                        f"[QCD-27] Duplicate/frozen frame in {cid}: f{idx-1:03d}->f{idx:03d} mae={mae:.3f}"
                    )
            prev_gray = gray
            total_frames += 1
        print(f"  {cid}: 20 JPGs verified (1280px, min_step_mae={min_clip_mae:.2f})")

    print("-" * 60)
    print(f"Total clips in sources.csv : {len(rows)} / 10")
    print(f"Total verified JPG frames  : {total_frames} / 200")
    print(f"Overlap clips              : {overlap_clips}")
    print(f"Scenes distribution        : {dict(scene_counts)}")
    print(f"Night/rain clips           : {night_rain_count}")
    print(f"Forbidden video files      : {len(bad_videos)}")
    print(f"Min consecutive step MAE   : {min_global_mae:.2f} ({worst_pair})")

    if warnings:
        for w_msg in warnings:
            print(f"WARNING: {w_msg}")

    if errors:
        print("\nAUDIT FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("\nAUDIT RESULT: 100% PASS (QCD-25 & QCD-27 COMPLIANT)")
    return 0


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parent.parent
    sys.exit(audit_workspace(repo_root))

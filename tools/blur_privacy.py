"""Precision privacy auto-blur utility for Lab Day 20 - BFTS (QCD-26 compliance).

Uses Meta SAM 3 (`D:/App/sam3.pt`) prompted directly for `"human face"` and
`"license plate"` to blur ONLY exact faces and license plates with a clean
feathered blur (no giant blocky body/car rectangles). Falls back to tight
YOLO26x head/plate sub-boxes only if SAM 3 weights are unavailable.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO
from ultralytics.models.sam import SAM3SemanticPredictor

DEFAULT_SAM3 = Path(r"D:\App\sam3.pt")
PERSON_CLS = 0
VEHICLE_CLASSES = {2, 3, 5, 7}  # car, motorcycle, bus, truck


def blur_mask_feathered(img: cv2.ndarray, mask: np.ndarray, pad_px: int = 4) -> None:
    """Apply tight Gaussian blur strictly inside a slightly dilated soft mask."""
    h, w = img.shape[:2]
    ys, xs = np.where(mask > 0)
    if len(xs) < 12:
        return
    x1 = max(0, int(xs.min()) - pad_px - 6)
    y1 = max(0, int(ys.min()) - pad_px - 6)
    x2 = min(w, int(xs.max()) + pad_px + 7)
    y2 = min(h, int(ys.max()) + pad_px + 7)
    if x2 - x1 < 4 or y2 - y1 < 4:
        return

    roi = img[y1:y2, x1:x2]
    sub_mask = (mask[y1:y2, x1:x2] > 0).astype(np.uint8)
    if pad_px > 0:
        k = pad_px * 2 + 1
        sub_mask = cv2.dilate(sub_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))

    # Scale blur kernel gently to the face/plate size so small plates stay super clean
    span = max(x2 - x1, y2 - y1)
    ksize = max(15, min(35, (span // 2) | 1))
    blurred = cv2.GaussianBlur(roi, (ksize, ksize), ksize * 0.45)
    blurred = cv2.GaussianBlur(blurred, (ksize, ksize), ksize * 0.45)

    alpha = cv2.GaussianBlur(sub_mask.astype(np.float32), (7, 7), 2.0)[:, :, None]
    blended = (blurred.astype(np.float32) * alpha + roi.astype(np.float32) * (1.0 - alpha)).astype(np.uint8)
    img[y1:y2, x1:x2] = blended


def blur_ellipse_region(img: cv2.ndarray, x1: int, y1: int, x2: int, y2: int) -> None:
    h, w = img.shape[:2]
    x1 = max(0, min(w, x1))
    x2 = max(0, min(w, x2))
    y1 = max(0, min(h, y1))
    y2 = max(0, min(h, y2))
    if x2 - x1 < 6 or y2 - y1 < 6:
        return
    mask = np.zeros((h, w), dtype=np.uint8)
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    rx, ry = max(3, (x2 - x1) // 2), max(3, (y2 - y1) // 2)
    cv2.ellipse(mask, (cx, cy), (rx, ry), 0, 0, 360, 1, -1)
    blur_mask_feathered(img, mask, pad_px=2)


def redact_image_sam3(
    predictor: SAM3SemanticPredictor,
    in_path: Path,
    out_path: Path,
    mask_bottom: int = 0,
    tile_grid: bool = False,
) -> dict:
    img = cv2.imread(str(in_path))
    if img is None:
        raise FileNotFoundError(f"Could not read image: {in_path}")
    h, w = img.shape[:2]

    # For 2x2 preview grids (1920x1080), run SAM 3 cleanly per quadrant so small faces/plates stay crisp
    tiles = (
        [(0, 0, w // 2, h // 2), (w // 2, 0, w, h // 2), (0, h // 2, w // 2, h), (w // 2, h // 2, w, h)]
        if tile_grid
        else [(0, 0, w, h)]
    )

    face_blurs = 0
    plate_blurs = 0
    prompts = ["human face", "license plate"]

    for tx1, ty1, tx2, ty2 in tiles:
        sub = img[ty1:ty2, tx1:tx2].copy()
        sh, sw = sub.shape[:2]
        predictor.set_image(sub)
        res = predictor(text=prompts)[0]
        if res.masks is not None and res.boxes is not None and len(res.masks) > 0:
            masks_np = res.masks.data.cpu().numpy()
            cls_np = res.boxes.cls.cpu().numpy().astype(int)
            conf_np = res.boxes.conf.cpu().numpy()
            for m_raw, c_id, cf in zip(masks_np, cls_np, conf_np):
                thr = 0.22 if c_id == 0 else 0.18
                if cf < thr:
                    continue
                m_bin = (
                    (cv2.resize(m_raw.astype(np.float32), (sw, sh), interpolation=cv2.INTER_NEAREST) > 0.5)
                    if m_raw.shape != (sh, sw)
                    else (m_raw > 0.5)
                )
                # Guard against oversized accidental detections (> 2.5% of tile area)
                if int(m_bin.sum()) > int(0.025 * sw * sh):
                    continue
                blur_mask_feathered(sub, m_bin.astype(np.uint8), pad_px=4)
                if c_id == 0:
                    face_blurs += 1
                else:
                    plate_blurs += 1
        img[ty1:ty2, tx1:tx2] = sub

    if mask_bottom > 0:
        bar_y1 = max(0, h - mask_bottom)
        cv2.rectangle(img, (0, bar_y1), (w, h), (15, 23, 42), -1)
        cv2.putText(
            img,
            "[GPS / SPEED / DATE REDACTED - QCD-26]",
            (20, min(h - 12, bar_y1 + 28)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (248, 250, 252),
            2,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return {
        "input": str(in_path),
        "output": str(out_path),
        "face_blurs": face_blurs,
        "plate_blurs": plate_blurs,
        "mask_bottom_px": mask_bottom,
    }


def redact_image_yolo_fallback(
    yolo: YOLO,
    in_path: Path,
    out_path: Path,
    mask_bottom: int = 0,
    conf: float = 0.25,
    device: str = "cpu",
) -> dict:
    img = cv2.imread(str(in_path))
    if img is None:
        raise FileNotFoundError(f"Could not read image: {in_path}")
    h, w = img.shape[:2]

    res = yolo.predict(img, conf=conf, classes=[PERSON_CLS, 2, 3, 5, 7], imgsz=1280, verbose=False, device=device)[0]
    face_blurs = 0
    plate_blurs = 0
    if res.boxes is not None and len(res.boxes) > 0:
        for box, cls_id in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.cls.cpu().numpy().astype(int)):
            bx1, by1, bx2, by2 = [int(round(v)) for v in box]
            bw, bh = max(1, bx2 - bx1), max(1, by2 - by1)
            if cls_id == PERSON_CLS:
                # Tight upper-center head oval (~18% height, 46% width)
                cx = (bx1 + bx2) // 2
                hw = max(6, int(0.23 * bw))
                blur_ellipse_region(img, cx - hw, by1, cx + hw, by1 + max(8, int(0.20 * bh)))
                face_blurs += 1
            elif cls_id in VEHICLE_CLASSES:
                # Tight lower-center license plate strip (~18% height, 42% width)
                cx = (bx1 + bx2) // 2
                pw = max(8, int(0.21 * bw))
                py1 = by1 + int(0.60 * bh)
                py2 = by1 + int(0.84 * bh)
                blur_ellipse_region(img, cx - pw, py1, cx + pw, py2)
                plate_blurs += 1

    if mask_bottom > 0:
        bar_y1 = max(0, h - mask_bottom)
        cv2.rectangle(img, (0, bar_y1), (w, h), (15, 23, 42), -1)
        cv2.putText(img, "[GPS / SPEED / DATE REDACTED - QCD-26]", (20, min(h - 12, bar_y1 + 28)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (248, 250, 252), 2)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return {"input": str(in_path), "output": str(out_path), "face_blurs": face_blurs, "plate_blurs": plate_blurs, "mask_bottom_px": mask_bottom}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sam3-weights", type=Path, default=DEFAULT_SAM3)
    parser.add_argument("--weights", type=Path, default=Path.home() / ".cache" / "lab20_models" / "yolo26x.pt")
    parser.add_argument("--mask-bottom", type=int, default=0)
    parser.add_argument("--tile-grid", action="store_true")
    parser.add_argument("--device", type=str, default="cuda")
    args = parser.parse_args()

    if args.sam3_weights.exists():
        pred = SAM3SemanticPredictor(
            overrides=dict(conf=0.16, task="segment", mode="predict", model=str(args.sam3_weights), imgsz=784, half=(args.device == "cuda"), device=args.device, save=False, verbose=False)
        )
        pred.setup_model()
        info = redact_image_sam3(pred, args.input, args.output, mask_bottom=args.mask_bottom, tile_grid=args.tile_grid)
    else:
        yolo = YOLO(str(args.weights))
        info = redact_image_yolo_fallback(yolo, args.input, args.output, mask_bottom=args.mask_bottom, device=args.device)

    print(
        f"Precision-blurred {args.input.name} -> {args.output.name} "
        f"(faces={info['face_blurs']}, plates={info['plate_blurs']}, bottom_bar={info['mask_bottom_px']}px)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

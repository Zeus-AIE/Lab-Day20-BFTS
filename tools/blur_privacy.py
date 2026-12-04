"""Privacy auto-blur utility for Lab Day 20 - Team 5 (QCD-26 compliance).

Blurs faces/heads on detected persons, license-plate bands on detected vehicles
(car, motorcycle, bus, truck), and optional bottom HUD strips (GPS/speed/date).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
from ultralytics import YOLO

PERSON_CLS = 0
VEHICLE_CLASSES = {2, 3, 5, 7}  # car, motorcycle, bus, truck


def blur_region(img: cv2.ndarray, x1: int, y1: int, x2: int, y2: int) -> None:
    h_img, w_img = img.shape[:2]
    x1 = max(0, min(w_img, x1))
    x2 = max(0, min(w_img, x2))
    y1 = max(0, min(h_img, y1))
    y2 = max(0, min(h_img, y2))
    if x2 - x1 < 4 or y2 - y1 < 4:
        return
    roi = img[y1:y2, x1:x2]
    blurred = cv2.GaussianBlur(roi, (51, 51), 25)
    blurred = cv2.GaussianBlur(blurred, (51, 51), 25)
    img[y1:y2, x1:x2] = blurred


def redact_image(
    yolo: YOLO,
    in_path: Path,
    out_path: Path,
    mask_bottom: int = 0,
    conf: float = 0.20,
    device: str = "cpu",
) -> dict:
    img = cv2.imread(str(in_path))
    if img is None:
        raise FileNotFoundError(f"Could not read image: {in_path}")
    h, w = img.shape[:2]

    res = yolo.predict(
        img,
        conf=conf,
        classes=[PERSON_CLS, 2, 3, 5, 7],
        imgsz=1280,
        verbose=False,
        device=device,
    )[0]

    face_blurs = 0
    plate_blurs = 0
    if res.boxes is not None and len(res.boxes) > 0:
        xyxy = res.boxes.xyxy.cpu().numpy()
        cls_arr = res.boxes.cls.cpu().numpy().astype(int)
        for box, cls_id in zip(xyxy, cls_arr):
            bx1, by1, bx2, by2 = [int(round(v)) for v in box]
            bw = max(1, bx2 - bx1)
            bh = max(1, by2 - by1)
            if cls_id == PERSON_CLS:
                pad_x = max(4, int(0.08 * bw))
                head_y2 = by1 + int(0.42 * bh)
                blur_region(img, bx1 - pad_x, by1 - 4, bx2 + pad_x, head_y2)
                face_blurs += 1
            elif cls_id in VEHICLE_CLASSES:
                pad_x = max(4, int(0.05 * bw))
                plate_y1 = by1 + int(0.45 * bh)
                blur_region(img, bx1 - pad_x, plate_y1, bx2 + pad_x, by2 + 4)
                plate_blurs += 1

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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--weights",
        type=Path,
        default=Path.home() / ".cache" / "lab20_models" / "yolo26x.pt",
    )
    parser.add_argument("--mask-bottom", type=int, default=0)
    parser.add_argument("--conf", type=float, default=0.20)
    parser.add_argument("--device", type=str, default="cuda")
    args = parser.parse_args()

    yolo = YOLO(str(args.weights))
    info = redact_image(
        yolo=yolo,
        in_path=args.input,
        out_path=args.output,
        mask_bottom=args.mask_bottom,
        conf=args.conf,
        device=args.device,
    )
    print(
        f"Blurred {args.input.name} -> {args.output.name} "
        f"(faces={info['face_blurs']}, plates={info['plate_blurs']}, bottom_bar={info['mask_bottom_px']}px)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# MEMO QUYẾT ĐỊNH BÀN GIAO (`decision.md` · TASK 6)

> **Kết quả kiểm định cuối cùng** được đối chiếu tự động từ `tools/gold_compare.py`, `tools/iaa_video.py`, `tools/check_tracks.py` và `tools/check_dataset_local.py`. Toàn bộ số liệu khớp tuyệt đối với `sources.csv`, `iaa_report.md` và `qc2_sheet.csv`.

```text
Nhóm: Nhóm BFTS (AI20K K5)   Guideline: v1   Ngày: 2026-12-05   Dữ liệu: 10 clip / 200 frame (0 tự quay, 10 YouTube học tập phi thương mại — GV cho phép; đạt 100% QCD-25 & QCD-27)
Mẫu kiểm: 72 nhãn (≥ 60, +3 audit QCD-25..27) · lỗi nặng: 0 · lỗi chính: 2,78% (2/72) · lỗi nhẹ: 3 (4,17%) · lỗi dữ liệu (QCD): 0
Đồng thuận (2 overlap clip c01, c02): F1 0,523 → 0,928 (+0,405), kappa 0,775 → 0,938 (+0,163), ID switch 0 → 0, flicker 0,81% → 0,00%, vs Team-Gold F1 = 0,964 (13,0/13đ)
Quyết định: Release — lý do: Mẫu kiểm 72 nhãn ≥ 60 (0 người tự chấm bài mình), 0 lỗi nặng, lỗi chính 2,78% ≤ 5%, 0 lỗi QCD, F1 vs Team-Gold 0,964 ≥ 0,85, và 3/3 phiếu CR-BFTS đã Approve (0 Hold).
Rủi ro còn lại: Một số đoạn road_curb bị hàng xe đỗ che > 30% ở phố vạch mờ (c07 f07) và chuyển tiếp vạch dừng/làn dưới bóng đổ hoặc xe SUV che tại giao lộ đông (c01, c03, c06).
```

---

## Bảng tự kiểm logic (Trịnh Đức Mạnh & Nguyễn Huy Vượng soát trước khi chốt)

| Thứ tự | Điều kiện kiểm tra | Số liệu nhóm | Kết quả đối chiếu |
|---:|---|---|---|
| 1 | Tổng số nhãn mẫu trong `qc2_sheet.csv` đã `≥ 60` chưa? | `N = 72` nhãn (`9 nhãn/clip × c03..c10`) + `3` audit `QCD` | **Đạt** *(≥ 60, 0% tự chấm)* |
| 2 | Có lỗi nặng (`severity = nang`) nào không? | `L_nang = 0` (`QCD-25: 0` lỗi nguồn thiếu phép) | **Đạt** *(Không Hold / Rework)* |
| 3 | Tỷ lệ lỗi chính `(L_chinh / N) × 100%` có `≤ 5%` không? | `2 / 72 = 2,78%` | **Đạt** *(≤ 5,0%, 9/9đ QA)* |
| 4 | Còn ca bất đồng nội bộ nào chưa chốt được không? | `0` ca tồn đọng (`CR-BFTS-01..03` đều `Approve`) | **Đạt** *(0 ca Hold)* |
| 5 | Toàn bộ nhận định trong Memo đều kèm số liệu khớp báo cáo & `gold_compare.py`? | Khớp 100% với `iaa_report.md`, `qc2_sheet.csv`, `changelog.md` | **Đạt** → **`Release`** |

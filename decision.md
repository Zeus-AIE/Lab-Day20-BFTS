# MEMO QUYẾT ĐỊNH BÀN GIAO (`decision.md` · TASK 6)

> **Hướng dẫn:** Điền đúng **khối Memo 5 dòng mẫu mới** bên dưới (trích từ mục 7 bản cập nhật `Lab_Day_20.html`) sau khi hoàn tất QA mẫu `≥ 60` nhãn ở Task 6. Số liệu phải khớp hoàn toàn với `sources.csv`, `iaa_report.md` và `qc2_sheet.csv`.

```text
Nhóm: Nhóm BFTS (AI20K K5)   Guideline: v1   Ngày: 2026-12-04   Dữ liệu: 10 clip / 200 frame (10 YouTube học tập phi thương mại — GV cho phép; 0 tự quay)
Mẫu kiểm: [N >= 60] nhãn (≥ 60) · lỗi nặng: [L_nang] · lỗi chính: [X,X]% · lỗi nhẹ: [L_nhe] · lỗi dữ liệu (QCD): [L_qcd]
Đồng thuận (2 overlap clip): F1 [v0] → [v1], kappa [v0] → [v1], ID switch [v0] → [v1]
Quyết định: [Release / Hold / Rework] — lý do: [Điền sau Task 6 khớp ngưỡng quy tắc & số liệu thực]
Rủi ro còn lại: [Điền sau Task 6: VD các ca SUV/xe máy che vạch dừng c01/c03, bóng đổ dưới cầu c06, ánh đèn vàng ám màu vạch trắng ban đêm c09]
```

---

## Bảng tự kiểm logic (Trịnh Đức Mạnh & Nguyễn Huy Vượng soát trước khi chốt)

| Thứ tự | Điều kiện kiểm tra | Số liệu nhóm | Kết quả đối chiếu |
|---:|---|---|---|
| 1 | Tổng số nhãn mẫu trong `qc2_sheet.csv` đã `≥ 60` chưa? | `N = [Điền Task 6]` | `[Đạt / Phải kiểm thêm]` |
| 2 | Có lỗi nặng (`severity = nang`) nào không? *(Lưu ý: `QCD-25` thiếu thông tin nguồn → **Hold**; lỗi nặng khác → **Rework**)* | `L_nang = [Điền Task 6]` | `[Rework / Hold / Đạt]` |
| 3 | Tỷ lệ lỗi chính `(L_chinh / N) × 100%` có `≤ 5%` không? (gồm cả `QCV-21,22,24` & `QCD-26`) | `[L_chinh] / [N] = [X,X]%` | `[Nếu > 5% → BẮT BUỘC Rework]` |
| 4 | Còn ca bất đồng nội bộ nào chưa chốt được trong nhóm không? | `[Điền sau Task 5/6]` | `[Nếu còn → BẮT BUỘC Hold]` |
| 5 | Toàn bộ nhận định trong Memo đều kèm số liệu cụ thể khớp báo cáo? | `[Soát trước khi push repo]` | `[Đạt]` |

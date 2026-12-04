# MEMO QUYẾT ĐỊNH BÀN GIAO (`decision.md` · TASK 6)

> **Hướng dẫn:** Điền đúng **khối Memo 5 dòng mẫu mới** bên dưới (trích từ mục 7 bản cập nhật `Lab_Day_20.html`). Số liệu phải khớp hoàn toàn với `sources.csv`, `iaa_report.md` và `qc2_sheet.csv`.

```text
Nhóm: [Tên nhóm]   Guideline: v1   Ngày: [YYYY-MM-DD]   Dữ liệu: [10] clip / [200] frame ([X] tự quay, [Y] Creative Commons)
Mẫu kiểm: [N >= 60] nhãn (≥ 60) · lỗi nặng: [L_nang] · lỗi chính: [X,X]% · lỗi nhẹ: [L_nhe] · lỗi dữ liệu (QCD): [L_qcd]
Đồng thuận (2 overlap clip): F1 [0,XX] → [0,YY], kappa [0,XX] → [0,YY], ID switch [A] → [B]
Quyết định: [Release / Hold / Rework] — lý do: [Ghi rõ lý do khớp ngưỡng quy tắc & số liệu]
Rủi ro còn lại: [Nêu rõ ca tồn đọng: lỗi nhẹ, vùng mờ/đêm, điều kiện thời tiết...]
```

---

## Bảng tự kiểm logic (Trịnh Đức Mạnh & Nguyễn Huy Vượng soát trước khi chốt)

| Thứ tự | Điều kiện kiểm tra | Số liệu nhóm | Kết quả đối chiếu |
|---:|---|---|---|
| 1 | Tổng số nhãn mẫu trong `qc2_sheet.csv` đã `≥ 60` chưa? | `N = [ ]` | `[Đạt / Phải kiểm thêm]` |
| 2 | Có lỗi nặng (`severity = nang`) nào không? *(Lưu ý: `QCD-25` thiếu thông tin nguồn → **Hold**; lỗi nặng khác → **Rework**)* | `L_nang = [ ]` | `[Rework / Hold / Đạt]` |
| 3 | Tỷ lệ lỗi chính `(L_chinh / N) × 100%` có `≤ 5%` không? (gồm cả `QCV-21,22,24` & `QCD-26`) | `[L_chinh] / [N] = [X,X]%` | `[Nếu > 5% → BẮT BUỘC Rework]` |
| 4 | Còn ca chưa rõ đang chờ Coach duyệt (`Need info`) không? | `[Không / Còn CR-XX]` | `[Nếu còn → BẮT BUỘC Hold]` |
| 5 | Toàn bộ nhận định trong Memo đều kèm số liệu cụ thể (tránh trừ `−5đ`)? | `[Đã rà soát]` | `[Đạt]` |

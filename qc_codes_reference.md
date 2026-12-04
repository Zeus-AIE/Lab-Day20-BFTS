# BẢNG TRA CỨU MÃ LỖI QC 2 MỞ RỘNG (VIDEO + DỮ LIỆU) & QUY TẮC QUYẾT ĐỊNH

**Phụ trách QA mẫu (Task 6):** Nguyễn Huy Vượng (`2A202603133`, Reviewer R2) cùng sự hỗ trợ của Lã Thái Hòa & nhóm.

---

## 1. Bốn mã lỗi cho Video Tracking (`QCV-21` → `QCV-24`)

| Mã lỗi | Nhóm | Nội dung kiểm tra | Mức (`severity`) | Dấu hiệu nhận biết nhanh |
|---|---|---|---|---|
| **`QCV-21`** | ID | Một vật giữ một ID suốt clip; không gộp hai vật vào một ID | **`chinh`** | Đang gán vạch/biển bị nhảy ID giữa chừng dù không che lâu, hoặc gộp 2 vật vào 1 ID |
| **`QCV-22`** | Thuộc tính | Không flicker: thuộc tính chỉ đổi khi ngoài thực tế đổi | **`chinh`** | Màu đèn/kiểu vạch nhảy qua lại giữa 2 frame liền nhau mà ngoài thực tế không đổi |
| **`QCV-23`** | Hình vẽ | Đường vạch, vùng không giật giữa hai frame liền nhau (&gt; 10 px không do xe di chuyển) | **`nhe`** | Phát liên tục 20 frame thấy polyline/polygon nhảy cóc bất thường &gt; 10 px |
| **`QCV-24`** | Vòng đời track | Track bắt đầu/kết thúc đúng lúc vật vào/ra khung; bị che thì đánh dấu `occluded` | **`chinh`** | Vật ra khỏi khung vẫn còn hộp/vạch; xe che mất một phần mà không bật `occluded` |

---

## 2. Ba mã lỗi cho Dữ liệu tự thu thập (`QCD-25` → `QCD-27`) — *MỚI*

*Bắt buộc kiểm trên toàn bộ `sources.csv`, `frames/` và hình ảnh đưa ra ngoài thư mục nhóm (slide, form, bảng chung):*

| Mã lỗi | Nhóm | Nội dung kiểm tra | Mức (`severity`) | Quy tắc xử lý riêng |
|---|---|---|---|---|
| **`QCD-25`** | **Nguồn** | Mỗi clip có dòng `sources.csv` với nguồn hợp lệ (`tu_quay`, `dashcam_nguoi_than`, `creative_commons`) và giấy phép hoặc đồng ý | **`nang`** | Thiếu thông tin nguồn → **`Hold`** đến khi bổ sung; nguồn không được phép (VD: Standard YouTube License, người quay đang lái) → **loại clip** |
| **`QCD-26`** | **Quyền riêng tư** | Ảnh đưa ra ngoài thư mục nhóm (slide, form, bảng chung) đã làm mờ biển số xe, mặt người; không lộ tọa độ GPS | **`chinh`** | Bắt buộc làm mờ biển số, mặt người & che dòng GPS trước khi nộp slide/form |
| **`QCD-27`** | **Quy cách** | Đúng **20 frame** mỗi clip, rộng **1280 px**, đặt tên đúng mẫu (`%03d`), đúng thứ tự, không có frame trùng | **`nhe`** | Chạy `check_dataset` để phát hiện thiếu frame, sai kích thước hoặc frame trùng |

---

## 3. Các mã kế thừa (`QC1-01..12` Day 11 & `QC2-13..20` Day 20)

* **`QC1-01` → `QC1-12`:** Bỏ sót nhãn, gán nhầm đối tượng cấm (xe/người), gán vào vùng không gán (chữ giờ/tốc độ/GPS/nắp capo), sai hình học cơ bản.
* **`QC2-13` → `QC2-20`:** Sai thuộc tính chuyên sâu (màu đèn, kiểu/màu vạch, nhóm biển theo QCVN 41 / Road v2.0).

*(Lưu ý: lấy mẫu **≥ 60 nhãn** từ 8 clip riêng `c03..c10`; tuyệt đối **không ai tự chấm clip do chính mình gán**.)*

---

## 4. Cây quyết định (`Release / Hold / Rework`) — xét theo thứ tự

1. **Mẫu kiểm `< 60` nhãn** → kiểm thêm cho đủ ≥ 60.
2. **Có từ `1` lỗi nặng (`severity = nang`) trở lên** → **`Rework`** *(riêng **`QCD-25` do thiếu thông tin nguồn** → **`Hold`** đến khi bổ sung)*.
3. **Lỗi chính (`severity = chinh`) vượt `5%` số nhãn đã kiểm** → **`Rework`**.
4. **Còn ca chưa rõ đang chờ Coach duyệt** (`Need info`) → **`Hold`**.
5. **Còn lại** → **`Release`**.

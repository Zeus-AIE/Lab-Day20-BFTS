# BÁO CÁO ĐÁNH GIÁ PRE-LABEL (TASK 2)

**Nhóm:** `Nhóm 5 (AI20K K5)` · **Ngày:** `2026-12-04` · **Clip đánh giá:** `c03` (`TP. Hồ Chí Minh — giao lộ có đèn`, 20 frame `1280×720`)  
**Phụ trách tổng hợp:** Phan Lê Hoàng Phúc (`2A202603180`) · **Chạy model GPU:** Trịnh Đức Mạnh (`2A202603167`) · **Reviewer kiểm:** Lã Thái Hòa (`2A202603069`)

---

## 1. Kiến trúc Model Pre-label GPU & File xuất CVAT

* **File XML xuất sẵn chuẩn CVAT for video 1.1:** `cvat_export/prelabel/team5_c03_prelabel.xml` *(cùng trọn bộ `c01..c10`, đã lọc sạch xe/người — chỉ dùng hộp xe/người nội bộ để bật cờ `occluded`, ảnh xem trước làm mờ `QCD-26` tại `evidence_blurred/c03_prelabel_overlay_blurred.jpg`)*.
* **Ghi chú kỹ thuật chọn model (trên RTX 3060 6 GB):** Với `SAM 3` (`facebook/sam3`), repo Hugging Face hiện đặt khóa duyệt thủ công (*gated*, chưa có `HF_TOKEN`), nên nhóm chạy tổ hợp mạnh nhất chuyên cho **dữ liệu giao thông** (`low_vram_fallback_used = false`, độ phân giải gốc `736×1280`):

| Hạng mục | Model sử dụng thực tế | Lớp phủ trên Road v2.0 | Hạn chế đặc thù trên cảnh Việt Nam |
|---|---|---|---|
| **Stage A — Detector đầu bảng** | `YOLO26x` (`yolo26x.pt`, `imgsz=1280`, CUDA) | `traffic_light` (COCO 9), `stop_sign` (COCO 11), bộ bắt vật che khuất (xe máy/ô tô/người) | Không đọc được màu đèn; biển Việt Nam ngoài `stop sign` không có trong COCO |
| **Stage B — Backbone giao thông** | `facebook/mask2former-swin-large-mapillary-vistas-panoptic` *(216M tham số, pretrain 25k ảnh đường phố Mapillary Vistas)* | Phủ cả **5 lớp tối ưu**: `drivable`, `lane`, `crosswalk`, `traffic_light`, `traffic_sign` (mặt trước) | Bị đứt track `crosswalk` khi đoàn người đi bộ băng ngang; hay nhận nhầm đèn hoa trang trí đường (`c03`) hoặc bảng số đếm ngược LED (`c01`) thành `traffic_sign` |
| **Thuật toán nối Track** | Hungarian matching (`scipy.optimize.linear_sum_assignment`) + lọc flicker HSV ≥ 3 frame | Liên kết qua 20 frame (`f001..f020`) | Tách track khi che khuất đột ngột giữa 2 frame; không xuất được vạch ngắt/làn phụ ở ngã tư rộng không sơn vạch giữa |

---

## 2. Bảng Review 10 Track đầu tiên trên `c03` (`T00`–`T09`, 18 track tổng cộng)

*(Đánh giá sơ bộ từ ảnh `evidence_blurred/c03_prelabel_overlay_blurred.jpg` — khi vào CVAT ở Task 2, Vượng/Mạnh/Phách xác nhận lại từng track trước khi bắt đầu Round 1.)*

| Track ID | Lớp nhãn | Khoảng frame | Người review | Phân loại sơ bộ (`giữ` / `sửa` / `xoá`) | `ID switch` trước khi sửa | Ghi chú lỗi thực tế trên `c03` |
|---:|---|---|---|---|---:|---|
| `T00` | `drivable` | `f001–f020` (20f) | Nguyễn Huy Vượng | `sửa` | `0` | Ôm mặt đường tốt nhưng mép polygon cần nắn mượt quanh chân người đi bộ từ `f007–f020` |
| `T01` | `crosswalk` | `f001–f007` (6f) | Nguyễn Huy Vượng | `sửa` | `1` *(đứt sang `T02`)* | Bị đứt track ngay `f007→f008` khi người đi bộ mặc áo trắng bước qua giữa vạch |
| `T02` | `crosswalk` | `f008–f020` (12f) | Nguyễn Huy Vượng | `sửa` | `0` *(gộp vào `T01`)* | Nửa sau của chính `crosswalk T01`; phải nối lại cùng ID `T01` và mở rộng polygon + `occluded=true` |
| `T03` | `traffic_light` | `f006–f010` (3f) | Trịnh Đức Mạnh | `xoá` | `0` | Hộp nhiễu ngắn 3 frame ở cụm đèn nền xa bên trái, không đạt ngưỡng kích thước/độ rõ |
| `T04` | `traffic_light` | `f001–f020` (20f) | Trịnh Đức Mạnh | `giữ` | `0` | Bắt chuẩn hộp đèn giao thông bên trái suốt 20 frame |
| `T05` | `traffic_light` | `f001–f020` (20f) | Trịnh Đức Mạnh | `sửa` | `0` | Đúng hộp đèn mép phải nhưng thuộc tính gán `color=red` cần sửa về `off`/`unknown` |
| `T06` | `traffic_light` | `f001–f020` (20f) | Trịnh Đức Mạnh | `sửa` | `0` | Đúng hộp đèn giữa bên trái nhưng `color=unknown` (chưa đọc được bóng xanh đang sáng) |
| `T07` | `traffic_light` | `f001–f020` (20f) | Nguyễn Thế Phách | `giữ` | `0` | Bắt chuẩn đèn đỏ cột xa suốt 20 frame |
| `T08` | `traffic_light` | `f001–f020` (20f) | Nguyễn Thế Phách | `giữ` | `0` | Bắt chuẩn hộp đèn xanh dưới cột trái suốt 20 frame |
| `T09` | `traffic_sign` | `f005` (1f) | Nguyễn Thế Phách | `xoá` | `0` | Nhiễu giả chỉ xuất hiện 1 frame đơn lẻ |

*(Lưu ý khi soát tiếp các track `T10–T17` trên `c03`: `T11–T12` ở `f007` bọc nhầm dải cổng đèn hoa trang trí đường phố vào thành hộp `traffic_sign (danger/prohibitory)` rất rộng; trên `c01`, `T28` nhận nhầm bảng số đếm ngược LED đỏ thành `traffic_sign`.)*

---

## 3. Tổng hợp số liệu Pre-label Acceptance (`prelabel_acceptance`)

> **Kết quả trung thực trên cảnh Việt Nam:** Tỉ lệ cần chỉnh sửa (`50%`) và xoá nhiễu (`20%`) cho thấy không thể giữ nguyên pre-label mà không review — nếu `sửa = 0%`, IAA sẽ cao giả tạo vì cùng giữ sai số của model.

| Chỉ số (trên 10 track đầu `T00–T09` của `c03`) | Số lượng | Tỉ lệ (%) | Ghi chú |
|---|---:|---:|---|
| **Giữ (Accept)** | `3` | `30%` | `T04`, `T07`, `T08` đúng cả hộp lẫn trạng thái |
| **Sửa (Edit)** | `5` | `50%` | `T00` (nắn mép), `T01–T02` (nối ID crosswalk bị người che), `T05–T06` (sửa thuộc tính màu đèn) |
| **Xoá (Delete)** | `2` | `20%` | `T03`, `T09` nhiễu giả ngắn 1–3 frame |
| **Bỏ sót (Missed)** | `≥ 3` | `—` | Các biển chỉ dẫn phụ nhỏ/lệch góc xa và phần nửa phải `crosswalk` khi bị 4 người đi bộ che kín |
| **Tổng `ID switch` trước khi sửa** | `1` *(cặp)* | `—` | `crosswalk T01 → T02` đứt ngay tại `f007→f008` do người đi bộ băng ngang |

---

## 4. Ba chỗ model bỏ sót / sai điển hình trên cảnh Việt Nam (đưa vào `edge_cases.csv`)

1. **Chỗ lỗi #1 (`crosswalk` bị chia mảnh & mất nửa phải khi người đi bộ che):** Clip `c03`, Frame `f007–f020`, Lớp `crosswalk`: đoàn người đi bộ băng qua vạch qua đường làm `Mask2Former` đứt mask ở giữa → gây `ID switch` (`T01→T02`) và bỏ sót phần nửa phải vạch bị che gần hết (đưa vào `EC-03`).
2. **Chỗ lỗi #2 (Nhận nhầm cổng đèn hoa đường phố & bảng đếm ngược; sót biển Việt Nam phụ):** Clip `c03` (`f007`, `T11–T12`) bắt nhầm vòm đèn hoa trang trí vàng giữa đường thành `traffic_sign`; clip `c01` (`T28`) nhận nhầm bảng số đếm ngược LED đỏ cạnh đèn giao thông thành `traffic_sign (prohibitory)` (đưa vào `EC-02`).
3. **Chỗ lỗi #3 (Sai màu đèn `traffic_light` dưới bóng râm/ngược sáng & sót biển góc nghiêng):** Clip `c03` (`f001–f020`), `T05` và `T06`: hộp bắt chuẩn nhưng bộ lọc HSV đọc nhầm hoặc trả về `unknown`, đồng thời một số biển nhỏ dưới tán cây ven đường ở góc xa chưa đạt ngưỡng area của model.

---

## 5. Quyết định dùng Pre-label cho Round 1 (2 dòng lý do có số liệu)

* **Quyết định:** **Dùng toàn bộ 10 file pre-label (`cvat_export/prelabel/team5_cXX_prelabel.xml`) làm khung khởi điểm cho cả 5 lớp**, ưu tiên giữ/nắn lại hình học của `drivable`, `crosswalk`, `traffic_light`, `lane` và soát kỹ mọi hộp `traffic_sign`.
* **Lý do (kèm số liệu):** Model SOTA `YOLO26x + Mask2Former Swin-L (Mapillary Vistas)` tận dụng được **`80%` track (`30%` giữ nguyên + `50%` sửa nhẹ)** cho khung thô trên `c03`, giúp tiết kiệm thời gian vẽ tay 200 frame trong 30′, nhưng bắt buộc phải xoá **`20%`** track nhiễu, sửa `1` cặp `ID switch` lớn trên `crosswalk` và tự bổ sung **`≥ 3`** đối tượng bị che/bỏ sót.

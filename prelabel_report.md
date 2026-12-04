# BÁO CÁO ĐÁNH GIÁ PRE-LABEL (TASK 2)

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Ngày:** `2026-12-04` · **Clip đánh giá:** `c03` (`Hà Nội — Giao lộ Ba Đình`, 20 frame `1280×720`)  
**Phụ trách tổng hợp:** Phan Lê Hoàng Phúc (`2A202603180`) · **Chạy model GPU:** Trịnh Đức Mạnh (`2A202603167`) · **Reviewer kiểm:** Lã Thái Hòa (`2A202603069`)

---

## 1. Kiến trúc Ensemble 4 Mô hình chuyên dụng + SAM 3 (RTX 3060 6 GB)

* **File XML xuất sẵn chuẩn CVAT for video 1.1:** Trọn bộ **10 clip** 4K góc thẳng đã tuyển chọn lại theo 4 lớp Road v2.0 (`cvat_export/prelabel/bfts_c01_prelabel.xml` → `bfts_c10_prelabel.xml`), tổng **`172` track** (`drivable`: 10, `lane`: 104, `road_curb`: 55, `stop_line`: 3), đã lọc sạch xe/người (chỉ dùng nội bộ để bật `occluded` và loại khỏi mặt đường).
* **Chạy tuần tự 4 Stage an toàn VRAM (`low_vram_fallback_used = false`, `SAM 3 imgsz = 784` FP16, `Mask2Former 736×1280` FP16):**

| Stage | Mô hình chuyên dụng | Chuyên môn theo lớp Road v2.0 | Cơ chế hợp nhất & Hạn chế trên cảnh Việt Nam |
|---|---|---|---|
| **Stage A** | `YOLO26x` (`yolo26x.pt`, `imgsz=1280`, CUDA) | Bắt vật cản động (`person/car/motorcycle/bus/truck`) — **không xuất nhãn** | Chỉ dùng tính cờ `occluded=true` và trừ vật cản khỏi vùng đường |
| **Stage B** | `YOLOP` (`hustvl/YOLOP`, pretrain **100k ảnh BDD100K**) | Chuyên gia **Drivable Area (`da_seg`)** + **Lane Line (`ll_seg`)** & vạch ngang trước giao lộ | Vá vùng vạch đứt/bóng râm/đêm (`c09`) và hỗ trợ bắt vạch `stop_line` (`c01, c03, c06`); phải trừ mép `road_curb` vì BDD100K coi mép lề là lane |
| **Stage C** | **Meta `SAM 3`** (`sam3.pt`, `imgsz=784`, FP16) | Phân đoạn ngữ nghĩa mở theo từng prompt (`drivable road surface`, `road curb`, `lane marking`, `white stop line`) | Bó vỉa `road_curb` (kể cả bó vỉa sơn đỏ-trắng `c03, c06, c08`) siêu mượt; phải trừ vùng `Crosswalk` của Mapillary để tránh nhầm vạch ngựa vằn thành `lane` |
| **Stage D** | `Mask2Former Swin-Large` (`mapillary-vistas-panoptic`, 216M, 25k ảnh đường phố) | Xương sống panoptic (`Road`, `Curb/Curb Cut`, `Barrier`, `Lane Marking`, `Crosswalk`, `Traffic Light`) | Giữ ranh giới mặt đường rộng tại giao lộ, tách `Crosswalk` & `Traffic Light` để khóa hình học `stop_line` (`≤ 4,5°`), nối track qua 20 frame bằng Hungarian matching |

### Tổng hợp số track 4-Model Ensemble trên toàn bộ 10 clip (`172` track)

| Clip | Cảnh (tối ưu cho 4 lớp Road v2.0) | `drivable` | `lane` | `road_curb` | `stop_line` | Tổng track |
|---|---|---:|---:|---:|---:|---:|
| `c01` *(overlap)* | Giao lộ Huế (đủ 4 lớp) | `1` | `5` | `4` | `1` | **`11`** |
| `c02` *(overlap)* | Phố Hải Phòng Đà Nẵng (vạch tim vàng mờ) | `1` | `2` | `7` | `0` | **`10`** |
| **`c03`** *(Task 2)* | **Giao lộ Ba Đình Hà Nội (đủ 4 lớp)** | **`1`** | **`3`** | **`8`** | **`1`** | **`13`** |
| `c04` | Cầu Nhật Tân Hà Nội (4 làn vạch rõ) | `1` | `6` | `2` | `0` | **`9`** |
| `c05` | Võ Nguyên Giáp Đà Nẵng (đại lộ 4K góc thẳng) | `1` | `15` | `5` | `0` | **`21`** |
| `c06` | Trần Duy Hưng Hà Nội (nhiều biển + đủ 4 lớp) | `1` | `15` | `6` | `1` | **`23`** |
| `c07` | Phố Đà Lạt (vạch tim mờ + bó vỉa rõ) | `1` | `8` | `5` | `0` | **`14`** |
| `c08` | Đại lộ TP. HCM (nhiều biển + bó vỉa đỏ-trắng) | `1` | `14` | `7` | `0` | **`22`** |
| `c09` | Giao lộ Đà Nẵng ban đêm (4K không gương) | `1` | `20` | `5` | `0` | **`26`** |
| `c10` | Đại lộ biển Nha Trang (4 làn trắng/vàng) | `1` | `16` | `6` | `0` | **`23`** |
| **Tổng cộng** | **10 clip × 20 frame = 200f** | **`10`** | **`104`** | **`55`** | **`3`** | **`172`** |

---

## 2. Bảng Review toàn bộ 13 Track trên clip đánh giá `c03` (`T00`–`T12`)

*(Đánh giá trực quan từ kết quả chạy 4-Model Ensemble trên `bfts_c03_prelabel.xml` — khi mở CVAT ở Task 2, Vượng/Mạnh/Phách xác nhận lại từng track trước khi bắt đầu Round 1.)*

| Track ID | Lớp nhãn | Khoảng frame | Người review | Phân loại (`giữ` / `sửa` / `xoá`) | `ID switch` trước khi sửa | Ghi chú lỗi thực tế trên `c03` (Ba Đình, Hà Nội) |
|---:|---|---|---|---|---:|---|
| `T00` | `drivable` | `f001–f020` (20f) | Nguyễn Huy Vượng | `sửa` | `0` | Bám sát giao lộ quanh SUV & xe máy; cần mở rộng phần mặt đường bên trái SUV ở `f001–f003` và nắn mượt mép phải ở `f018–f020` |
| `T01` | `stop_line` | `f002–f017` (16f) | Nguyễn Huy Vượng | `sửa` | `0` | Bắt rất chuẩn vạch dừng ngang trắng đậm và bật đúng `occluded=true` (9f) khi chạm SUV; cần kéo nối nửa phải dưới gầm SUV và bổ sung `f001` |
| `T02` | `road_curb` | `f012–f016` (3f) | Trịnh Đức Mạnh | `sửa` | `1` *(đứt sang `T03`)* | Bắt đúng mép đảo bó vỉa đỏ-trắng góc phải giữa nhưng bị ngắt sang `T03` khi xe cắt ngang |
| `T03` | `road_curb` | `f013–f016` (2f) | Trịnh Đức Mạnh | `sửa` | `0` *(gộp vào `T02`)* | Đoạn nối của cùng mép bó vỉa `T02`; cần gộp về 1 Track ID duy nhất + bật `occluded=true` |
| `T04` | `road_curb` | `f001–f020` (19f) | Trịnh Đức Mạnh | `giữ` | `0` | Bám siêu sát chân bó vỉa sơn đỏ-trắng bên phải suốt 19/20 frame (`SAM 3 + Mapillary`) — không cần chỉnh |
| `T05` | `road_curb` | `f013–f020` (6f) | Trịnh Đức Mạnh | `giữ` | `0` | Bám chuẩn chân bó vỉa ngang phía đối diện bên trái giao lộ khi xe tiến gần |
| `T06` | `road_curb` | `f016–f020` (5f) | Trịnh Đức Mạnh | `sửa` | `1` *(đứt sang `T07`)* | Bắt đúng đoạn bó vỉa đối diện bên phải nhưng bị tách với `T07` do xe máy cắt ngang |
| `T07` | `road_curb` | `f017–f020` (4f) | Trịnh Đức Mạnh | `sửa` | `0` *(gộp vào `T06`)* | Phần nối giữa `T05` và `T06` bị đứt track khi xe máy che khuất (`occluded=true`) |
| `T08` | `road_curb` | `f020` (1f) | Nguyễn Thế Phách | `xoá` | `0` | Mẩu bó vỉa đơn lẻ 1 frame sát mép phải khung cuối |
| `T09` | `road_curb` | `f020` (1f) | Nguyễn Thế Phách | `xoá` | `0` | Mẩu nhiễu 1 frame trùng chân cột đèn giao thông góc phải |
| `T10` | `lane` | `f001` (1f) | Nguyễn Thế Phách | `xoá` | `0` | Mẩu vạch mép sát bó vỉa phải chỉ xuất hiện 1 frame đầu |
| `T11` | `lane` | `f015–f019` (5f) | Nguyễn Huy Vượng | `sửa` | `0` | Bắt đúng đoạn vạch kẻ làn cạnh vạch dừng, cần kéo dài đều theo hướng tiến |
| `T12` | `lane` | `f019–f020` (2f) | Nguyễn Thế Phách | `xoá` | `0` | Đoạn nhiễu 2 frame bám nhầm vào cạnh vạch qua đường ngựa vằn ở `f020` |

*(Đối chiếu nhanh trên các clip khác: `c01` 11 track bắt sạch 4 lớp suốt 20f; `c06` 23 track bắt đủ 4 lớp có `stop_line`; `c08` 22 track bó vỉa đỏ-trắng & vạch làn siêu mượt; `c09` ban đêm bắt tốt `drivable`, `lane`, `road_curb` nhưng có lỗi ánh đèn vàng làm ám màu vạch trắng và nhận nhầm `stop_line` ở `f014` sang `T21 lane`.)*

---

## 3. Tổng hợp số liệu Pre-label Acceptance (`prelabel_acceptance`)

> **Kết quả trung thực trên cảnh giao lộ Việt Nam (`c03`, 13/13 track):** Tận dụng được **`69,2%`** (`15,4%` giữ + `53,8%` sửa) và vẫn phải xoá **`30,8%`** track nhiễu ngắn 1–2 frame + nối **`2` cặp `ID switch`** — chứng minh bắt buộc phải review 100% track để tránh IAA cao giả.

| Chỉ số (toàn bộ `13` track của `c03`) | Số lượng | Tỉ lệ (%) | Ghi chú |
|---|---:|---:|---|
| **Giữ (Accept)** | `2` | `15,4%` | `T04` (`road_curb` đỏ-trắng phải 19f), `T05` (`road_curb` đối diện trái 6f) |
| **Sửa (Edit)** | `7` | `53,8%` | `T00` (`drivable`), `T01` (`stop_line`), `T02–T03` & `T06–T07` (nối `road_curb`), `T11` (`lane`) |
| **Xoá (Delete)** | `4` | `30,8%` | `T08`, `T09`, `T10` (mẩu nhiễu 1 frame) và `T12` (bám nhầm mép ngựa vằn 2f) |
| **Bỏ sót (Missed)** | `≥ 3` | `—` | Nửa trái `drivable` sau SUV ở `f001–f003` & nửa phải `stop_line` dưới gầm SUV (`c03`), vạch `stop_line` ban đêm bị gắn nhầm `lane` (`c09 f014`), đoạn `road_curb` sau xe đỗ (`c02, c07`) |
| **Tổng `ID switch` trước khi sửa** | `2` *(cặp)* | `—` | `road_curb T02 → T03` (`f012–f016`) và `road_curb T06 → T07` (`f016–f020`) do xe cắt ngang |

---

## 4. Ba chỗ model bỏ sót / sai điển hình trên cảnh Việt Nam (đưa vào `edge_cases.csv`)

1. **Chỗ lỗi #1 (`stop_line` bị che một nửa dưới gầm xe SUV & `drivable` hụt bên trái):** Clip `c03` (`f001–f017`), Lớp `stop_line` & `drivable`: xe SUV trắng chắn ngang giữa làn làm `T01 stop_line` chỉ phủ nửa trái (cần kéo nối xuyên dưới gầm + `occluded=true`) và `T00 drivable` bị hụt mảng bên trái ở `f001–f003` (đưa vào `EC-03`).
2. **Chỗ lỗi #2 (`road_curb` bị tách track khi xe máy cắt ngang hoặc đỗ dọc vỉa hè):** Clip `c03` (`T02→T03`, `T06→T07`) và `c02`/`c07` (xe đỗ ven phố Hải Phòng & Đà Lạt): dù `SAM 3` bám bó vỉa rất mượt, các đoạn bị xe che khuất vẫn bị ngắt thành nhiều mảnh ngắn 1–4 frame (đưa vào `EC-02`).
3. **Chỗ lỗi #3 (Ám màu vạch trắng ban đêm dưới đèn vàng & nhầm `stop_line` thành `lane` ở `c09`):** Clip `c09` (`f001–f020`, ban đêm Đà Nẵng): ánh đèn cao áp vàng khiến model gán nhầm thuộc tính `color=yellow` cho vạch trắng và nhận nhầm vạch dừng ngang ở `f014` thành `T21 lane`; ngoài ra các đoạn vạch đứt ở `c05, c06, c08, c10` bị tách thành nhiều mảnh ngắn rời rạc (đưa vào `EC-04`, `EC-05`).

---

## 5. Quyết định dùng Pre-label cho Round 1 (2 dòng lý do có số liệu)

* **Quyết định:** **Sử dụng trọn bộ 10 file pre-label từ Ensemble 4 mô hình (`YOLO26x + YOLOP + SAM 3 + Mask2Former Swin-L`, 172 track)** tại `cvat_export/prelabel/` làm nền khởi điểm cho cả 4 lớp (`drivable`, `lane`, `road_curb`, `stop_line`).
* **Lý do (kèm số liệu):** Ensemble 4 mô hình đạt tỷ lệ tận dụng **`69,2%`** trên giao lộ Ba Đình `c03` (`15,4%` giữ + `53,8%` sửa nhẹ, bắt trọn đủ 4 lớp trên cả `c01`, `c03`, `c06` và bám sắc bó vỉa đỏ-trắng `c08`), rút ngắn mạnh thời gian vẽ polygon/polyline trên 200 frame nhưng bắt buộc soát 100% track để xoá **`30,8%`** nhiễu ngắn, nối **`2` cặp `ID switch`** và sửa lỗi ám màu/nhầm `stop_line` ở cảnh đêm `c09`.

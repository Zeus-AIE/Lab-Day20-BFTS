# BÁO CÁO ĐÁNH GIÁ PRE-LABEL (TASK 2)

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Ngày:** `2026-12-04` · **Clip đánh giá:** `c03` (`TP. Hồ Chí Minh — giao lộ có đèn`, 20 frame `1280×720`)  
**Phụ trách tổng hợp:** Phan Lê Hoàng Phúc (`2A202603180`) · **Chạy model GPU:** Trịnh Đức Mạnh (`2A202603167`) · **Reviewer kiểm:** Lã Thái Hòa (`2A202603069`)

---

## 1. Kiến trúc Ensemble 4 Mô hình chuyên dụng + SAM 3 (RTX 3060 6 GB)

* **File XML xuất sẵn chuẩn CVAT for video 1.1:** Trọn bộ **10 clip** (`cvat_export/prelabel/bfts_c01_prelabel.xml` → `bfts_c10_prelabel.xml`), tổng **`136` track** (`drivable`: 10, `lane`: 68, `road_curb`: 55, `stop_line`: 3), đã lọc sạch xe/người (chỉ dùng nội bộ để bật `occluded` và loại khỏi mặt đường). Ảnh xem trước làm mờ `QCD-26` tại `evidence_blurred/c03_prelabel_overlay_blurred.jpg`.
* **Chạy tuần tự 4 Stage an toàn VRAM (`low_vram_fallback_used = false`, `SAM 3 imgsz = 784` FP16, `Mask2Former 736×1280` FP16):**

| Stage | Mô hình chuyên dụng | Chuyên môn theo lớp Road v2.0 | Cơ chế hợp nhất & Hạn chế trên cảnh Việt Nam |
|---|---|---|---|
| **Stage A** | `YOLO26x` (`yolo26x.pt`, `imgsz=1280`, CUDA) | Bắt vật cản động (`person/car/motorcycle/bus/truck`) — **không xuất nhãn** | Chỉ dùng tính cờ `occluded=true` và trừ vật cản khỏi vùng đường |
| **Stage B** | `YOLOP` (`hustvl/YOLOP`, pretrain **100k ảnh BDD100K**) | Chuyên gia **Drivable Area (`da_seg`)** + **Lane Line (`ll_seg`)** & vạch ngang trước giao lộ | Vá vùng vạch đứt/bóng râm/đêm (`c09`) và bắt vạch `stop_line` trước ngựa vằn (`c03`); phải trừ mép `road_curb` vì BDD100K coi mép lề là lane |
| **Stage C** | **Meta `SAM 3`** (`sam3.pt`, `imgsz=784`, FP16) | Phân đoạn ngữ nghĩa mở theo từng prompt (`drivable road surface`, `road curb`, `lane marking`, `white stop line`) | Bó vỉa `road_curb` siêu mượt (đạt `conf 0,90–0,93` cả ngày `c01` lẫn đêm `c09`); phải trừ vùng `Crosswalk` của Mapillary để không nhầm vạch ngựa vằn thành `lane` |
| **Stage D** | `Mask2Former Swin-Large` (`mapillary-vistas-panoptic`, 216M, 25k ảnh đường phố) | Xương sống panoptic (`Road`, `Curb/Curb Cut`, `Barrier`, `Lane Marking`, `Crosswalk`, `Traffic Light`) | Giữ ranh giới mặt đường rộng tại giao lộ, tách chính xác `Crosswalk` & `Traffic Light` để khóa hình học `stop_line` (`≤ 4,5°`), nối track qua 20 frame bằng Hungarian matching |

### Tổng hợp số track 4-Model Ensemble trên toàn bộ 10 clip (`136` track)

| Clip | Cảnh | `drivable` | `lane` | `road_curb` | `stop_line` | Tổng track |
|---|---|---:|---:|---:|---:|---:|
| `c01` *(overlap)* | Giao lộ Huế | `1` | `5` | `4` | `1` | **`11`** |
| `c02` *(overlap)* | Phố dốc Đà Lạt (vạch mờ) | `1` | `10` | `7` | `0` | **`18`** |
| **`c03`** *(Task 2)* | **Giao lộ TP. HCM** | **`1`** | **`0`** | **`5`** | **`2`** | **`8`** |
| `c04` | Cầu Nhật Tân (vạch rõ) | `1` | `6` | `2` | `0` | **`9`** |
| `c05` | Đà Nẵng (dashcam 70mai) | `1` | `5` | `9` | `0` | **`15`** |
| `c06` | Hà Nội (dưới tuyến metro) | `1` | `7` | `2` | `0` | **`10`** |
| `c07` | Phố Đà Lạt (vạch mờ) | `1` | `8` | `5` | `0` | **`14`** |
| `c08` | Giao lộ Hải Phòng | `1` | `10` | `7` | `0` | **`18`** |
| `c09` | Đà Nẵng ban đêm | `1` | `1` | `8` | `0` | **`10`** |
| `c10` | Đại lộ biển Nha Trang | `1` | `16` | `6` | `0` | **`23`** |
| **Tổng cộng** | **10 clip × 20 frame = 200f** | **`10`** | **`68`** | **`55`** | **`3`** | **`136`** |

---

## 2. Bảng Review toàn bộ 8 Track trên clip đánh giá `c03` (`T00`–`T07`)

*(Đánh giá trực quan từ ảnh `evidence_blurred/c03_prelabel_overlay_blurred.jpg` — khi mở CVAT ở Task 2, Vượng/Mạnh/Phách xác nhận lại từng track trước khi bắt đầu Round 1.)*

| Track ID | Lớp nhãn | Khoảng frame | Người review | Phân loại (`giữ` / `sửa` / `xoá`) | `ID switch` trước khi sửa | Ghi chú lỗi thực tế trên `c03` |
|---:|---|---|---|---|---:|---|
| `T00` | `drivable` | `f001–f020` (20f) | Nguyễn Huy Vượng | `sửa` | `0` | Bám mặt đường rất sát quanh 5 người đi bộ, chỉ cần nắn mượt nhẹ vài đỉnh nhỏ gần bàn chân ở `f014–f020` |
| `T01` | `stop_line` | `f001–f008` (7f) | Nguyễn Huy Vượng | `sửa` | `1` *(đứt sang `T02`)* | Bắt chuẩn vạch dừng ngang trắng phía dưới vạch qua đường, nhưng đứt đoạn ở `f009–f011` và cần kéo dài sang phải |
| `T02` | `stop_line` | `f012–f018` (5f) | Nguyễn Huy Vượng | `sửa` | `0` *(gộp vào `T01`)* | Phần tiếp nối của chính vạch dừng `T01`; cần nối về 1 ID duy nhất `T01` + bật `occluded=true` khi bị che |
| `T03` | `road_curb` | `f001–f005` (5f) | Trịnh Đức Mạnh | `sửa` | `1` *(đứt sang `T04`)* | Bắt đúng mép bó vỉa ngang phía xa bên phải giao lộ nhưng đứt track khi dòng xe máy cắt ngang |
| `T04` | `road_curb` | `f003–f008` (6f) | Trịnh Đức Mạnh | `sửa` | `0` *(gộp vào `T03`)* | Đoạn tiếp nối của bó vỉa xa `T03` trong lúc bị xe máy che khuất (`occluded=true`) |
| `T05` | `road_curb` | `f015–f017` (3f) | Nguyễn Thế Phách | `xoá` | `0` | Mẩu bó vỉa ngắn 3 frame ở mép xa bị che bởi đoàn xe máy, độ tin cậy thấp |
| `T06` | `road_curb` | `f001–f020` (20f) | Trịnh Đức Mạnh | `giữ` | `0` | Bám cực sát dọc chân bó vỉa góc trái suốt cả 20/20 frame (`SAM 3 + Mapillary`) — không cần chỉnh |
| `T07` | `road_curb` | `f018–f019` (2f) | Nguyễn Thế Phách | `xoá` | `0` | Đoạn nhiễu ngắn 2 frame ở mép xa góc phải gần chân người đi bộ |

*(Đối chiếu nhanh trên clip overlap `c01` — 11 track: `T00 drivable` 20f, `T01 stop_line` 20f, `T04 road_curb` trái 20f, `T03 road_curb` phải 17f và 3 vạch `lane` chính bám chuẩn gần như trọn vẹn cả 20 frame.)*

---

## 3. Tổng hợp số liệu Pre-label Acceptance (`prelabel_acceptance`)

> **Kết quả trung thực trên cảnh Việt Nam (`c03`, 8/8 track):** Tận dụng được **`75,0%`** (`12,5%` giữ + `62,5%` sửa) và vẫn phải xoá **`25,0%`** track nhiễu ngắn + nối **`2` cặp `ID switch`** — chứng minh bắt buộc phải review 100% track để tránh IAA cao giả.

| Chỉ số (toàn bộ `8` track của `c03`) | Số lượng | Tỉ lệ (%) | Ghi chú |
|---|---:|---:|---|
| **Giữ (Accept)** | `1` | `12,5%` | `T06` (`road_curb` trái chuẩn suốt 20/20 frame) |
| **Sửa (Edit)** | `5` | `62,5%` | `T00` (nắn nhẹ mép `drivable`), `T01–T02` (nối `stop_line`), `T03–T04` (nối `road_curb` xa) |
| **Xoá (Delete)** | `2` | `25,0%` | `T05`, `T07` mẩu bó vỉa nhiễu ngắn 2–3 frame ở mép xa |
| **Bỏ sót (Missed)** | `≥ 3` | `—` | Nửa phải `stop_line` bị bóng cây/chân người đi bộ che (`c03`), đoạn `road_curb` góc dưới phải & sau hàng xe máy đỗ kín (`c02, c07`), vạch `lane` rất mờ (`c02`) |
| **Tổng `ID switch` trước khi sửa** | `2` *(cặp)* | `—` | `stop_line T01 → T02` (`f008→f012`) và `road_curb T03 → T04` (`f005→f008`) do người đi bộ & xe máy cắt ngang |

---

## 4. Ba chỗ model bỏ sót / sai điển hình trên cảnh Việt Nam (đưa vào `edge_cases.csv`)

1. **Chỗ lỗi #1 (`stop_line` bị cắt đoạn & mất nửa phải dưới bóng cây/chân người đi bộ):** Clip `c03`, Frame `f001–f020`, Lớp `stop_line`: dòng người đi bộ và bóng râm che nửa phải vạch dừng làm track bị ngắt thành `T01` (`f001–f008`) và `T02` (`f012–f018`) và mới phủ phần bên trái (đưa vào `EC-03`).
2. **Chỗ lỗi #2 (`road_curb` bị đứt track khi xe máy cắt ngang hoặc đỗ kín vỉa hè):** Clip `c03` (`f001–f008`, `T03→T04`) và `c02`/`c07` (xe máy đỗ kín lề phải Đà Lạt): dù `SAM 3` làm mượt bó vỉa rõ rệt, các đoạn bị đoàn xe máy che hoàn toàn vẫn bị tách thành nhiều mảnh ngắn (đưa vào `EC-02`).
3. **Chỗ lỗi #3 (Vạch `lane` mờ/phai trên đường hẻm cũ & phân mảnh vạch đứt):** Clip `c02` (Đà Lạt vạch mờ) và `c10` (đại lộ nhiều đoạn vạch đứt): một số nét sơn quá mờ bị bỏ sót hoặc từng nét vạch đứt liền kề bị tách thành nhiều track nhỏ rời rạc (đưa vào `EC-01`, `EC-04`).

---

## 5. Quyết định dùng Pre-label cho Round 1 (2 dòng lý do có số liệu)

* **Quyết định:** **Sử dụng trọn bộ 10 file pre-label từ Ensemble 4 mô hình (`YOLO26x + YOLOP + SAM 3 + Mask2Former Swin-L`, 136 track)** tại `cvat_export/prelabel/` làm nền khởi điểm cho cả 4 lớp (`drivable`, `lane`, `road_curb`, `stop_line`).
* **Lý do (kèm số liệu):** Ensemble 4 mô hình đạt tỷ lệ tận dụng **`75,0%`** trên giao lộ đông người `c03` (`12,5%` giữ + `62,5%` sửa nhẹ, riêng cầu `c04` và giao lộ `c01` bắt sạch 0 vạch dừng giả), giúp tiết kiệm thời gian vẽ tay polygon/polyline trên 200 frame trong 30′, nhưng bắt buộc soát 100% track để xoá **`25,0%`** nhiễu ngắn, nối **`2` cặp `ID switch`** và vẽ bù **`≥ 3`** đoạn bị che/bỏ sót.

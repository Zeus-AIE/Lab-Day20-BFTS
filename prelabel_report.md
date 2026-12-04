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

*(Số liệu đối chiếu trực tiếp bằng `python tools/prelabel_acceptance.py` giữa `bfts_c03_prelabel.xml` với bản chuẩn cuối `bfts_c03_vuong.xml` sau khi sửa sạch theo `guideline_v1`.)*

| Track Prelabel | Lớp nhãn | Khoảng frame | Người review | Phân loại thực tế (`giữ` / `sửa` / `xoá`) | Đối chiếu (`GT Track`, `IoU`, độ lệch) | Ghi chú đánh giá trên `c03` (Ba Đình, Hà Nội) |
|---:|---|---|---|---|---|---|
| `T00` | `drivable` | `f001–f020` (20f) | Nguyễn Huy Vượng | **`Giữ`** | `GT T00` (`IoU=0,95`, `attr=100%`) | Bám mặt đường rất sát quanh SUV trắng & xe máy suốt 20/20f |
| `T01` | `stop_line` | `f002–f017` (16f) | Nguyễn Huy Vượng | **`Sửa`** | `GT T01` (`IoU=0,70`, `11,8 px`) | Bắt chuẩn nửa trái vạch dừng; cần kéo nối xuyên dưới gầm SUV & giữ `f001` |
| `T02` | `road_curb` | `f012–f016` (3f) | Trịnh Đức Mạnh | **`Xoá / Thay`** | `-` *(Vượng vẽ lại `GT T03`)* | Đoạn đảo bó vỉa giữa đứt mảnh; vẽ lại `GT T03` mượt 5f |
| `T03` | `road_curb` | `f013–f016` (2f) | Trịnh Đức Mạnh | **`Xoá`** | `-` | Mẩu bó vỉa 2 frame quá ngắn, bị tách ID |
| `T04` | `road_curb` | `f001–f020` (19f) | Trịnh Đức Mạnh | **`Giữ`** | `GT T02` (`IoU=0,83`, `2,0 px`) | Bám sát bó vỉa đỏ-trắng bên phải (`SAM 3 + Mapillary`) suốt 19/20f |
| `T05` | `road_curb` | `f013–f020` (6f) | Trịnh Đức Mạnh | **`Sửa`** | `GT T04` (`IoU=0,60`, `4,7 px`) | Bó vỉa ngang đối diện bên trái, cần gộp và nắn lại góc cua |
| `T06` | `road_curb` | `f016–f020` (5f) | Trịnh Đức Mạnh | **`Sửa`** | `GT T05` (`IoU=0,74`, `2,9 px`) | Bó vỉa đối diện bên phải, sửa đồng bộ thuộc tính `occluded` (`attr 0% -> 100%`) |
| `T07` | `road_curb` | `f017–f020` (4f) | Trịnh Đức Mạnh | **`Xoá`** | `-` *(gộp/bỏ dư)* | Đoạn nối dư khi xe máy che kín |
| `T08` | `road_curb` | `f020` (1f) | Nguyễn Thế Phách | **`Xoá`** | `-` | Mẩu nhiễu 1 frame sát mép phải khung cuối |
| `T09` | `road_curb` | `f020` (1f) | Nguyễn Thế Phách | **`Xoá`** | `-` | Mẩu nhiễu 1 frame trùng chân cột đèn giao thông |
| `T10` | `lane` | `f001` (1f) | Nguyễn Thế Phách | **`Xoá`** | `-` | Mẩu vạch mép sát bó vỉa chỉ xuất hiện 1 frame đầu |
| `T11` | `lane` | `f015–f019` (5f) | Nguyễn Huy Vượng | **`Xoá / Vẽ lại`** | `-` *(Vượng vẽ `GT T06`)* | Ngắn & lệch góc; Vượng vẽ mới `GT T06` dài suốt `f001–f020` |
| `T12` | `lane` | `f019–f020` (2f) | Nguyễn Thế Phách | **`Xoá`** | `-` | Nhiễu 2 frame bám nhầm mép vạch ngựa vằn |

*(Ghi chú: 2 GT track mới trong `bfts_c03_vuong.xml` không lấy trực tiếp từ prelabel gồm `GT T03` vẽ lại đảo bó vỉa giữa và `GT T06` vẽ mới toàn bộ vạch `lane` 20f.)*

---

## 3. Tổng hợp số liệu Pre-label Acceptance (`prelabel_acceptance.py` trên `c03`)

> **Kết quả kiểm định thực tế bằng script trên 13 track prelabel của `c03`:** Tận dụng trực tiếp **`38,5%`** (`15,4%` giữ nguyên + `23,1%` sửa lại, đặc biệt giữ được `drivable T00 IoU=0,95` và `road_curb T04 IoU=0,83`), phải xoá/vẽ lại **`61,5%`** (`8/13` track nhiễu 1–2 frame hoặc ngắn lệch) và vẽ mới **`2` track bị bỏ sót/vẽ lại** (`GT T03, T06`). Điều này chứng minh **bắt buộc phải soát & lọc 100% pre-label** để tránh bẫy giữ nguyên pre-label (`F1 = 0,965` ở IAA v0).

| Chỉ số (đo trực tiếp từ `tools/prelabel_acceptance.py` trên `13` track `c03`) | Số lượng | Tỉ lệ (%) | Ghi chú kiểm chứng |
|---|---:|---:|---|
| **Giữ (Accept)** | `2` | `15,4%` | `T00 drivable` (`IoU=0,95`) và `T04 road_curb` đỏ-trắng phải (`IoU=0,83`) |
| **Sửa (Edit)** | `3` | `23,1%` | `T01 stop_line` (`IoU=0,70`), `T05 road_curb` (`IoU=0,60`), `T06 road_curb` (`IoU=0,74`) |
| **Xoá / Bỏ (Delete)** | `8` | `61,5%` | `T03, T08, T09, T10, T12` (nhiễu 1–2f) + `T02, T07, T11` (đoạn ngắn bị vẽ lại sạch hơn) |
| **Bỏ sót / Vẽ mới (Missed GT)** | `2` | `—` | `GT T03` (đảo bó vỉa giữa vẽ lại sạch) & `GT T06` (vạch `lane` xuyên suốt 20f) |
| **Tổng track tận dụng được (`Giữ + Sửa`)** | `5` | `38,5%` | Tiết kiệm phần nền khó nhất (`drivable` 20f, `stop_line` 16f, bó vỉa 19f) |

---

## 4. Ba chỗ model bỏ sót / sai điển hình trên cảnh Việt Nam (đưa vào `edge_cases.csv`)

1. **Chỗ lỗi #1 (`stop_line` bị che một nửa dưới gầm xe SUV & `drivable` hụt bên trái):** Clip `c03` (`f001–f017`), Lớp `stop_line` & `drivable`: xe SUV trắng chắn ngang giữa làn làm `T01 stop_line` chỉ phủ nửa trái (cần kéo nối xuyên dưới gầm + `occluded=true`) và `T00 drivable` bị hụt mảng bên trái ở `f001–f003` (đưa vào `EC-03`).
2. **Chỗ lỗi #2 (`road_curb` bị tách track khi xe máy cắt ngang hoặc đỗ dọc vỉa hè):** Clip `c03` (`T02→T03`, `T06→T07`) và `c02`/`c07` (xe đỗ ven phố Hải Phòng & Đà Lạt): dù `SAM 3` bám bó vỉa rất mượt, các đoạn bị xe che khuất vẫn bị ngắt thành nhiều mảnh ngắn 1–4 frame (đưa vào `EC-02`).
3. **Chỗ lỗi #3 (Ám màu vạch trắng ban đêm dưới đèn vàng & nhầm `stop_line` thành `lane` ở `c09`):** Clip `c09` (`f001–f020`, ban đêm Đà Nẵng): ánh đèn cao áp vàng khiến model gán nhầm thuộc tính `color=yellow` cho vạch trắng và nhận nhầm vạch dừng ngang ở `f014` thành `T21 lane`; ngoài ra các đoạn vạch đứt ở `c05, c06, c08, c10` bị tách thành nhiều mảnh ngắn rời rạc (đưa vào `EC-04`, `EC-05`).

---

## 5. Quyết định dùng Pre-label cho Round 1 (2 dòng lý do có số liệu)

* **Quyết định:** **Sử dụng trọn bộ 10 file pre-label từ Ensemble 4 mô hình (`YOLO26x + YOLOP + SAM 3 + Mask2Former Swin-L`, 172 track)** tại `cvat_export/prelabel/` làm nền khởi điểm cho cả 4 lớp (`drivable`, `lane`, `road_curb`, `stop_line`).
* **Lý do (kèm số liệu đo bởi `tools/prelabel_acceptance.py`):** Trên `c03`, pre-label giữ/sửa dùng được ngay **`38,5%`** (`15,4%` giữ + `23,1%` sửa, tiêu biểu `drivable T00 IoU=0,95` và `road_curb T04 IoU=0,83`), giúp dựng nhanh khung nền 4 lớp trên 200 frame nhưng bắt buộc xoá/vẽ lại **`61,5%`** track nhiễu ngắn & bù **`2`** track (`GT T03, T06`) để tránh lệch chuẩn.

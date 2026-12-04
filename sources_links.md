# Danh sách 10 Video gốc & 200 Keyframe Việt Nam (`c01` → `c10`)

> **Quy cách đã kiểm chứng & tối ưu theo 4 lớp Road v2.0 (`drivable`, `lane`, `road_curb`, `stop_line`):** **10 video khác nhau** góc thẳng 4K (không fisheye, không HUD, không gương xe, không watermark) tại 6 thành phố Việt Nam (Huế, Hà Nội, Đà Nẵng, Đà Lạt, TP.HCM, Nha Trang). Toàn bộ 10 clip đều làm nổi bật rõ mặt đường, vạch làn (trắng/vàng, nét đứt/liền), bó vỉa hè/dải phân cách và 4 giao lộ có vạch dừng `stop_line` (`c01`, `c03`, `c06`, `c09`). Mỗi clip gồm **20 ảnh JPG liên tục (1280×720 px)** → tổng **200 keyframe**.

---

## Bảng tổng hợp 10 Clip & Đường link Video gốc

| Clip | Vai trò | Thành phố | Loại cảnh (`scene`) | Điều kiện | Mốc cắt (`start_time`) | Thư mục 20 frame | Kênh & Tiêu đề video | Link YouTube gốc |
|---|---|---|---|---|---|---|---|---|
| **`c01`** | **Overlap #1** | Huế | `giao lo co den` | Ngày | `00:08:00` | [frames/c01](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c01) | **Tin Tom USA** — *HUE City - Vietnam - Driving Tour 4k* *(đủ 4 lớp: `drivable`, `lane`, `road_curb`, `stop_line`)* | https://www.youtube.com/watch?v=OCEZ4xIWJvY |
| **`c02`** | **Overlap #2** | Đà Nẵng | `hem / vach mo` | Ngày | `00:02:00` | [frames/c02](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c02) | **Drive with Kiet** — *4K POV Driving Tour in Da Nang City Through Busy Hai Phong Street* *(phố nội đô góc thẳng, vạch tim vàng đứt mờ & bó vỉa 2 bên)* | https://www.youtube.com/watch?v=eP3ADXLZ8og |
| **`c03`** | Riêng (Vượng + Pre-label T2) | Hà Nội | `giao lo co den` | Ngày | `00:19:53` | [frames/c03](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c03) | **Daily Drive VN** — *Hanoi Driving Tour 4K \| Center Ba Đình* *(giao lộ đèn đỏ Ba Đình đủ 4 lớp: `stop_line` trắng đậm, `lane`, bó vỉa đỏ-trắng & `drivable`)* | https://www.youtube.com/watch?v=nrvsR1e8akY |
| **`c04`** | Riêng (Vượng) | Hà Nội | `duong co vach ro` | Ngày | `00:04:00` | [frames/c04](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c04) | **Daily Drive VN** — *Hanoi Driving Tour 4K \| Exploring Hanoi's New Skyline* *(Cầu Nhật Tân 4 làn trắng đứt/liền & bó vỉa thành cầu sắc nét)* | https://www.youtube.com/watch?v=zQiQEpP371Y |
| **`c05`** | Riêng (Mạnh) | Đà Nẵng | `duong co vach ro` | Ngày | `00:03:00` | [frames/c05](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c05) | **Drive with Kiet** — *4K Da Nang Vietnam Driving Tour Through Beautiful Beach Road - Vo Nguyen Giap Street* *(đại lộ biển 4K góc thẳng, đa làn trắng & bó vỉa giữa)* | https://www.youtube.com/watch?v=7MTU4Fp5LJw |
| **`c06`** | Riêng (Mạnh) | Hà Nội | `nhieu bien bao` | Ngày | `00:27:13` | [frames/c06](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c06) | **Daily Drive VN** — *Hanoi Driving Tour 4K \| Tây Mỗ to Nhật Tân Bridge via Trần Duy Hưng & Nguyễn Chí Thanh* *(nhiều biển báo giao lộ + đủ 4 lớp có `stop_line`)* | https://www.youtube.com/watch?v=IVUK6m5dlXQ |
| **`c07`** | Riêng (Phách) | Đà Lạt | `hem / vach mo` | Ngày | `00:08:00` | [frames/c07](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c07) | **Vietnam Driving** — *Daily Life in Motion \| POV Drive Through Da Lat City, Vietnam* *(phố góc thẳng, vạch tim mờ kết hợp vạch mép trắng & bó vỉa rõ)* | https://www.youtube.com/watch?v=lUgJZHmPpxg |
| **`c08`** | Riêng (Phách) | TP.HCM | `nhieu bien bao` | Ngày | `00:25:10` | [frames/c08](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c08) | **Trace Tread** — *Saigon Drive 4K \| Relaxing Driving Tour Through Ho Chi Minh City* *(đại lộ Sài Gòn thoáng xe, nhiều biển báo, vạch làn nét & bó vỉa đỏ-trắng 2 bên)* | https://www.youtube.com/watch?v=o-uOQQwt4fw |
| **`c09`** | Riêng (Hòa) | Đà Nẵng | `giao lo co den` | **Đêm** | `00:05:03` | [frames/c09](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c09) | **Drive with Kiet** — *BEAUTIFUL Night Driving in Da Nang City Vietnam \| Vo Nguyen Giap, Ho Xuan Huong, Tien Son Bridge 4K* *(đêm 4K không gương/watermark, đủ 4 lớp có `stop_line`)* | https://www.youtube.com/watch?v=gyGl6Ri4brM |
| **`c10`** | Riêng (Phúc) | Nha Trang | `duong co vach ro` | Ngày | `00:03:00` | [frames/c10](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c10) | **Vietnam Driving** — *Nha Trang Drive - Discovering Vietnam’s Stunning Coastal City* *(đại lộ biển 4 làn trắng/vàng & bó vỉa 2 bên sắc nét)* | https://www.youtube.com/watch?v=xMZeAo9Lc7I |

---

## Kiểm tra phân bổ yêu cầu bài lab & độ phủ 4 lớp Road v2.0
* **Tổng số frame:** `10 clip × 20 frame = 200 ảnh JPG` (tất cả `1280×720 px`, đặt tên `bfts_cXX_001.jpg` → `020.jpg`, không frame trùng).
* **Phủ đủ 4 loại cảnh bắt buộc:**
  * Giao lộ có đèn (`giao lo co den`): **3 clip** (`c01`, `c03`, `c09`) — yêu cầu `≥ 2` ✓
  * Đường có vạch rõ (`duong co vach ro`): **3 clip** (`c04`, `c05`, `c10`) — yêu cầu `≥ 2` ✓
  * Phố/hẻm vạch mờ (`hem / vach mo`): **2 clip** (`c02`, `c07`) — yêu cầu `≥ 2` ✓
  * Đoạn nhiều biển báo (`nhieu bien bao`): **2 clip** (`c06`, `c08`) — yêu cầu `≥ 2` ✓
  * Ban đêm (`dem`): **1 clip** (`c09`) — khuyến nghị `≥ 1` ✓
* **Làm nổi bật 4 lớp Road v2.0:** `drivable` (**10/10** clip), `lane` (**10/10** clip — đủ trắng/vàng, nét đứt/liền), `road_curb` (**10/10** clip — bó vỉa đá, bê tông, sơn đỏ-trắng, dải phân cách), `stop_line` (**4/10** clip — `c01`, `c03`, `c06` ban ngày & `c09` ban đêm).
* **Ảnh tổng quan 10 clip:** [contact_sheet.jpg](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/contact_sheet.jpg)

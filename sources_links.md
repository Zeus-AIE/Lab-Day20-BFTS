# Danh sách 10 Video gốc & 200 Keyframe Việt Nam (`c01` → `c10`)

> **Quy cách đã kiểm chứng:** **10 video khác nhau** tại 7 tỉnh/thành phố (Huế, Đà Lạt, TP.HCM, Hà Nội, Đà Nẵng, Hải Phòng, Nha Trang), không cảnh chợ, mật độ thông thoáng, đa dạng phương tiện (ô tô con, bán tải, SUV, xe buýt, xe máy, xe đạp/người đi bộ). Mỗi video cắt **1 đoạn 4 giây liên tục @ 5 fps = 20 ảnh JPG (1280×720 px)** → tổng **200 keyframe**.

---

## Bảng tổng hợp 10 Clip & Đường link Video gốc

| Clip | Vai trò | Thành phố | Loại cảnh (`scene`) | Điều kiện | Mốc cắt (`start_time`, 4 s) | Thư mục 20 frame | Kênh & Tiêu đề video | Link YouTube gốc |
|---|---|---|---|---|---|---|---|---|
| **`c01`** | **Overlap #1** | Huế | `giao lo co den` | Ngày | `00:08:00` | [frames/c01](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c01) | **Tin Tom USA** — *HUE City - Vietnam - Driving Tour 4k* | https://www.youtube.com/watch?v=OCEZ4xIWJvY |
| **`c02`** | **Overlap #2** | Đà Lạt | `hem / vach mo` | Ngày | `00:05:00` | [frames/c02](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c02) | **Vietnam Driving** — *Exploring Da Lat City on Wheels \| Vietnam Driving* | https://www.youtube.com/watch?v=DWBPR1HOZhg |
| **`c03`** | Riêng (Vượng + Pre-label T2) | TP.HCM | `giao lo co den` | Ngày | `00:05:00` | [frames/c03](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c03) | **World Driving Tours** — *Ho Chi Minh City, Vietnam - 4K Driving Tour - City Center - Saigon Vietnam* | https://www.youtube.com/watch?v=gZWiLrQnb10 |
| **`c04`** | Riêng (Vượng) | Hà Nội | `duong co vach ro` | Ngày | `00:04:00` | [frames/c04](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c04) | **Daily Drive VN** — *Hanoi Driving Tour 4K \| Exploring Hanoi's New Skyline* | https://www.youtube.com/watch?v=zQiQEpP371Y |
| **`c05`** | Riêng (Mạnh) | Đà Nẵng | `nhieu bien bao` | Ngày | `00:05:00` | [frames/c05](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c05) | **Da Nang Driving 4K** — *Driving in Da Nang Vietnam 4K – City Street Tour Dashcam* | https://www.youtube.com/watch?v=hBMctt1ZKlk |
| **`c06`** | Riêng (Mạnh) | Hà Nội | `nhieu bien bao` | Ngày | `00:48:00` | [frames/c06](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c06) | **Raw Hanoi Sounds** — *Driving in Hanoi Vietnam 4K \| Busy City Traffic & Urban Street Tour* | https://www.youtube.com/watch?v=l-cQOa5K2X0 |
| **`c07`** | Riêng (Phách) | Đà Lạt | `hem / vach mo` | Ngày | `00:08:00` | [frames/c07](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c07) | **Vietnam Driving** — *Daily Life in Motion \| POV Drive Through Da Lat City, Vietnam* | https://www.youtube.com/watch?v=lUgJZHmPpxg |
| **`c08`** | Riêng (Phách) | Hải Phòng | `nhieu bien bao` | Ngày | `00:03:00` | [frames/c08](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c08) | **VIỆT NAM QUANH TA** — *Pure Freedom! Cruising the Most Gorgeous Streets of Hai Phong \| 4K POV.1011262* | https://www.youtube.com/watch?v=Copmmhj5p5w |
| **`c09`** | Riêng (Hòa) | Đà Nẵng | `giao lo co den` | **Đêm** | `00:03:00` | [frames/c09](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c09) | **ASIA RIDE & WALK POV** — *Da Nang at Night: The Iconic Dragon Bridge \| Relaxing Scooter POV 4K HDR* | https://www.youtube.com/watch?v=ao3ZvVWaTao |
| **`c10`** | Riêng (Phúc) | Nha Trang | `duong co vach ro` | Ngày | `00:03:00` | [frames/c10](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/frames/c10) | **Vietnam Driving** — *Nha Trang Drive - Discovering Vietnam’s Stunning Coastal City* | https://www.youtube.com/watch?v=xMZeAo9Lc7I |

---

## Kiểm tra phân bổ yêu cầu bài lab
* **Tổng số frame:** `10 clip × 20 frame = 200 ảnh JPG` (tất cả `1280×720 px`, đặt tên `team5_cXX_001.jpg` → `020.jpg`, không frame trùng).
* **Phủ đủ 4 loại cảnh:**
  * Giao lộ có đèn (`giao lo co den`): **3 clip** (`c01`, `c03`, `c09`) — yêu cầu `≥ 2` ✓
  * Đường có vạch rõ (`duong co vach ro`): **2 clip** (`c04`, `c10`) — yêu cầu `≥ 2` ✓
  * Phố/hẻm vạch mờ (`hem / vach mo`): **2 clip** (`c02`, `c07`) — yêu cầu `≥ 2` ✓
  * Đoạn nhiều biển báo (`nhieu bien bao`): **3 clip** (`c05`, `c06`, `c08`) — yêu cầu `≥ 2` ✓
  * Ban đêm (`dem`): **1 clip** (`c09`) — khuyến nghị `≥ 1` ✓
* **Ảnh tổng quan 10 clip:** [contact_sheet.jpg](file:///C:/Users/ADMIN/.gemini/antigravity/scratch/Lab_Day20_Team5/contact_sheet.jpg)
* **Lưu ý `QCD-26`:** Nếu cắt ảnh từ `c05` (dashcam 70mai có dòng tọa độ GPS ở mép dưới) hoặc bất kỳ clip nào có biển số/mặt người rõ để đưa lên Slide/Form CR, nhớ làm mờ biển số/mặt người và che dòng GPS trước khi nộp.

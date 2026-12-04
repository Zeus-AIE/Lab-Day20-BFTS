# Hướng dẫn cắt và chuẩn hóa 200 Frame (`frames/`)

> **Phụ trách chính (Task 0):** Nguyễn Thế Phách (`2A202603045`, Data Lead R1)  
> **Mục tiêu cứng trước 10:05:** Đủ **10 clip × 20 frame = 200 ảnh JPG** (4 s liên tục @ 5 fps, rộng `1280 px`), kèm `contact_sheet.jpg` và `sources.csv` hợp lệ để Coach kiểm tra.

---

## 1. Quy chuẩn từng clip (`QCD-27`)

* **Số lượng:** Đúng **10 video giao thông Việt Nam khác nhau** (`c01` → `c10`), mỗi video chỉ lấy **1 đoạn 4 giây liên tục**.
* **Thông số cắt:** `5 fps` → đúng **20 frame / clip** (`001` → `020`), bề ngang `1280 px` (`scale=1280:-2`), định dạng JPG chất lượng cao (`-q:v 2`).
* **Đặt tên bắt buộc:** `frames/cXX/teamX_cXX_%03d.jpg` (ví dụ `frames/c01/team5_c01_001.jpg` ... `team5_c01_020.jpg`) để CVAT sắp đúng thứ tự frame.
* **Đủ 4 loại cảnh:**
  * `≥ 2` giao lộ có đèn
  * `≥ 2` đường có vạch rõ
  * `≥ 2` hẻm, vạch mờ hoặc không vạch
  * `≥ 2` đoạn nhiều biển báo
  * *(Nên có `≥ 1` clip ban đêm hoặc trời mưa)*
* **Loại bỏ ngay ở bước lọc:** Video tua nhanh, quay dọc, cầm tay rung mạnh, chữ/logo/sticker che quá 10% khung hình, camera trong xe quay người, cảnh tai nạn, video ghép/chỉnh màu mạnh, và **tuyệt đối loại video quay khi người quay đang lái xe** (vi phạm bị **0/10đ thu thập**).

---

## 2. Lệnh `ffmpeg` & `yt-dlp` chuẩn (PowerShell / Bash)

### Tải video Creative Commons (chỉ tải SAU KHI đã ghi URL & giấy phép vào `sources.csv`)
> **CẤM:** Không tải video YouTube mang *Standard YouTube License*. Chỉ chọn video ghi rõ **Creative Commons (CC BY)** hoặc dùng video tự quay / dashcam người thân có đồng ý nội bộ.

```powershell
yt-dlp -f "bv*[height<=1080]" -o "raw/v05.mp4" "<URL_CC_BY>"
```

### Cắt đúng 20 frame cho mỗi clip (ví dụ `v01.mp4` bắt đầu ở `00:01:23`)
```powershell
New-Item -ItemType Directory -Force -Path "frames/c01" | Out-Null
ffmpeg -ss 00:01:23 -i "raw/v01.mp4" -vf "fps=5,scale=1280:-2" -frames:v 20 -q:v 2 "frames/c01/team5_c01_%03d.jpg"
(Get-ChildItem "frames/c01/*.jpg").Count  # Bắt buộc phải ra 20
```

*(Hoặc chạy thẳng script `make_clips` của lớp từ repo `K5-L23-Day20-SVM-Student` đọc tự động từ `sources.csv`.)*

---

## 3. Contact Sheet, Kiểm tự động & Quyền riêng tư (`QCD-25..27`)

1. **Tạo `contact_sheet.jpg`:** Chạy `make_clips` để xuất ảnh ghép tổng quan 10 clip → nhìn nhanh để loại clip mờ, chói nắng, frame trùng do video giật hoặc không thấy mặt đường.
2. **Kiểm tra tự động bằng `check_dataset`:** Chạy trước **10:05** (và chạy lại ở Task 6) để xác nhận đủ `10 × 20 = 200` ảnh, đúng `1280 px`, đủ cột `sources.csv`.
3. **Làm mờ thông tin cá nhân (`QCD-26`):**
   * Không đưa thư mục `raw/` vào gói nộp Drive hay gửi qua email.
   * Mọi ảnh frame đưa lên slide `present.pdf`, Form CR hoặc Edge Case Registry chung **bắt buộc làm mờ biển số xe, mặt người nhìn rõ và che dòng tọa độ GPS** (nếu dashcam in lên hình).

# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v0

**Nhóm:** `[Tên nhóm]` · **Phiên bản:** `v0` · **Ngày:** `[YYYY-MM-DD]` · **Cơ sở:** Guideline Road v2.0  
**Dữ liệu:** 10 clip đường phố Việt Nam × 20 frame liên tục (4 s @ 5 fps, `1280 px`) = **200 frame**  
**Guideline Owner (R1):** Phan Lê Hoàng Phúc (`2A202603180`) · **Reviewer (R1):** Lã Thái Hòa (`2A202603069`)

> **PHẠM VI CẤM GÁN:** Tuyệt đối **KHÔNG gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các đối tượng này che phần tử đường, bật thuộc tính `occluded = true` cho phần tử đường đó.

---

## 1. Các lớp cốt lõi đã chọn (4–5 lớp từ Road v2.0)

*Xem `contact_sheet.jpg` của 10 clip để chọn 4–5 lớp xuất hiện nhiều nhất và ghi lý do cụ thể:*

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc (theo Road v2.0) | Lý do chọn theo đặc thù 10 clip của nhóm |
|---:|---|---|---|---|
| 1 | `lane` | Polyline | `style`, `color`, `occluded` | `[VD: Xuất hiện ở 8/10 clip đường phố, thường bị xe máy che đứt đoạn]` |
| 2 | `drivable` | Polygon | `occluded` | `[VD: Có X/10 clip là hẻm không vạch hoặc vạch mờ nên cần vùng xe chạy được]` |
| 3 | `traffic_light` | Box | `color` (`red`/`yellow`/`green`/`off`), `occluded` | `[VD: Có X/10 clip là giao lộ có đèn, kiểm soát đổi màu & chống flicker]` |
| 4 | `traffic_sign` | Box | `group` (cấm/nguy hiểm/hiệu lệnh/chỉ dẫn), `occluded` | `[VD: Có X/10 clip đoạn nhiều biển báo cũ/mới lẫn nhau]` |
| 5 | `[crosswalk / stop_line / road_curb / road_arrow / road_text]` | `[Polygon / Polyline / Box]` | `[Thuộc tính theo Road v2.0]` | `[Ghi lý do hoặc xóa dòng nếu chỉ chọn 4 lớp]` |

---

## 2. Vùng không gán (bắt buộc cho dữ liệu tự thu thập Việt Nam)

*Không vẽ nhãn đè lên hoặc mở rộng vùng lái (`drivable`) vào các khu vực sau:*
* **Chữ in trên hình của camera hành trình:** Ngày giờ, tốc độ (km/h), logo hãng camera, dòng tọa độ GPS ở góc trên/dưới khung hình.
* **Bộ phận xe quay:** Nắp capo ô tô, gạt mưa, giá kẹp điện thoại, tay lái/gương chiếu hậu (nếu quay từ xe máy).
* **Nhiễu thị giác:** Vết bẩn, vệt nước mưa đọng cố định trên kính lái hoặc vùng phản chiếu táp-lô trên kính.

---

## 3. Năm quy tắc bắt buộc cho Video Tracking (20 frame / clip @ 5 fps)

1. **Giữ nguyên ID xuyên suốt clip (`QCV-21`):** Mỗi vạch, biển, đèn chỉ mang **duy nhất 1 Track ID** trong toàn bộ 20 frame; không gộp 2 vật thể vào 1 ID.
2. **Xử lý khi bị xe máy/ô tô che (`QCV-24`):** Nếu vạch/biển bị xe che tạm thời **≤ `[X, gợi ý: 3–4]` frame liên tiếp** và chắc chắn cùng một đối tượng → giữ nguyên ID cũ, bật `occluded = true`. Nếu khuất lâu hơn hoặc không chắc chắn → ngắt track (`outside = true`), mở track mới và ghi vào `edge_cases.csv`.
3. **Mở track mới (`QCV-24`):** Bắt đầu tại frame đầu tiên vật thể đi vào cảnh và nhìn rõ lớp (box tối thiểu **`[W×H, gợi ý: 12×12]` px**; vạch dài tối thiểu **`[L, gợi ý: 20]` px**).
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay tại frame vật thể rời khỏi khung hình (không để box/polyline kẹt ở mép ảnh).
5. **Thuộc tính & Nội suy mượt (`QCV-22`, `QCV-23`):** Đổi thuộc tính (`color` đèn) đúng tại frame đổi thật, cấm nhảy qua lại (flicker). Vẽ ở keyframe rồi dùng nội suy của CVAT; độ lệch vạch ≤ **5 px**, không để hình giật **> 10 px** giữa 2 frame liền kề.

---

## 4. Ca còn chưa rõ sau 3 frame gán thử (tối thiểu 3 dòng → `edge_cases.csv`)

| Mã | Clip + Frame | Lớp | Hai cách hiểu khác nhau đang phân vân | Hướng gán tạm ở v0 |
|---|---|---|---|---|
| `EC-01` | `[c01 fXX]` | `[lane]` | `[VD: Vạch bị xe máy che 4 frame có giữ ID cũ không]` | `[Tạm giữ ID + occluded]` |
| `EC-02` | `[c02 fXX]` | `[traffic_light]` | `[VD: Đèn đếm ngược cạnh đèn chính có gộp chung 1 box không]` | `[Tạm tách riêng / chỉ gán đèn]` |
| `EC-03` | `[c01 fXX]` | `[traffic_sign]` | `[VD: Biển phụ nhỏ dưới biển chính gộp hay tách]` | `[Ghi cách tạm thống nhất]` |

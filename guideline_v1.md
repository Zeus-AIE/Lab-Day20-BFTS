# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v1

**Nhóm:** `[Tên nhóm]` · **Phiên bản:** `v1` (cập nhật từ `v0`) · **Ngày:** `[YYYY-MM-DD]` · **Cơ sở:** Road v2.0 + Edge Case Registry lớp  
**Dữ liệu áp dụng:** 10 clip Việt Nam × 20 frame (`c01, c02` overlap; `c03..c10` riêng) = **200 frame**  
**Chuyển giao R1→R2:** Phan Lê Hoàng Phúc (`2A202603180`) → Trịnh Đức Mạnh (`2A202603167`) · **Reviewer R2:** Nguyễn Huy Vượng (`2A202603133`)

> **NGUYÊN TẮC CẬP NHẬT v1:** Chỉ đưa vào bản v1 những quy tắc đã có **Form CR được Coach duyệt (`Approve`)**, các mục từ **Edge Case Registry chung**, và phần bổ sung **vùng không gán** cho dữ liệu lỗi Loại D (đối chiếu `changelog.md`). Tuyệt đối không sửa miệng.

---

## 1. Các lớp cốt lõi (4–5 lớp đã chọn từ Road v2.0)

*Cấm gán xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp.*

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc | Ghi chú cập nhật ở v1 |
|---:|---|---|---|---|
| 1 | `lane` | Polyline | `style`, `color`, `occluded` | `[Giữ nguyên / Cập nhật theo CR-XX]` |
| 2 | `drivable` | Polygon | `occluded` | `[Giữ nguyên / Cập nhật theo CR-XX]` |
| 3 | `traffic_light` | Box | `color`, `occluded` | `[Giữ nguyên / Cập nhật theo CR-XX]` |
| 4 | `traffic_sign` | Box | `group`, `occluded` | `[Giữ nguyên / Cập nhật theo CR-XX]` |
| 5 | `[Lớp thứ 5 nếu chọn]` | `[Hình học]` | `[Thuộc tính]` | `[Giữ nguyên / Cập nhật theo CR-XX]` |

---

## 2. Vùng không gán (đã bổ sung từ lỗi dữ liệu Loại D ở Task 5)

* **Giữ nguyên từ v0:** Chữ giờ/tốc độ/GPS của camera hành trình; nắp capo, giá kẹp, gương chiếu hậu; vết bẩn/nước mưa cố định trên kính.
* **Bổ sung từ Loại D (nếu phát hiện ở Task 5, đã ghi `sources.csv`):** `[VD: Clip c02 góc dưới phải bị chói nắng gắt/lá cây che khuất hoàn toàn ở f14–f20 → không đoán mò vạch đường]`

---

## 3. Năm quy tắc Video Tracking (đã hiệu chỉnh theo v1)

1. **Giữ ID xuyên suốt (`QCV-21`):** 1 vật thể = 1 Track ID qua toàn bộ 20 frame; không gộp 2 vật thể vào 1 ID. `[Gắn CR-XX nếu sửa]`
2. **Che khuất bởi xe máy/ô tô (`QCV-24`):** Giữ ID + `occluded = true` khi khuất **≤ `[X]` frame**; vượt ngưỡng hoặc không chắc chắn thì ngắt `outside = true` và mở track mới. `[Gắn CR-XX nếu sửa]`
3. **Mở track mới (`QCV-24`):** Tại frame đầu tiên vật đạt kích thước tối thiểu **`[W×H]` px**. `[Gắn CR-XX nếu sửa]`
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay khi rời khung. `[Gắn CR-XX nếu sửa]`
5. **Thuộc tính & Độ mượt (`QCV-22`, `QCV-23`):** Không flicker; độ lệch vạch ≤ **5 px**; không giật **> 10 px** giữa 2 frame liền kề. `[Gắn CR-XX nếu sửa]`

---

## 4. Quy tắc mới bổ sung đã qua kiểm duyệt (`Approve`)

| Mã CR | Mã Registry (nếu có) | Lớp áp dụng | Quy tắc cụ thể, kiểm tra được trong v1 | Ảnh hưởng Round 2 (`c01, c02`) |
|---|---|---|---|---|
| `[CR-TeamX-01]` | `[EC-XXX]` | `[VD: lane]` | `[Viết nguyên văn quy tắc được Coach duyệt]` | `[VD: Sửa 3 track trên c01, c02]` |
| `[CR-TeamX-02]` | `[EC-XXX]` | `[VD: traffic_light]` | `[Viết nguyên văn quy tắc được Coach duyệt]` | `[VD: Sửa 2 track trên c01]` |
| `[Từ Registry lớp]` | `[EC-YYY]` | `[Lớp]` | `[Quy tắc chung của lớp áp dụng được cho cảnh nhóm]` | `[Số track sửa]` |

---

## 5. Ca còn chờ quyết định Coach (liên kết quy tắc `Hold`)

* `[Ghi "Không còn ca chờ duyệt" nếu mọi CR đã chốt; nếu còn CR ở trạng thái Need info chưa kịp duyệt lại, ghi rõ mã CR để bắt buộc chọn quyết định Hold ở Task 6.]`

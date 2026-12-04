# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v1

**Nhóm:** `Nhóm 5 (AI20K K5)` · **Phiên bản:** `v1` (cập nhật từ `v0`) · **Ngày:** `2026-12-04` · **Cơ sở:** Road v2.0 + Edge Case Registry lớp  
**Dữ liệu áp dụng:** 10 clip Việt Nam × 20 frame (`c01, c02` overlap; `c03..c10` riêng) = **200 frame**  
**Chuyển giao R1→R2:** Phan Lê Hoàng Phúc (`2A202603180`) → Trịnh Đức Mạnh (`2A202603167`) · **Reviewer R2:** Nguyễn Huy Vượng (`2A202603133`)

> **NGUYÊN TẮC CẬP NHẬT v1:** Chỉ đưa vào bản v1 những quy tắc đã có **Form CR được Coach duyệt (`Approve`)**, các mục từ **Edge Case Registry chung**, và phần bổ sung **vùng không gán** cho dữ liệu lỗi Loại D (đối chiếu `changelog.md`). Tuyệt đối không sửa miệng.

---

## 1. Năm lớp cốt lõi (chốt từ Road v2.0)

*Cấm gán xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp.*

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc | Ghi chú cập nhật ở v1 |
|---:|---|---|---|---|
| 1 | `drivable` | Polygon | `occluded` | `[Giữ nguyên từ v0 / Cập nhật theo CR-XX sau Task 5]` |
| 2 | `lane` | Polyline | `style`, `color`, `occluded` | `[Cập nhật ngưỡng nối track / vạch mờ theo CR-XX sau Task 5]` |
| 3 | `traffic_light` | Box | `color`, `occluded` | `[Chốt quy tắc đèn đếm ngược theo CR-XX sau Task 5]` |
| 4 | `traffic_sign` | Box | `group`, `occluded` | `[Chốt quy tắc biển phụ / nhóm biển theo CR-XX sau Task 5]` |
| 5 | `crosswalk` | Polygon | `occluded` | `[Chốt quy tắc nối vùng khi bị người/xe che theo CR-XX sau Task 5]` |

---

## 2. Vùng không gán (đã bổ sung từ lỗi dữ liệu Loại D ở Task 5)

* **Giữ nguyên từ v0:** Thanh HUD ngày/giờ, tốc độ, tọa độ GPS và logo 70mai đáy `c05` (`y ≥ 672 px`); giọt nước mưa/bụi trên kính `c05`; gương xe máy & watermark góc đáy `c09`; mép tay lái/mũ góc `c08`.
* **Bổ sung thêm nếu phát hiện ở Task 5 (Loại D — đã ghi `sources.csv`):** `[Điền bổ sung sau Triage Task 5 hoặc ghi "Không phát sinh vùng mới ngoài c05, c08, c09"]`

---

## 3. Năm quy tắc Video Tracking (đã hiệu chỉnh theo v1)

1. **Giữ ID xuyên suốt (`QCV-21`):** 1 vật thể = 1 Track ID qua toàn bộ 20 frame; không gộp 2 vật thể vào 1 ID. `[Gắn CR-XX nếu sửa]`
2. **Che khuất bởi xe máy/ô tô (`QCV-24`):** Giữ ID + `occluded = true` khi khuất **≤ 4 frame (0,8 s)**; vượt ngưỡng hoặc không chắc chắn thì ngắt `outside = true` và mở track mới. `[Gắn CR-XX nếu sửa]`
3. **Mở track mới (`QCV-24`):** Tại frame đầu tiên vật đạt kích thước tối thiểu **`12×12 px`** (box) / **`20 px`** (polyline). `[Gắn CR-XX nếu sửa]`
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay khi rời khung. `[Gắn CR-XX nếu sửa]`
5. **Thuộc tính & Độ mượt (`QCV-22`, `QCV-23`):** Không flicker; độ lệch vạch ≤ **5 px**; không giật **> 10 px** giữa 2 frame liền kề. `[Gắn CR-XX nếu sửa]`

---

## 4. Quy tắc mới bổ sung đã qua kiểm duyệt (`Approve`) — *Điền sau Task 5*

| Mã CR | Mã Registry (nếu có) | Lớp áp dụng | Quy tắc cụ thể, kiểm tra được trong v1 | Ảnh hưởng Round 2 (`c01, c02`) |
|---|---|---|---|---|
| `[CR-Team5-01]` | `[EC-XXX]` | `[lane]` | `[Điền nguyên văn quy tắc được Coach Approve ở Task 5]` | `[Sửa ... track trên c01, c02]` |
| `[CR-Team5-02]` | `[EC-XXX]` | `[traffic_light]` | `[Điền nguyên văn quy tắc được Coach Approve ở Task 5]` | `[Sửa ... track trên c01]` |
| `[Từ Registry lớp]` | `[EC-YYY]` | `[Lớp]` | `[Quy tắc chung của lớp áp dụng được cho cảnh nhóm]` | `[Số track sửa]` |

---

## 5. Ca còn chờ quyết định Coach (liên kết quy tắc `Hold`)

* `[Điền sau khi Coach chấm xong Task 5: ghi "Không còn ca chờ duyệt" nếu mọi CR đã chốt; nếu còn CR ở trạng thái Need info chưa kịp duyệt lại, ghi rõ mã CR để bắt buộc chọn Hold ở Task 6.]`

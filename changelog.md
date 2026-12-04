# NHẬT KÝ THAY ĐỔI GUIDELINE (`changelog.md`: v0 → v1)

**Nhóm:** `Nhóm 5 (AI20K K5)` · **Ngày:** `2026-12-04`  
**Phụ trách cập nhật:** Phan Lê Hoàng Phúc (`2A202603180`, R1) → Trịnh Đức Mạnh (`2A202603167`, R2)

> **Quy tắc chấm điểm (10đ Guideline + chống trừ −5đ):**
> 1. **Mọi dòng thay đổi quy tắc gán nhãn** từ `v0` sang `v1` bắt buộc phải ghi rõ **mã form (`cr_id`)** đã nộp qua Google Form của lớp.
> 2. **Phân loại 4 nhóm A–D:** Chỉ **Loại B** (quy tắc chưa rõ) và **Loại C** (hình quá mờ/khó) mới gửi Form CR để sửa guideline. **Loại D** (lỗi dữ liệu: chữ in, chói nắng, kính bẩn, frame trùng) ghi vào cột `note` của `sources.csv` và thêm vào mục *Vùng không gán*; **không thay clip sau 10:05**.

---

## 1. Bảng nhật ký thay đổi từ v0 sang v1

| Phiên bản | Mã Form `cr_id` *(bắt buộc)* | Mã Registry | Trạng thái Coach | Quy tắc cũ (v0) | Quy tắc mới (v1) / Hành động | Ảnh hưởng dữ liệu đã gán (lớp, số track sửa ở `c01, c02`) | Người cập nhật |
|---|---|---|---|---|---|---|---|
| `v0 → v1` | `[CR-Team5-01]` *(điền Task 5)* | `[EC-XXX]` | `[Approve / Need info / Reject]` | `Tạm giữ ID lane nếu khuất ≤ 4 frame` | `[Điền nguyên văn quy tắc sau Coach duyệt]` | `[Điền số track sửa trên c01, c02]` | Phan Lê Hoàng Phúc |
| `v0 → v1` | `[CR-Team5-02]` *(điền Task 5)* | `[EC-XXX]` | `[Approve / Need info / Reject]` | `Tạm chỉ vẽ đoạn thấy chân road_curb khi xe máy đỗ che` | `[Điền nguyên văn quy tắc sau Coach duyệt]` | `[Điền số track sửa trên c02]` | Phan Lê Hoàng Phúc |
| `v0 → v1` | `[CR-Team5-03]` *(điền Task 5)* | `—` | `[Approve / Need info / Reject]` | `Tạm nối 1 polyline stop_line + occluded khi bị che giữa` | `[Điền quy tắc chốt hoặc giữ nguyên v0]` | `[Điền số track trên c01]` | Trịnh Đức Mạnh |
| `v0 → v1` | `Loại D (không qua CR)` | `—` | `Ghi nhận dữ liệu` | `Đã cảnh báo sơ bộ ở Task 0` | `Khóa vùng không gán dải HUD đáy y ≥ 670 px & giọt nước kính clip c05 + ghi sources.csv` | `0 track lỗi trên c01, c02; áp dụng toàn bộ clip c05 (20 frame)` | Trịnh Đức Mạnh |

---

## 2. Tổng hợp số liệu (điền sau Task 5 cho Slide 4 & `decision.md`)

* **Tổng số Edge Cases ghi nhận (`edge_cases.csv`):** `[N ≥ 5]` ca (Loại A: `[a]`, Loại B: `[b]`, Loại C: `[c]`, Loại D: `[d ≥ 1]`)
* **Tổng số Form CR đã gửi:** `[M ≥ 3]` form (`[CR-Team5-01]`, `[CR-Team5-02]`, `[CR-Team5-03]`)
* **Kết quả Coach duyệt:** Approve: `[k ≥ 1]` · Need info: `[m]` · Reject: `[r]`
* **Tổng số track sửa ở Round 2 trên 2 overlap clip (`c01, c02`):** `[T]` track

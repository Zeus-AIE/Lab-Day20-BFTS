# NHẬT KÝ THAY ĐỔI GUIDELINE (`changelog.md`: v0 → v1)

**Nhóm:** `[Tên nhóm]` · **Ngày:** `[YYYY-MM-DD]`  
**Phụ trách cập nhật:** Phan Lê Hoàng Phúc (`2A202603180`, R1) → Trịnh Đức Mạnh (`2A202603167`, R2)

> **Quy tắc chấm điểm (10đ Guideline + chống trừ −5đ):**
> 1. **Mọi dòng thay đổi quy tắc gán nhãn** từ `v0` sang `v1` bắt buộc phải ghi rõ **mã form (`cr_id`)** đã nộp qua Google Form của lớp.
> 2. **Phân loại 4 nhóm A–D:** Chỉ **Loại B** (quy tắc chưa rõ) và **Loại C** (hình quá mờ/khó) mới gửi Form CR để sửa guideline. **Loại D** (lỗi dữ liệu: chữ in, chói nắng, kính bẩn, frame trùng) ghi vào cột `note` của `sources.csv` và thêm vào mục *Vùng không gán*; **không thay clip sau 10:05**.

---

## 1. Bảng nhật ký thay đổi từ v0 sang v1

| Phiên bản | Mã Form `cr_id` *(bắt buộc)* | Mã Registry | Trạng thái Coach | Quy tắc cũ (v0) | Quy tắc mới (v1) / Hành động | Ảnh hưởng dữ liệu đã gán (lớp, số track sửa ở `c01, c02`) | Người cập nhật |
|---|---|---|---|---|---|---|---|
| `v0 → v1` | `[CR-TeamX-01]` | `[EC-001]` | `[Approve]` | `[Ghi quy tắc cũ ở v0]` | `[Ghi nguyên văn quy tắc được Coach duyệt]` | `[VD: lớp lane, sửa 3 track trên c01, c02]` | Phan Lê Hoàng Phúc |
| `v0 → v1` | `[CR-TeamX-02]` | `[EC-002]` | `[Approve]` | `[Quy tắc cũ]` | `[Quy tắc mới được duyệt]` | `[VD: lớp traffic_light, sửa 2 track trên c01]` | Phan Lê Hoàng Phúc |
| `v0 → v1` | `[CR-TeamX-03]` | `—` | `[Reject / Need info]` | `[Quy tắc cũ]` | `[Giữ nguyên theo v0; ghi lý do Coach nhận xét]` | `0 track` | Trịnh Đức Mạnh |
| `v0 → v1` | `Loại D (không qua CR)` | `—` | `Ghi nhận dữ liệu` | `[Chưa liệt kê nhiễu ở c02]` | `Thêm vào Vùng không gán & cột note của sources.csv` | `[VD: 1 vùng chói nắng ở c02 f14–f20]` | Trịnh Đức Mạnh |

---

## 2. Tổng hợp số liệu (dùng cho Slide 4 & `decision.md`)

* **Tổng số Edge Cases ghi nhận (`edge_cases.csv`):** `[N ≥ 5]` ca (Loại A: `[a]`, Loại B: `[b]`, Loại C: `[c]`, Loại D: `[d]`)
* **Tổng số Form CR đã gửi:** `[M ≥ 3]` form (`[CR-TeamX-01]`, `[CR-TeamX-02]`, `[CR-TeamX-03]`)
* **Kết quả Coach duyệt:** Approve: `[k ≥ 1]` · Need info: `[m]` · Reject: `[r]`
* **Tổng số track sửa ở Round 2 trên 2 overlap clip (`c01, c02`):** `[T]` track

# NHẬT KÝ THAY ĐỔI GUIDELINE (`changelog.md`: v0 → v1)

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Ngày:** `2026-12-04`  
**Phụ trách cập nhật:** Phan Lê Hoàng Phúc (`2A202603180`, R1) → Trịnh Đức Mạnh (`2A202603167`, R2)

> **Quy tắc kiểm soát thay đổi nội bộ:**
> 1. **Mọi dòng thay đổi quy tắc gán nhãn** từ `v0` sang `v1` đều ghi rõ **mã đề xuất (`cr_id`)** trong `cr_forms_draft.md` để cả 5 thành viên đối chiếu thống nhất.
> 2. **Phân loại 4 nhóm A–D:** Chỉ **Loại B** (quy tắc chưa rõ) và **Loại C** (hình quá mờ/khó) mới lập phiếu CR sửa guideline. **Loại D** (lỗi dữ liệu: chữ in, chói nắng, kính bẩn, frame trùng) ghi vào cột `note` của `sources.csv` và thêm vào mục *Vùng không gán*.

---

## 1. Bảng nhật ký thay đổi từ v0 sang v1

| Phiên bản | Mã CR `cr_id` | Mã ca | Trạng thái chốt nhóm | Quy tắc cũ (v0) | Quy tắc mới (v1) / Hành động | Ảnh hưởng dữ liệu đã gán (lớp, số track sửa ở `c01, c02`) | Người cập nhật |
|---|---|---|---|---|---|---|---|
| `v0 → v1` | `CR-BFTS-01` | `EC-01` | `[Approve / Cần bổ sung / Huỷ]` | `Tạm giữ ID lane nếu khuất ≤ 4 frame` | `[Điền nguyên văn quy tắc nhóm đã chốt]` | `[Điền số track sửa trên c01, c02]` | Phan Lê Hoàng Phúc |
| `v0 → v1` | `CR-BFTS-02` | `EC-02` | `[Approve / Cần bổ sung / Huỷ]` | `Tạm chỉ vẽ đoạn thấy chân road_curb khi xe máy đỗ che` | `[Điền nguyên văn quy tắc nhóm đã chốt]` | `[Điền số track sửa trên c02]` | Phan Lê Hoàng Phúc |
| `v0 → v1` | `CR-BFTS-03` | `EC-03` | `[Approve / Cần bổ sung / Huỷ]` | `Tạm nối 1 polyline stop_line + occluded khi bị che giữa` | `[Điền quy tắc chốt hoặc giữ nguyên v0]` | `[Điền số track trên c01]` | Trịnh Đức Mạnh |
| `v0 → v1` | `Loại D (không qua CR)` | `EC-05` | `Ghi nhận dữ liệu` | `Đã thay toàn bộ 6 clip lỗi góc cong/gương/che xe bằng video 4K góc thẳng` | `Ghi chú vùng lóa đèn pha & ám màu đèn vàng ban đêm ở c09 (giữ đúng color=white cho vạch trắng & sửa stop_line f014) cùng bóng râm sâu dưới cầu vượt c06` | `0 track lỗi trên c01, c02; áp dụng cho c06, c09` | Trịnh Đức Mạnh |

---

## 2. Tổng hợp số liệu (dùng đối chiếu trong `decision.md`)

* **Tổng số Edge Cases ghi nhận (`edge_cases.csv`):** `[N ≥ 5]` ca (Loại A: `[a]`, Loại B: `[b]`, Loại C: `[c]`, Loại D: `[d ≥ 1]`)
* **Tổng số phiếu CR đã lập (`cr_forms_draft.md`):** `[M ≥ 3]` phiếu (`CR-BFTS-01`, `CR-BFTS-02`, `CR-BFTS-03`)
* **Kết quả chốt nội bộ nhóm:** Approve: `[k ≥ 1]` · Cần bổ sung: `[m]` · Huỷ: `[r]`
* **Tổng số track sửa ở Round 2 trên 2 overlap clip (`c01, c02`):** `[T]` track

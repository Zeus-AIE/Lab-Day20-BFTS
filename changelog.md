# NHẬT KÝ THAY ĐỔI GUIDELINE (`changelog.md`: v0 → v1)

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Ngày:** `2026-12-05`  
**Phụ trách cập nhật:** Phan Lê Hoàng Phúc (`2A202603180`, R1) → Trịnh Đức Mạnh (`2A202603167`, R2)

> **Quy tắc kiểm soát thay đổi nội bộ:**
> 1. **Mọi dòng thay đổi quy tắc gán nhãn** từ `v0` sang `v1` đều gắn rõ **mã phiếu đề xuất (`cr_id`)** trong `cr_forms_draft.md` để đối chiếu kiểm định (không sửa miệng thiếu form).
> 2. **Phân loại 4 nhóm A–D:** Loại B & C lập phiếu CR (`CR-BFTS-01..03`); Loại A sửa nội bộ (`EC-06`); Loại D ghi vào `sources.csv` và *Vùng không gán* (`EC-05`).

---

## 1. Bảng nhật ký thay đổi từ v0 sang v1

| Phiên bản | Mã CR `cr_id` | Mã ca | Trạng thái chốt nhóm | Quy tắc cũ (v0) | Quy tắc mới (v1) / Hành động | Ảnh hưởng dữ liệu đã gán (`c01, c02` & clip riêng) | Người cập nhật |
|---|---|---|---|---|---|---|---|
| `v0 → v1` | `CR-BFTS-01` | `EC-01, EC-04` | **`Approve`** | `Giữ ID lane nếu khuất ≤ 4 frame; tạm bỏ lane quá mờ ở c02` | `Mở ngưỡng giữ ID lane ≤ 5 frame thẳng hàng (≤ 8 px); c02 vẽ drivable sát 2 bó vỉa & gán 1 track tim vàng dashed/yellow nếu rõ ≥ 5 frame` | Sửa `drivable` & `lane` trên cả `c01, c02` (3 bản R2: Hòa, Phúc, Phách); chuẩn hóa `c05, c06, c09` | Lã Thái Hòa & Trịnh Đức Mạnh |
| `v0 → v1` | `CR-BFTS-02` | `EC-02` | **`Approve`** | `Tạm chỉ vẽ đoạn thấy chân bó vỉa road_curb, tránh nối qua xe đỗ` | `Xóa mẩu ≤ 2 frame; gộp mỗi bên lề về 1 Track ID liên tục; nối thẳng + occluded=true nếu xe đỗ che ≤ 30% và lộ rõ 2 đầu` | Gộp 11 mảnh pre-label (`4` ở `c01`, `7` ở `c02`) còn `2–3` track/clip; khôi phục 2 bó vỉa cầu `c04` | Phan Lê Hoàng Phúc & Trịnh Đức Mạnh |
| `v0 → v1` | `CR-BFTS-03` | `EC-03` | **`Approve`** | `Nối 1 polyline stop_line xuyên suốt khi bị xe chắn giữa` | `Chỉ bật occluded=true tại đúng các frame có xe/người đè trực tiếp lên stop_line (liên tục ≥ 2f); vạch thông thoáng để false` | Đồng bộ 20 frame `stop_line` trên `c01` (`Kappa 0,333 → > 0,85`) và `c03, c06, c09` | Trịnh Đức Mạnh |
| `v0 → v1` | `Loại D (không qua CR)` | `EC-05` | `Ghi nhận dữ liệu` | `Đã lọc 6 clip góc cong/HUD/gương bằng video 4K góc thẳng` | `Khóa quy tắc ánh đèn cao áp vàng ban đêm c09 giữ color=white cho vạch trắng & bổ sung stop_line f12–f17; không đoán mù vùng chói/bóng tối cầu vượt c06` | `0` track lỗi trên `c01, c02`; cập nhật vùng không gán cho `c06, c09` | Trịnh Đức Mạnh |
| `v0 → v1` | `Loại A (không qua CR)` | `EC-06` | `Sửa nội bộ` | `Nhắc chung thuộc tính style/color không nhầm màu sơn` | `Nhắc Phách sửa lại T01 lane ở c01 R2 từ color=yellow về đúng color=white` | `1` track `lane` trong `bfts_c01_phach_v1.xml` | Nguyễn Thế Phách |

---

## 2. Tổng hợp số liệu (đối chiếu khớp với `decision.md`)

* **Tổng số Edge Cases ghi nhận (`edge_cases.csv`):** **`6`** ca (Loại A: `1`, Loại B: `3`, Loại C: `1`, Loại D: `1`)
* **Tổng số phiếu CR đã lập (`cr_forms_draft.md`):** **`3`** phiếu (`CR-BFTS-01`, `CR-BFTS-02`, `CR-BFTS-03`)
* **Kết quả chốt nội bộ nhóm:** Approve: **`3`** · Cần bổ sung: **`0`** · Huỷ: **`0`**
* **Tổng số track được chuẩn hóa/hợp nhất ở Round 2 trên 2 overlap clip (`c01, c02`):** **`21` track gốc từ v0** (`c01`: 11, `c02`: 10) được gộp & chuẩn hóa về **`11` track chuẩn trên `team-gold`** (sẽ xác nhận lại số liệu thực sau Step 6).

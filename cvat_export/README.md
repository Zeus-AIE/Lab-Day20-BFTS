# Quy ước xuất file CVAT (`cvat_export/`)

> **Định dạng bắt buộc:** **CVAT for video 1.1** (`.xml`).  
> Khi xuất trên CVAT: chọn **Export task dataset** → Export format: **`CVAT for video 1.1`** → lấy file `annotations.xml` và đặt tên theo chuẩn `nhom_clip_nguoigan.xml` dưới đây (thay `teamX` bằng tên nhóm thực tế, VD: `team5`).

---

## 1. File cho 2 Overlap Clip (`c01`, `c02` — mỗi clip 20 frame, tổng 40 frame)

*Lưu ý tạo task CVAT (Task 0):* Với `c01` và `c02`, tạo **mỗi người gán nhãn một task riêng** trên CVAT để gán độc lập (không nhìn bài nhau).

### Round 1 — Gán độc lập theo `guideline_v0` (đo IAA v0 ở Task 4)
* **Clip `c01`:** `teamX_c01_vuong_v0.xml` · `teamX_c01_manh_v0.xml` · `teamX_c01_phach_v0.xml`
* **Clip `c02`:** `teamX_c02_vuong_v0.xml` · `teamX_c02_manh_v0.xml` · `teamX_c02_phach_v0.xml`

### Round 2 — Đổi vai sửa theo `guideline_v1` & Team-Gold (Task 6)
* **Clip `c01`:** `teamX_c01_hoa_v1.xml` · `teamX_c01_phuc_v1.xml` · `teamX_c01_phach_v1.xml` + `teamX_c01_gold.xml` *(Vượng chốt)*
* **Clip `c02`:** `teamX_c02_hoa_v1.xml` · `teamX_c02_phuc_v1.xml` · `teamX_c02_phach_v1.xml` + `teamX_c02_gold.xml` *(Vượng chốt)*

---

## 2. File cho 8 Clip riêng (`c03` → `c10` — tổng 160 frame)

| Clip | Người phụ trách Round 1 | Tên file export chuẩn | Ghi chú nếu trễ > 5′ ở Task 3 (cắt sau 10:58) |
|---|---|---|---|
| `c03` | Nguyễn Huy Vượng (`2A202603133`) | `teamX_c03_vuong.xml` | Ưu tiên xong (cùng clip test pre-label Task 2) |
| `c04` | Nguyễn Huy Vượng (`2A202603133`) | `teamX_c04_vuong.xml` | Có thể bớt nếu trễ > 5′ |
| `c05` | Trịnh Đức Mạnh (`2A202603167`) | `teamX_c05_manh.xml` | Ưu tiên xong |
| `c06` | Trịnh Đức Mạnh (`2A202603167`) | `teamX_c06_manh.xml` | Có thể bớt nếu trễ > 5′ |
| `c07` | Nguyễn Thế Phách (`2A202603045`) | `teamX_c07_phach.xml` | Ưu tiên xong |
| `c08` | Nguyễn Thế Phách (`2A202603045`) | `teamX_c08_phach.xml` | Có thể bớt nếu trễ > 5′ |
| `c09` | Lã Thái Hòa (`2A202603069`) | `teamX_c09_hoa.xml` | Clip riêng do Reviewer phụ trách (1 clip) |
| `c10` | Phan Lê Hoàng Phúc (`2A202603180`) | `teamX_c10_phuc.xml` | Clip riêng do Guideline Owner phụ trách (1 clip) |

*(Nếu lưu file pre-label gốc ở Task 2 trên clip `c03` để chạy `prelabel_acceptance`: lưu tên `teamX_c03_prelabel.xml`.)*

---

## 3. Checklist kiểm lỗi XML (Nguyễn Thế Phách kiểm bằng `check_tracks`)
- [ ] Mọi file đều là **CVAT for video 1.1** (chứa thẻ `<track>`, không xuất nhầm sang *CVAT for images 1.1*).
- [ ] Không lọt đối tượng cấm gán (`car`, `motorbike`, `person`, `bus`, `truck`, `bicycle`) từ pre-label.
- [ ] Không chứa file video `.mp4` gốc trong thư mục nộp.

# Quy ước xuất & nhập file CVAT (`cvat_export/`)

> **Định dạng bắt buộc:** **CVAT for video 1.1** (`.xml`).  
> Khi xuất trên CVAT: chọn **Export task dataset** → Export format: **`CVAT for video 1.1`** → lấy file `annotations.xml` và đặt tên theo chuẩn `team5_clip_nguoigan.xml` dưới đây.

---

## 0. File Pre-label sẵn sàng Import (`cvat_export/prelabel/`)

Nhóm đã chạy sẵn pipeline **Ensemble 4 mô hình chuyên dụng trên GPU** (`YOLO26x + YOLOP BDD100K + Meta SAM 3 + Mask2Former Swin-Large Mapillary Vistas Panoptic`) cho toàn bộ 10 clip (`c01..c10`) và xuất chuẩn **CVAT for video 1.1**:
* Thư mục: `cvat_export/prelabel/team5_c01_prelabel.xml` → `team5_c10_prelabel.xml` (tổng **136 track**, đủ đúng **4 lớp chọn**: `drivable`, `lane`, `road_curb`, `stop_line`; **đã lọc bỏ xe/người**, chỉ dùng để bật `occluded`).
* **Cách import vào CVAT:** Vào Task trên CVAT → **Actions → Upload annotations → CVAT 1.1** → chọn đúng file `team5_cXX_prelabel.xml`.
* *(Với 2 overlap clip `c01`, `c02`: import `team5_c01_prelabel.xml` và `team5_c02_prelabel.xml` làm nền khởi điểm giống nhau cho cả 3 task riêng của Vượng, Mạnh, Phách, sau đó mỗi người tự sửa độc lập và không nhìn bài nhau.)*

---

## 1. File xuất cho 2 Overlap Clip (`c01`, `c02` — tổng 40 frame)

### Round 1 — Gán độc lập theo `guideline_v0` (đo IAA v0 ở Task 4)
* **Clip `c01`:** `team5_c01_vuong_v0.xml` · `team5_c01_manh_v0.xml` · `team5_c01_phach_v0.xml`
* **Clip `c02`:** `team5_c02_vuong_v0.xml` · `team5_c02_manh_v0.xml` · `team5_c02_phach_v0.xml`

### Round 2 — Đổi vai sửa theo `guideline_v1` & Team-Gold (Task 6)
* **Clip `c01`:** `team5_c01_hoa_v1.xml` · `team5_c01_phuc_v1.xml` · `team5_c01_phach_v1.xml` + `team5_c01_gold.xml` *(Vượng chốt)*
* **Clip `c02`:** `team5_c02_hoa_v1.xml` · `team5_c02_phuc_v1.xml` · `team5_c02_phach_v1.xml` + `team5_c02_gold.xml` *(Vượng chốt)*

---

## 2. File xuất cho 8 Clip riêng (`c03` → `c10` — tổng 160 frame)

| Clip | Người phụ trách Round 1 | Tên file export chuẩn | Ghi chú nếu trễ > 5′ ở Task 3 (cắt sau 10:58) |
|---|---|---|---|
| `c03` | Nguyễn Huy Vượng (`2A202603133`) | `team5_c03_vuong.xml` | Ưu tiên xong (cùng clip test pre-label Task 2) |
| `c04` | Nguyễn Huy Vượng (`2A202603133`) | `team5_c04_vuong.xml` | Có thể bớt nếu trễ > 5′ |
| `c05` | Trịnh Đức Mạnh (`2A202603167`) | `team5_c05_manh.xml` | Ưu tiên xong (lưu ý vùng không gán HUD 70mai) |
| `c06` | Trịnh Đức Mạnh (`2A202603167`) | `team5_c06_manh.xml` | Có thể bớt nếu trễ > 5′ |
| `c07` | Nguyễn Thế Phách (`2A202603045`) | `team5_c07_phach.xml` | Ưu tiên xong |
| `c08` | Nguyễn Thế Phách (`2A202603045`) | `team5_c08_phach.xml` | Có thể bớt nếu trễ > 5′ |
| `c09` | Lã Thái Hòa (`2A202603069`) | `team5_c09_hoa.xml` | Clip riêng ban đêm do Reviewer phụ trách |
| `c10` | Phan Lê Hoàng Phúc (`2A202603180`) | `team5_c10_phuc.xml` | Clip riêng do Guideline Owner phụ trách |

*(Bản gốc Task 2 để chạy `prelabel_acceptance` nằm tại `cvat_export/prelabel/team5_c03_prelabel.xml`.)*

---

## 3. Checklist kiểm lỗi XML (Nguyễn Thế Phách kiểm bằng `check_tracks`)
- [ ] Mọi file đều là **CVAT for video 1.1** (chứa thẻ `<track>`, không xuất nhầm sang *CVAT for images 1.1*).
- [ ] Không lọt đối tượng cấm gán (`car`, `motorbike`, `person`, `bus`, `truck`, `bicycle`).
- [ ] Không chứa file video `.mp4` gốc trong thư mục nộp.

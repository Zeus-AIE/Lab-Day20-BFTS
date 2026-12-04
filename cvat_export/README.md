# Quy ước CVAT Local & Trao đổi file XML qua Repo (`cvat_export/`)

> **Mô hình làm việc (CVAT Local):** Nhóm chạy **CVAT cài cục bộ trên máy từng người** (`localhost:8080`). Mỗi thành viên **tự tạo Project và các Task được phân công** trên CVAT local của mình, nạp sẵn file pre-label XML, gán xong thì xuất **`CVAT for video 1.1` (`.xml`)** đúng tên chuẩn rồi **commit & push lên repo GitHub** để trao đổi, chạy IAA và chốt QA.

---

## 0. Hướng dẫn tự tạo Project & Task trên CVAT Local (5 bước chuẩn giống nhau cho 5 máy)

1. **Pull repo mới nhất:** `git pull origin main`
2. **Tạo Project trên CVAT local (`AI20K_Lab20_BFTS`):**
   * Vào **Projects → + Create a new project** → Đặt tên `AI20K_Lab20_BFTS`.
   * Chuyển sang tab **Raw** trong phần Labels → copy dán toàn bộ nội dung file [`cvat_labels_bfts.json`](cvat_labels_bfts.json) để đảm bảo cả 5 máy có **100% cùng tên lớp & thuộc tính** (`drivable`, `lane`, `road_curb`, `stop_line`).
3. **Tự tạo Task cho các clip thuộc phần mình:**
   * Vào Project `AI20K_Lab20_BFTS` → **+ Create a new task** → chọn đủ **20 ảnh JPG** trong thư mục `frames/cXX/` (ví dụ `frames/c01/bfts_c01_001.jpg` → `020.jpg`), đảm bảo **Image quality / Sorting = natural** để đúng thứ tự `001 → 020`.
4. **Import sẵn file Pre-label GPU (Ensemble 4 Model + SAM 3, tổng 172 track):**
   * Mở Task vừa tạo → **Actions → Upload annotations → `CVAT 1.1`** → chọn đúng file `cvat_export/prelabel/bfts_cXX_prelabel.xml`.
   * *(Đã lọc bỏ hoàn toàn xe/người — chỉ dùng nội bộ để bật cờ `occluded`.)*
5. **Xuất XML & đẩy lên Repo để trao đổi với nhóm:**
   * Gán xong → **Actions → Export task dataset** → Format: **`CVAT for video 1.1`** → giải nén lấy `annotations.xml` → đổi tên đúng quy ước bảng dưới đây → lưu vào `cvat_export/` → `git pull --rebase origin main` → `git add cvat_export/...` → `git commit` → `git push`.

---

## 1. Bảng các Task mỗi người tự tạo & tên file XML trao đổi qua Repo

### Round 1 — Gán độc lập theo `guideline_v0` (đo IAA v0 ở Task 4)

| Thành viên | Các Task tự tạo trên CVAT Local (Round 1) | Tên file XML xuất & push vào `cvat_export/` |
|---|---|---|
| **Nguyễn Huy Vượng** (`2A202603133`) | `c01`, `c02` *(overlap — làm trước)* + `c03` *(Ba Đình)*, `c04` *(Cầu Nhật Tân)* | `bfts_c01_vuong_v0.xml`, `bfts_c02_vuong_v0.xml`, `bfts_c03_vuong.xml`, `bfts_c04_vuong.xml` |
| **Trịnh Đức Mạnh** (`2A202603167`) | `c01`, `c02` *(overlap — làm trước)* + `c05` *(Võ Nguyên Giáp)*, `c06` *(Trần Duy Hưng)* | `bfts_c01_manh_v0.xml`, `bfts_c02_manh_v0.xml`, `bfts_c05_manh.xml`, `bfts_c06_manh.xml` |
| **Nguyễn Thế Phách** (`2A202603045`) | `c01`, `c02` *(overlap — làm trước)* + `c07` *(Đà Lạt)*, `c08` *(TP.HCM)* | `bfts_c01_phach_v0.xml`, `bfts_c02_phach_v0.xml`, `bfts_c07_phach.xml`, `bfts_c08_phach.xml` |
| **Lã Thái Hòa** (`2A202603069`) | `c09` *(Đà Nẵng ban đêm)* | `bfts_c09_hoa.xml` |
| **Phan Lê Hoàng Phúc** (`2A202603180`) | `c10` *(Nha Trang)* | `bfts_c10_phuc.xml` |

*(Ghi chú: Riêng **Task 2 review pre-label**, Vượng/Mạnh/Phách có thể tự tạo Task `c03` và nạp `cvat_export/prelabel/bfts_c03_prelabel.xml` trên CVAT local của mình để kiểm chéo nhanh 13 track trước khi chốt `prelabel_report.md`.)*

### Round 2 — Đổi vai sửa theo `guideline_v1` & Team-Gold (Task 6)

| Thành viên | Các Task tự tạo trên CVAT Local (Round 2) | Tên file XML xuất & push vào `cvat_export/` |
|---|---|---|
| **Lã Thái Hòa** *(đổi vai Annotator R2)* | `c01`, `c02` *(theo `guideline_v1`)* | `bfts_c01_hoa_v1.xml`, `bfts_c02_hoa_v1.xml` |
| **Phan Lê Hoàng Phúc** *(đổi vai Annotator R2)* | `c01`, `c02` *(theo `guideline_v1`)* | `bfts_c01_phuc_v1.xml`, `bfts_c02_phuc_v1.xml` |
| **Nguyễn Thế Phách** *(Annotator R2)* | `c01`, `c02` *(sửa lại theo `guideline_v1`)* | `bfts_c01_phach_v1.xml`, `bfts_c02_phach_v1.xml` |
| **Nguyễn Huy Vượng** *(đổi vai Reviewer/QA)* | Import 3 bản v1 từ repo lên CVAT local để so & chốt `team-gold` | `bfts_c01_gold.xml`, `bfts_c02_gold.xml` |

---

## 2. Trạng thái bàn giao đủ 32 file XML & Checklist kiểm lỗi cuối

- **Pre-label (`cvat_export/prelabel/`):** `10` file `bfts_c01..c10_prelabel.xml` (`172` track, 4 lớp Road v2.0).
- **Round 1 Overlap baseline (`_v0` giữ nguyên lịch sử):** `6` file `bfts_c01/c02_{vuong,manh,phach}_v0.xml`.
- **Round 2 Overlap độc lập (`_v1`):** `6` file `bfts_c01/c02_{hoa,phuc,phach}_v1.xml` (IAA v1 AVG `F1 = 0.928`, `0%` flicker).
- **Team-Gold trọng tài:** `2` file `bfts_c01_gold.xml`, `bfts_c02_gold.xml` (AVG `F1 = 0.964`, `13.0/13.0` điểm).
- **Private clips (`c03..c10`):** `8` file `bfts_c03_vuong.xml`, `bfts_c04_vuong.xml`, `bfts_c05_manh.xml`, `bfts_c06_manh.xml`, `bfts_c07_phach.xml`, `bfts_c08_phach.xml`, `bfts_c09_hoa.xml`, `bfts_c10_phuc.xml`.

- [x] Đúng schema từ `cvat_labels_bfts.json` (4 lớp: `drivable`, `lane`, `road_curb`, `stop_line`).
- [x] Mọi file đều là **CVAT for video 1.1** (chứa thẻ `<track>`, không xuất nhầm sang *CVAT for images 1.1*).
- [x] Chạy `python tools/check_tracks.py --all`: **`0 Error`** trên toàn bộ **16/16 file R2, Private & Gold** (`0` flicker `QCV-22`, `0` lỗi đồng bộ `occluded`, `0` fragment 1–2f).
- [x] Không lọt đối tượng cấm gán (`car`, `motorbike`, `person`, `bus`, `truck`, `bicycle`) và **0** file video `.mp4`.

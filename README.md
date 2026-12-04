# Lab Ngày 20 · Xưởng nhãn video Road/SVM — Repo Nhóm BFTS (5 thành viên)

> **Bảng tiến độ & timeline nhóm:** Mở [index.html](index.html) hoặc GitHub Pages https://zeus-aie.github.io/Lab-Day20-Team5/ để xem **tiến độ từng bước, bảng thông báo nhóm, timeline 5 người và nhiệm vụ chi tiết từng thành viên**.  
> **Phạm vi làm việc nhóm & nộp repo:** Thu thập **10 clip 4K góc thẳng Việt Nam × 20 frame = 200 frame** (`1280×720`) tối ưu làm nổi bật **4 lớp Road v2.0** (`drivable`, `lane`, `road_curb`, `stop_line`), chạy pre-label GPU (**Ensemble 4 Model + SAM 3**, 172 track), gán nhãn độc lập Round 1, đo đồng thuận IAA v0, xử lý ca khó & cập nhật `guideline_v1`, đổi vai Round 2, chấm QA mẫu ≥ 60 nhãn và chốt `decision.md` nộp trọn bộ trên repo GitHub.

---

## 1. Phân công đội hình 5 thành viên (Round 1 → Đổi vai Round 2)

| Thành viên | MSSV | Vai Round 1 | Phạm vi Clip R1 (200 frame) | Vai Round 2 | Đầu ra chính trên repo |
|---|---|---|---|---|---|
| **Lã Thái Hòa** (Trưởng nhóm) | `2A202603069` | **Reviewer / QA + Điều phối** | Kiểm nguồn/quy cách + gán `c09` (20f) + kiểm chéo | **Annotator R2** (`c01, c02` v1) | Dẫn họp Triage A–D, phiếu `CR-BFTS-01`, `bfts_c09_hoa.xml`, `bfts_c01/c02_hoa_v1.xml`, chốt repo nộp |
| **Phan Lê Hoàng Phúc** | `2A202603180` | **Guideline Owner** | Gán `c10` (20f) + quản lý Guideline & Log | **Annotator R2** (`c01, c02` v1) | `guideline_v0.md/.pdf`, `prelabel_report.md`, `iaa_report.md` (v0), `edge_cases.csv`, `CR-BFTS-02`, `bfts_c10_phuc.xml`, `c01/c02` v1 |
| **Nguyễn Huy Vượng** | `2A202603133` | **Annotator 1** | **Overlap** `c01, c02` (40f) + **Riêng** `c03, c04` (40f) = **80f** | **Reviewer / QA mới** | XML R1 (`c01..c04`), chốt `team-gold` (`bfts_c01/c02_gold.xml`), kiểm mẫu `qc2_sheet.csv` (**≥ 60 nhãn** + `QCD-25..27`) |
| **Trịnh Đức Mạnh** | `2A202603167` | **Annotator 2** | **Overlap** `c01, c02` (40f) + **Riêng** `c05, c06` (40f) = **80f** | **Guideline Owner + Data Lead mới** | Chạy GPU pre-label (Ensemble 4 model), XML R1 (`c01, c02, c05, c06`), `CR-BFTS-03`; R2 chốt `guideline_v1` + `changelog.md`, IAA v1 & `gold_compare`, `decision.md` |
| **Nguyễn Thế Phách** | `2A202603045` | **Annotator 3 + Data Lead (T0)** | Chuẩn hóa 200f & schema CVAT + **Overlap** `c01, c02` + `c07, c08` = **80f** | **Annotator R2 + XML/PDF Audit** | `sources.csv`, 200 frame `bfts_cXX_YYY.jpg`, `contact_sheet.jpg`, `cvat_labels_bfts.json`, XML R1 & R2, `check_tracks`, xuất `guideline_v1.pdf` |

---

## 2. Quy trình 6 chặng phối hợp nội bộ (Round 1 → Round 2 → Nộp Repo)

| Chặng | Nội dung chính | Lã Thái Hòa | Phan Lê Hoàng Phúc | Nguyễn Huy Vượng | Trịnh Đức Mạnh | Nguyễn Thế Phách |
|---|---|---|---|---|---|---|
| **Chặng 0 · Dữ liệu & CVAT Local** | Chuẩn hóa 200f; mỗi người tự tạo task trên CVAT local & nạp pre-label | Kiểm quy cách `QCD-25..27` & tạo task `c09` | Rà `sources.csv` & tạo task `c10` | Tự tạo task `c01..c04` & nạp XML pre-label | Rà Ensemble 4 Model (172 track) & tạo task `c01, c02, c05, c06` | Chạy `check_dataset_local.py`, kiểm schema `cvat_labels_bfts.json` & tạo task `c01, c02, c07, c08` |
| **Chặng 1 · Guideline v0 & Pilot** | Chốt 4 lớp (`drivable, lane, road_curb, stop_line`) & gán thử 3 frame | Dẫn chốt `guideline_v0.pdf` & vùng không gán | Giữ `guideline_v0.pdf` (1 trang) & cập nhật `edge_cases.csv` | Gán thử frame pilot #1 (`c01`) | Gán thử frame pilot #2 (`c05`) | Gán thử frame pilot #3 (`c02`) |
| **Chặng 2 · Đánh giá Pre-label** | Soát 13 track trên `c03` (Ba Đình), chốt báo cáo Task 2 | Chốt tiêu chí Giữ / Sửa / Xoá | Hoàn thiện `prelabel_report.md` | Review `T00, T01, T11` (`drivable, stop_line, lane`) | Review `T02–T07` (`road_curb`) | Review `T08–T10, T12` (nhiễu ngắn 1–2f) |
| **Chặng 3 · Round 1 Độc lập** | 3 annotator gán riêng `c01, c02` trước rồi làm clip riêng | Gán `c09` (đêm) + kiểm chéo clip xong sớm | Gán `c10` + chuẩn bị script `iaa_video` | Gán độc lập `c01, c02` → `c03, c04` → XML | Gán độc lập `c01, c02` → `c05, c06` → XML | Gán độc lập `c01, c02` → `c07, c08` → XML |
| **Chặng 4 · IAA v0 & Chốt v1** | Đo đồng thuận v0, Triage A–D, lập 3 phiếu `CR-BFTS` nội bộ | Đọc IAA v0, dẫn Triage A–D & soạn `CR-BFTS-01` | Chạy `iaa_video` v0, điền `iaa_report.md`, `edge_cases.csv` & `CR-BFTS-02` | Chiếu CVAT đối chiếu ca bất đồng | Cross-check số liệu & soạn `CR-BFTS-03` | Cập nhật lỗi Loại D vào `sources.csv` & kiểm lỗi XML |
| **Chặng 5 · Đổi vai R2, QA & Nộp Repo** | Đổi vai sửa `c01, c02` v1, chốt `team-gold`, QA ≥ 60 nhãn & push repo | *(Đổi vai)* Sửa `c01, c02` v1 + soát toàn repo nộp | *(Đổi vai)* Sửa `c01, c02` v1 + rà đối chiếu tài liệu | *(Đổi vai)* Chốt `team-gold` (`c01, c02`) & chấm QA ≥ 60 nhãn (`qc2_sheet.csv`) | *(Đổi vai)* Chốt `guideline_v1.md`, `changelog.md`, IAA v1, `gold_compare` & `decision.md` | *(Đổi vai)* Sửa `c01, c02` v1, chạy `check_tracks`/`check_dataset`, xuất `guideline_v1.pdf` |

---

## 3. Cấu trúc Repo nộp bài của Nhóm BFTS

```text
Lab_Day20_Team5/
├── index.html                # Trang web tiến độ, bảng thông báo & timeline 5 thành viên
├── sources.csv               # Nguồn, giấy phép & ghi chú lỗi Loại D cho 10 clip
├── sources_links.md          # Danh sách link gốc & phân bổ 4 loại cảnh
├── contact_sheet.jpg         # Ảnh ghép tổng quan 10 clip × 20 frame
├── frames/                   # 10 thư mục c01..c10 × 20 ảnh JPG (1280px, bfts_cXX_001..020.jpg) = 200 frame
├── tools/                    # 3 script (check_dataset_local.py, run_prelabel_cvat.py, export_pdfs.py)
├── guideline_v0.md / .pdf    # Guideline v0 chuẩn 1 trang A4 (4 lớp + vùng không gán + 5 luật track)
├── guideline_v1.md           # Guideline v1 → xuất thành guideline_v1.pdf sau khi chốt CR nội bộ
├── changelog.md              # Nhật ký v0 → v1 gắn đầy đủ mã CR-BFTS-XX
├── cvat_export/              # Toàn bộ file CVAT for video 1.1 (.xml) trao đổi giữa 5 máy CVAT local
│   ├── cvat_labels_bfts.json # Schema Raw JSON 4 lớp chuẩn (dán vào CVAT local để 5 máy giống hệt nhau)
│   ├── prelabel/             # 10 XML pre-label 4 lớp (YOLO26x + YOLOP + SAM 3 + Mask2Former Swin-L)
│   └── README.md             # Hướng dẫn tự tạo task CVAT local, import pre-label & push XML trao đổi qua repo
├── iaa_report.md             # Báo cáo đồng thuận v0 → v1 & so sánh team-gold
├── prelabel_report.md        # Đánh giá Ensemble 4 Model + SAM 3 trên clip c03
├── edge_cases.csv            # Log ≥ 5 ca bất đồng phân loại A–D
├── cr_forms_draft.md         # 3 phiếu đề xuất & chốt sửa guideline nội bộ (CR-BFTS-01..03)
├── qc2_sheet.csv             # Phiếu QA mẫu ≥ 60 nhãn từ clip riêng (QCV-21..24 & QCD-25..27)
├── qc_codes_reference.md     # Bảng tra nhanh mã lỗi QC & cây quyết định bàn giao
├── decision.md               # Memo quyết định 5 dòng (Release / Hold / Rework)
└── README.md                 # Tài liệu tổng quan & hướng dẫn phối hợp repo
```

> **Lưu ý kiểm trước khi push nộp repo:** Tuyệt đối **không commit thư mục `raw/` hoặc file `.mp4`**, mọi file XML xuất từ CVAT phải ở định dạng **`CVAT for video 1.1`** (có thẻ `<track>`), và chạy `python tools/check_dataset_local.py` đạt **100% PASS**.

---

## 4. Lệnh chạy nhanh

```powershell
# 1. Kiểm định đủ 200 frame (1280px, không trùng, không .mp4) & sources.csv
python tools\check_dataset_local.py

# 2. Chạy lại pre-label GPU (Ensemble 4 Model + SAM 3) cho 10 clip
python tools\run_prelabel_cvat.py --all --sam3-weights "D:\App\sam3.pt"

# 3. Xuất cả guideline_v0.pdf (1 trang) & guideline_v1.pdf sau khi chốt v1
python tools\export_pdfs.py --all
```

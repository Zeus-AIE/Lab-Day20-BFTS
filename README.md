# Lab Ngày 20 · Xưởng nhãn video Road/SVM — Playbook Nhóm BFTS (5 thành viên)

> **Bảng điều phối trực tiếp:** Mở [index.html](index.html) (hoặc GitHub Pages `https://zeus-aie.github.io/Lab-Day20-Team5/`) để xem **tiến độ thời gian thực, bảng thông báo nhóm và nhiệm vụ chi tiết 5 thành viên**.  
> **Mục tiêu:** Tự thu thập, lọc và cắt **10 video giao thông Việt Nam** thành **10 clip × 20 frame = 200 frame** (4 s @ 5 fps), đi hết quy trình gán nhãn chuyên nghiệp trong **210 phút (09:30–13:00)**, nộp đủ **8 hạng mục sản phẩm** và xung phong present đầu tiên để ăn tối đa **+10 điểm cộng**.

---

## 1. Bảng phân công đội hình 5 thành viên (Round 1 → Đổi vai Round 2)

| Thành viên | MSSV | Sở trường nổi bật | Vai Round 1 (09:30–11:50) | Phạm vi Clip R1 (200 frame) | Vai Round 2 (11:50–13:00) | Đầu ra / Trách nhiệm chính |
|---|---|---|---|---|---|---|
| **Lã Thái Hòa** (Trưởng nhóm) | `2A202603069` | `Annotation QC`, `Team Leadership`, `Project Management`, `Video Annotation` | **Reviewer / QA + Timekeeper** | Kiểm nguồn/quyền riêng tư + gán `c09` (20 frame) + kiểm chéo | **Annotator R2** (`c01, c02` v1) + **Speaker 1** | Giữ mốc **10:05** & **10:58**, dẫn Triage A–D, nộp CR #1, nói 2′ đầu Present |
| **Phan Lê Hoàng Phúc** | `2A202603180` | `Guideline Writing`, `Data Pipeline`, `Data Quality`, `Scripting / Automation` | **Guideline Owner** | `c10` (20 frame) + giữ Guideline, Sheet & Log | **Annotator R2** (`c01, c02` v1) + **Speaker 2** | `guideline_v0.md`, `prelabel_report.md`, `iaa_report.md` (v0), `edge_cases.csv`, CR #2, dựng khung slide, nói 2′ sau |
| **Nguyễn Huy Vượng** | `2A202603133` | `Video Annotation`, `Annotation Tooling`, `CV`, `Quản lý chất lượng dữ liệu` | **Annotator 1** | **Overlap** `c01, c02` (40) + **Riêng** `c03, c04` (40) = **80 frame** | **Reviewer / QA mới** | Export XML R1; R2 chốt `team-gold` (`c01, c02`), QA **≥ 60 nhãn** + kiểm `QCD-25..27`, hỏi nhóm bạn (+2đ) |
| **Trịnh Đức Mạnh** | `2A202603167` | `Guideline Writing`, `Data Quality`, `Data Pipeline`, `CV`, `Image Annotation`, `Python` | **Annotator 2** | **Overlap** `c01, c02` (40) + **Riêng** `c05, c06` (40) = **80 frame** | **Guideline Owner + Data Lead mới** | Chạy pre-label (Task 2), XML R1, CR #3; R2 chốt `guideline_v1` + `changelog.md`, IAA v1 & `gold_compare`, `decision.md`, soát gói **8 mục** |
| **Nguyễn Thế Phách** | `2A202603045` | `3D / LiDAR Annotation`, `Annotation Tooling`, `Hạ tầng dữ liệu`, `Backend/Frontend` | **Annotator 3 + Data Lead (Task 0)** | Điều phối `sources.csv` & `frames/` (200 frame) + **Overlap** `c01, c02` (40) + **Riêng** `c07, c08` (40) = **80 frame** | **Annotator R2** (`c01, c02` v1) + kiểm XML/PDF | Lọc/cắt 200 frame, `contact_sheet.jpg`, `check_dataset`, tạo task CVAT (Coach kiểm 10:05), `check_tracks`, xuất `present.pdf` |

---

## 2. Lịch trình tác chiến song song (210 phút: 09:30–13:00)

| Mốc giờ | Giai đoạn | Lã Thái Hòa | Phan Lê Hoàng Phúc | Nguyễn Huy Vượng | Trịnh Đức Mạnh | Nguyễn Thế Phách |
|---|---|---|---|---|---|---|
| **09:30–09:40** (10′) | **Kickoff** | Chốt 4 luật buổi, rà an toàn/bản quyền clip mang theo | Mở Sheet lớp, Form CR, thư mục Drive nhóm | Nạp video vào `raw/`, test đăng nhập CVAT | Nạp video vào `raw/`, kiểm đủ 4 loại cảnh | Tạo `raw/`, `frames/`, chuẩn bị `ffmpeg` & `make_clips` |
| **09:40–10:05** (25′) | **Task 0: Thu thập & 200 frame** *(Coach kiểm 10:05)* | Loại video không hợp lệ; kiểm `QCD-25..27` trước khi gặp Coach | Hỗ trợ tìm bổ sung clip **Creative Commons** (tối đa 7′ nếu thiếu) + ghi `sources.csv` | Chọn `start_time` 4 s đẹp nhất cho nhóm clip được phân | Chọn `start_time` + kiểm đủ ≥ 2 giao lộ, vạch rõ, hẻm/mờ, nhiều biển | **Chủ trì Task 0:** cắt 10 × 20 frame (`1280px`), tạo `contact_sheet.jpg`, chạy `check_dataset`, tạo các task CVAT |
| **10:05–10:20** (15′) | **Task 1: Guideline v0** | Chốt 4–5 lớp cốt lõi, rà lỗ hổng & vùng không gán | Soạn `guideline_v0.md` (1 trang + vùng không gán + 5 luật track), tạo `edge_cases.csv` | Gán thử frame pilot #1 | Gán thử frame pilot #2 + góp ý guideline | Gán thử frame pilot #3 |
| **10:20–10:35** (15′) | **Task 2: Pre-label** | Chốt tiêu chí accept / edit / delete / missed | Tổng hợp `prelabel_report.md` (3 chỗ bỏ sót cảnh VN + 2 dòng lý do) | Review track #1–#3 trên 1 clip có giao lộ (`c03`) | Chạy model (hoặc dự phòng lớp) + review track #4–#6 | Import pre-label vào CVAT + review track #7–#10 |
| **10:35–11:05** (30′) | **Task 3: Round 1** *(Cắt giờ trễ: **10:58**)* | Gán `c09` (20 frame); chuẩn bị `qc2_sheet.csv`; kiểm chéo clip xong sớm | Gán `c10` (20 frame); điền sẵn Slide 1–2; test `iaa_video` | Gán **độc lập** `c01, c02` → `c03, c04` → export XML | Gán **độc lập** `c01, c02` → `c05, c06` → export XML | Gán **độc lập** `c01, c02` → `c07, c08` → export XML |
| **11:05–11:20** (15′) | **Task 4: IAA v0** | Đọc số liệu, chọn 3 chỗ đồng thuận thấp nhất | Chạy `iaa_video` trên `c01, c02`, điền Sheet lớp (kèm loại cảnh) + `iaa_report.md` | Mở frame bằng chứng trên CVAT | Cross-check F1 / Kappa / ID switch / Flicker | Kiểm file XML sạch lỗi parse |
| **11:20–11:30** (10′) | *Nghỉ giữa giờ* | Nghỉ ngơi | Nghỉ ngơi | Nghỉ ngơi | Nghỉ ngơi | Nghỉ ngơi |
| **11:30–11:50** (20′) | **Task 5: Triage A–D & CR** | Dẫn Triage 8′ (A/B/C/D) + **nộp Form CR #1** | Hoàn thiện `edge_cases.csv` (≥ 5 ca) + **nộp Form CR #2**, theo dõi Coach duyệt, soạn `guideline_v1` + `changelog` | Chiếu CVAT + **làm mờ biển số/mặt/GPS** ảnh chụp | **Nộp Form CR #3** + ước lượng `impact` số track | Ghi lỗi dữ liệu Loại D vào `sources.csv` (`note`) + vùng không gán |
| **11:50–12:10** (20′) | **Task 6: Round 2 & QA** | *(Đổi vai)* Sửa `c01, c02` theo v1 độc lập → XML v1; phụ đếm QA | *(Đổi vai)* Sửa `c01, c02` theo v1 độc lập → XML v1; cập nhật Slide 3–4 | *(Đổi vai)* Chốt `team-gold` (`c01, c02`); chủ trì QA **≥ 60 nhãn** + kiểm `QCD-25..27` | *(Đổi vai)* Chốt `guideline_v1`/`changelog`, chạy IAA v1 & `gold_compare`, viết `decision.md` | *(Đổi vai)* Sửa `c01, c02` theo v1 độc lập → XML v1; chạy `check_tracks` & `check_dataset` |
| **12:10–12:20** (10′) | **Task 7: Slide** | Chốt Slide 1, 2, 5 & nhẩm timing 2′ đầu | Chốt Slide 3, 4 & nhẩm timing 2′ sau | Kiểm làm mờ biển số/mặt/GPS trên mọi ảnh slide (`QCD-26`) | Rà khớp 100% số liệu trên slide | Xuất `present.pdf`, `guideline_v0/v1.pdf` |
| **12:20–12:50** (30′) | **Present** | **Xung phong đầu tiên**, nói 2′ đầu | Nói 2′ sau | Đặt 1 câu hỏi sắc bén cho nhóm bạn (+2đ) | Sẵn sàng đáp Q&A kỹ thuật | Bấm slide & hỗ trợ Q&A |
| **12:50–13:00** (10′) | **Nộp bài & Exit** | Exit ticket + Retro cá nhân | Exit ticket + Retro cá nhân | Exit ticket + Retro cá nhân | Soát đủ **8 mục nộp** trên Drive + Exit/Retro | Kiểm không nhầm `raw/` lên Drive + Exit/Retro |

> **CÁC MỐC CỨNG KHÔNG ĐƯỢC LÙI:**
> * **10:05 (Task 0):** Coach kiểm `sources.csv` & `frames/`. Nếu lúc 10:05 có **8–9 clip hợp lệ** thì làm tiếp và ghi memo; nếu **< 8 clip** buộc dùng gói dự phòng Coach (tối đa **3/10** điểm thu thập). Sau 10:05 không thu thập thêm.
> * **10:58 (Task 3):** Nếu trễ > 5′ ở Task 3, chỉ bớt số clip riêng. **Tuyệt đối không cắt `c01, c02` (2 overlap clip), Task 4 hoặc Task 5.**

---

## 3. Cây thư mục chuẩn & Checklist 8 sản phẩm nộp (Drive nhóm)

```text
Lab_Day20_Team5/
├── index.html                # Trang web tiến độ, bảng thông báo & nhiệm vụ 5 thành viên
├── huong_dan_thanh_vien.html # Sổ tay tác chiến chi tiết 6 tab + đồng hồ bấm giờ
├── sources.csv               # Mục 1: Nguồn, giấy phép & note lỗi Loại D cho 10 clip
├── contact_sheet.jpg         # Mục 1: Ảnh ghép tổng quan 10 clip × 20 frame (tạo ở Task 0)
├── frames/                   # Mục 1: 10 thư mục c01..c10 × 20 ảnh JPG (1280px, %03d) = 200 frame
│   └── README.md             # Lệnh ffmpeg, yt-dlp & quy chuẩn QCD-25..27
├── evidence_blurred/         # Ảnh bằng chứng đã làm mờ biển số, mặt người & che GPS (QCD-26)
├── tools/                    # 4 script hỗ trợ (check_dataset_local, run_prelabel_cvat, blur_privacy, export_pdfs)
├── guideline_v0.md / .pdf    # Mục 2: Đã xuất bản PDF đúng 1 trang A4 + vùng không gán
├── guideline_v1.md           # Mục 2: → xuất thành guideline_v1.pdf (gắn CR-ID)
├── changelog.md              # Mục 2: Nhật ký v0 → v1 (MỖI dòng bắt buộc ghi mã form cr_id)
├── cvat_export/              # Mục 3: File CVAT for video 1.1 (.xml) của từng clip
│   ├── prelabel/             # 10 file XML pre-label 4 lớp (YOLO26x + YOLOP + SAM 3 + Mask2Former Swin-L)
│   └── README.md             # Hướng dẫn import pre-label & quy ước tên file
├── iaa_report.md             # Mục 4: Đồng thuận v0 & v1 (F1, polyline px, Kappa, ID switch, Flicker)
├── prelabel_report.md        # Mục 5: Model GPU, giữ/sửa/xóa/bỏ sót, 3 chỗ sai/bỏ sót trên c03
├── edge_cases.csv            # Mục 6: ≥ 5 ca (A–D) + ≥ 3 mã Form CR (ít nhất 1 Approve)
├── cr_forms_draft.md         # Mục 6: Bản nháp & lưu trữ ≥ 3 Google Form CR (kèm ảnh evidence_blurred/)
├── qc2_sheet.csv             # Mục 7: ≥ 60 nhãn mẫu từ clip riêng (QC1/QC2/QCV-21..24 + QCD-25..27)
├── qc_codes_reference.md     # Mục 7: Bảng tra nhanh QCV-21..24, QCD-25..27 & cây quyết định
├── decision.md               # Mục 7: Memo quyết định 5 dòng đúng mẫu mới của bài lab
├── present_slides.html       # Mục 8: → xuất thành present.pdf (5 slide 16:9, Slide 1–2 đã điền)
├── present_outline.md        # Kịch bản thuyết trình 4 phút (Hòa 2′ + Phúc 2′)
└── README.md                 # Playbook & phân vai tổng thể
```
*(Ghi chú: Thư mục `raw/` chứa video gốc để tại máy cục bộ phục vụ cắt frame; **không gửi video gốc** qua email hay nộp kèm gói bài nếu không cần thiết.)*

---

## 4. Rubric 100 điểm (bản cập nhật) & 4 Luật trừ điểm

| Tiêu chí | Yêu cầu đạt điểm tối đa | Điểm |
|---|---|---:|
| **Thu thập dữ liệu** | 10 clip × 20 frame đúng quy cách; đủ 4 loại cảnh; `sources.csv` đủ nguồn & giấy phép/đồng ý; tuân thủ an toàn & quyền riêng tư | **10** |
| **Guideline v0 → v1** | v0 gọn 1 trang, rõ lý do chọn lớp & vùng không gán; v1 có `changelog.md` ghi mã form | **10** |
| **Đo đồng thuận** | Đủ chỉ số (F1, độ lệch vạch, Kappa, ID switch, flicker), số liệu đúng, giải thích được; có cả v0 và v1 | **12** |
| **Edge case & form** | ≥ 5 ca có bằng chứng; ≥ 3 form đúng mẫu, có ≥ 1 form được Coach duyệt | **13** |
| **Kiểm tra & quyết định** | Mẫu ≥ 60 nhãn, ghi đúng mã lỗi (kể cả `QCD-25..27`), quyết định khớp quy tắc & số liệu, memo đủ 5 dòng | **13** |
| **Chất lượng nhãn** | F1 so với `team-gold` (13đ: `≤ 0,50` → 0đ, `≥ 0,85` → 13đ, giữa tính tỷ lệ) + lỗi chính trong mẫu kiểm `≤ 5%` (9đ) | **22** |
| **Slide present** | Đủ 5 slide theo khuôn, số liệu cụ thể, ảnh đã làm mờ biển số/mặt người | **10** |
| **Exit ticket + retro** | 3 câu exit ticket (7đ) + 3 câu retro (3đ) — làm cá nhân lúc 12:50 | **10** |
| **Điểm cộng Present** | Xung phong **+4** (bốc thăm +1) · Trình bày tốt **+4** · Hỏi/trả lời hay **+2** | **+10** |

> **4 LUẬT TRỪ ĐIỂM CỨNG:**
> 1. **−5 điểm** cho mỗi kết luận không có số liệu đi kèm (tối đa **−10 điểm**). Cấm dùng "khoảng", "chắc là", "khá tốt".
> 2. **−5 điểm** nếu nhóm sửa quy tắc mà không gửi qua Google Form.
> 3. **Tối đa 3/10 điểm thu thập** nếu dùng gói dữ liệu dự phòng của Coach.
> 4. **0/10 điểm thu thập và loại clip** nếu có clip quay khi người quay đang lái xe (hoặc dùng video **Standard YouTube License** / nguồn cấm theo `QCD-25`).

---

## 5. Hướng dẫn xuất PDF nhanh
* **Xuất `present.pdf`:** Mở `present_slides.html` trên Chrome/Edge → `Ctrl + P` → **Save as PDF** (Layout: Landscape, Margins: None, bật Background graphics).
* **Xuất `guideline_v0.pdf` & `guideline_v1.pdf`:** Mở Markdown Preview → Print → **Save as PDF** (chỉnh Scale sao cho `guideline_v0.pdf` vừa khít **1 trang**).

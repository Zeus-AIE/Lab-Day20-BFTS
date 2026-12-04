# PHIẾU ĐỀ XUẤT & CHỐT SỬA GUIDELINE NỘI BỘ (`CR-BFTS` · TASK 5)

> **Mục tiêu:** Chốt dứt điểm **3 phiếu đề xuất sửa quy tắc** từ các điểm đồng thuận thấp nhất trong `iaa_report.md` v0 (`F1 TB = 0,523`, `Kappa = 0,775`) để nâng cấp lên `guideline_v1.md` / `guideline_v1.pdf` và `changelog.md` trước khi gán Round 2.  
> **Phân công soạn:** Phiếu #1: **Lã Thái Hòa** · Phiếu #2: **Phan Lê Hoàng Phúc** · Phiếu #3: **Trịnh Đức Mạnh**

---

## Quy tắc phân loại Triage (A–D)
* **Loại A (1 người gán sai):** Sửa trực tiếp (`EC-06`) — **KHÔNG lập phiếu CR**.
* **Loại B (quy tắc chưa rõ) & Loại C (hình mờ/khó):** **Lập phiếu CR** (`EC-01..EC-04` → `CR-BFTS-01..03`) để chốt quy tắc đo kiểm được cho `guideline_v1`.
* **Loại D (lỗi dữ liệu/ánh sáng):** Ghi vào cột `note` của `sources.csv` và *Vùng không gán* (`EC-05`).

## Checklist tự kiểm trước khi chốt vào `guideline_v1`
- [x] **Ghi rõ bằng chứng theo đúng chuẩn `clip + dải frame`.**
- [x] **Cập nhật đúng số liệu IAA v0 & số track ảnh hưởng (`impact`)** từ `iaa_report.md`.
- [x] **Quy tắc đề xuất viết cụ thể, đo kiểm được, không trái QCVN 41 / Road v2.0.**

---

## Phiếu CR #1 — Người đề xuất: Lã Thái Hòa (`2A202603069`)

| Mục | Nội dung đề xuất |
|---|---|
| `cr_id` | `CR-BFTS-01` |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Lã Thái Hòa` |
| `evidence` | `c01 f00–f19` & `c02 f00–f19` (`EC-01`, `EC-04`) |
| `current_rule` | `guideline_v0 mục 3.2: "Bị che ≤ 4 frame → giữ ID cũ; phố vạch mờ tạm bỏ lane quá mờ."` |
| `problem` | `IAA v0 ghi nhận F1 lớp lane chỉ đạt 0,500 và drivable giữa Vượng–Phách trên c02 tụt xuống 0,011 (Kappa lane = 0,661) do bất đồng việc nối lane bị xe máy che 3–5 frame ở c01, bất đồng ranh giới drivable và việc pre-label gán nhầm vạch tim vàng đứt (c02) thành solid/white.` |
| `proposed_rule` | `1) Giữ nguyên Track ID lane khi bị xe che ≤ 5 frame nếu 2 đoạn trước/sau thẳng hàng (lệch tâm ≤ 8 px). 2) Trên phố vạch mờ (c02): vẽ polygon drivable bám sát chân bó vỉa 2 bên (trừ xe); vạch tim vàng đứt bắt buộc gán 1 track lane liên tục (style=dashed, color=yellow) nếu nhận diện được dấu sơn trên ≥ 5 frame.` |
| `impact` | `Lớp drivable & lane; đồng bộ 4 track lane + 2 track drivable trên c01, c02 và chuẩn hóa lại c05, c06, c09.` |
| `status` / `team_note` | **`Approve`** — Cả 5 thành viên thống nhất chốt 100%; giải quyết triệt để bất đồng vẽ vạch mờ `c02` (`F1 = 0,011 → ≥ 0,90`) và sửa sai màu pre-label `c02`. |

---

## Phiếu CR #2 — Người đề xuất: Phan Lê Hoàng Phúc (`2A202603180`)

| Mục | Nội dung đề xuất |
|---|---|
| `cr_id` | `CR-BFTS-02` |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Phan Lê Hoàng Phúc` |
| `evidence` | `c01 f00–f19` & `c02 f00–f19` (`EC-02`) |
| `current_rule` | `guideline_v0 EC-02: "Tạm chỉ vẽ đoạn thấy chân bó vỉa road_curb, bật occluded=true nếu bị che ngắn."` |
| `problem` | `Lớp road_curb đạt đồng thuận F1 thấp nhất toàn nhóm (F1 = 0,449, Kappa = 0,500, độ lệch 2,18 px) vì Vượng/Mạnh giữ nguyên 4–7 mảnh road_curb rời rạc từ pre-label (gồm cả mẩu nhiễu 1 frame), trong khi Phách gộp thành 1 track dài.` |
| `proposed_rule` | `Bắt buộc xóa mọi mẩu road_curb ngắn ≤ 2 frame và gộp các đoạn cùng bên lề đường thành 1 Track ID liên tục (trái riêng, phải riêng). Nếu xe máy/ô tô đỗ dọc lề che ≤ 30% chiều dài đoạn thấy hai đầu thì nối thẳng xuyên qua phần che và bật occluded=true; chỉ ngắt mở track mới khi qua ngã rẽ lớn hoặc bị che kín > 30% không thấy 2 đầu.` |
| `impact` | `Lớp road_curb; hợp nhất 11 mảnh pre-label (4 ở c01, 7 ở c02) về còn 2–3 track chuẩn mỗi clip và dọn các clip c03..c06.` |
| `status` / `team_note` | **`Approve`** — Cả nhóm nhất trí áp dụng để loại bỏ hiện tượng tách mảnh pre-label làm tụt F1 `road_curb`. |

---

## Phiếu CR #3 — Người đề xuất: Trịnh Đức Mạnh (`2A202603167`)

| Mục | Nội dung đề xuất |
|---|---|
| `cr_id` | `CR-BFTS-03` |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Trịnh Đức Mạnh` |
| `evidence` | `c01 f00–f19` & `c03 f00–f16` (`EC-03`) |
| `current_rule` | `guideline_v0 EC-03: "Tạm nối stop_line thành 1 polyline xuyên suốt + occluded=true khi bị xe chắn giữa."` |
| `problem` | `Trên c01, stop_line đạt F1 hình học tuyệt đối (1,000) nhưng Cohen's Kappa thuộc tính tụt còn 0,333 (thấp nhất trong 4 lớp) vì người giữ cờ occluded=true cả 20/20 frame theo pre-label, người khác chỉ bật khi xe chắn lộ rõ.` |
| `proposed_rule` | `1) Vạch stop_line bị xe che ≤ 50% bề rộng làn vẫn nối thành DUY NHẤT 1 track xuyên đến mép làn. 2) Cờ occluded=true CHỈ bật tại đúng dải frame (tối thiểu ≥ 2 frame liên tiếp, tránh flicker) có bánh xe/thân xe hoặc người đi bộ đè trực tiếp lên đoạn vạch; khi vạch thông thoáng bắt buộc chuyển occluded=false và đồng bộ cả thuộc tính lẫn thẻ XML.` |
| `impact` | `Lớp stop_line; chuẩn hóa lại c01 (20 frame), khôi phục đúng occluded trên c03, c06, c09.` |
| `status` / `team_note` | **`Approve`** — Thống nhất chốt nguyên văn; giải quyết dứt điểm lỗi Kappa thấp do bất đồng `occluded` (`0,333 → ≥ 0,85`). |

# BẢN NHÁP 3 FORM ĐỀ XUẤT SỬA GUIDELINE (CR FORMS · TASK 5)

> **Mục tiêu:** Nộp **≥ 3 Form** qua Google Form của lớp trước **11:40** để kịp Coach duyệt live (đạt **≥ 1 Form `Approve`**).  
> **Phân công gửi song song:** Form #1: **Lã Thái Hòa** · Form #2: **Phan Lê Hoàng Phúc** · Form #3: **Trịnh Đức Mạnh**

---

## Quy tắc phân loại Triage (A–D) trước khi điền Form CR
* **Loại A (1 người sai):** Sửa nội bộ — **KHÔNG gửi form** (nếu gửi sẽ bị `Reject`).
* **Loại B (quy tắc chưa rõ) & Loại C (hình quá mờ/khó):** **ĐƯỢC gửi Form CR** để sửa guideline.
* **Loại D (lỗi dữ liệu: chữ in, chói nắng, kính bẩn, frame trùng):** Ghi vào cột `note` của `sources.csv` và thêm vào **vùng không gán** — **không thay clip** sau 10:05.

## Checklist tự kiểm chống `Reject` / `Need info` & `QCD-26`
- [x] **Đã chuẩn bị sẵn ảnh bằng chứng LÀM MỜ BIỂN SỐ, MẶT NGƯỜI & CHE GPS** trong thư mục `evidence_blurred/` (`QCD-26`!).
- [ ] **Cập nhật đúng dải frame & số liệu IAA v0 / impact thực tế** sau khi đo xong Task 4.
- [ ] **Không nêu tên cá nhân làm sai.**
- [ ] **Quy tắc đề xuất cụ thể, kiểm tra được, không trái QCVN 41 / Road v2.0.**

---

## Form CR #1 — Người gửi: Lã Thái Hòa (`2A202603069`)

| Cột Google Form | Nội dung chuẩn bị điền |
|---|---|
| `cr_id` | *(Mã tự sinh trên Sheet sau khi gửi, VD: `CR-BFTS-01` — chép vào `changelog.md` & `edge_cases.csv`)* |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Lã Thái Hòa` |
| `evidence` | `c01 f01–f20 (ảnh đã làm mờ biển số & mặt người: evidence_blurred/c01_f007_blurred.jpg)` |
| `current_rule` | `guideline_v0 mục 3.2: "Bị che ≤ 4 frame (0,8 s) và chắc chắn cùng vật thể → giữ ID cũ, bật occluded=true; > 4 frame thì ngắt track."` |
| `problem` | `Trong c01 xe máy chạy song song liên tục che một phần vạch lane ở giao lộ đúng ngưỡng 4–5 frame; 2 người hiểu là ngắt track mới, 1 người giữ ID cũ làm ID switch tăng ở IAA v0 ([điền số liệu IAA v0]).` |
| `proposed_rule` | `Cho phép giữ nguyên Track ID của lane nếu vẫn thấy ít nhất 1 đoạn vạch dài ≥ 20 px thẳng hàng trước và sau xe máy trong ≤ 5 frame (1,0 s) và độ lệch tâm đường thẳng nối ≤ 8 px; ngược lại ngắt track.` |
| `impact` | `Lớp lane; ảnh hưởng [X] track trên c01, c02 và [Y] track trên c06, c08.` |
| `status` / `coach_note` | *(Coach điền sau Task 5: Approve / Reject / Need info)* |

---

## Form CR #2 — Người gửi: Phan Lê Hoàng Phúc (`2A202603180`)

| Cột Google Form | Nội dung chuẩn bị điền |
|---|---|
| `cr_id` | *(Mã tự sinh, VD: `CR-BFTS-02`)* |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Phan Lê Hoàng Phúc` |
| `evidence` | `c02 f01–f20 (ảnh đã làm mờ biển số & mặt người: evidence_blurred/c02_f007_blurred.jpg)` |
| `current_rule` | `guideline_v0 EC-02: "Tạm chỉ vẽ đoạn thấy chân bó vỉa road_curb, bật occluded=true nếu bị che ngắn."` |
| `problem` | `Trên phố dốc Đà Lạt (c02, c07), hàng xe máy đỗ nối đuôi che kín chân vỉa hè bên phải: một người nối polyline ước lượng xuyên sau hàng xe (+ occluded), người kia chỉ vẽ mẩu hở giữa hai xe làm tăng độ lệch px và ID switch ([điền số liệu IAA v0]).` |
| `proposed_rule` | `Với road_curb bị xe máy/ô tô đỗ che dọc vỉa hè: nếu thấy chân bó vỉa lộ rõ ở cả 2 đầu và khoảng bị che ≤ 30% chiều dài đoạn hiển thị thì nối 1 polyline thẳng hàng xuyên qua đoạn che + bật occluded=true; nếu hàng xe che kín > 30% không thấy điểm đầu/cuối thì ngắt track tại mép xe.` |
| `impact` | `Lớp road_curb; ảnh hưởng [X] track trên c02 và [Y] track trên c07, c08.` |
| `status` / `coach_note` | *(Coach điền sau Task 5)* |

---

## Form CR #3 — Người gửi: Trịnh Đức Mạnh (`2A202603167`)

| Cột Google Form | Nội dung chuẩn bị điền |
|---|---|
| `cr_id` | *(Mã tự sinh, VD: `CR-BFTS-03`)* |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Trịnh Đức Mạnh` |
| `evidence` | `c03 f01–f20 (ảnh đã làm mờ mặt người & biển số: evidence_blurred/c03_f014_blurred.jpg)` *(kèm đối chiếu giao lộ Huế `c01_f007_blurred.jpg`)* |
| `current_rule` | `guideline_v0 EC-03: "Tạm nối stop_line thành 1 polyline xuyên suốt + occluded=true khi bị xe máy/người che giữa."` |
| `problem` | `Tại giao lộ có đèn (c01, c03), xe máy dừng chờ hoặc người đi bộ băng qua cắt ngang vạch dừng (stop_line) làm pre-label tách 2 track (T01→T02); một người giữ 2 đoạn rời hai bên xe, người kia nối thành 1 polyline liền khiến F1 giảm và phát sinh ID switch ([điền số liệu]).` |
| `proposed_rule` | `Nếu hai đoạn sơn trắng ngang của cùng 1 vạch dừng thẳng hàng (độ lệch phương dọc ≤ 10 px) và phần bị xe máy/người đi bộ che ≤ 50% bề rộng làn, bắt buộc gán DUY NHẤT 1 track stop_line nối liền hai đầu và bật occluded=true trong các frame có vật cản.` |
| `impact` | `Lớp stop_line; ảnh hưởng [X] track trên c01 và [Y] track trên c03.` |
| `status` / `coach_note` | *(Coach điền sau Task 5)* |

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
| `cr_id` | *(Mã tự sinh trên Sheet sau khi gửi, VD: `CR-Team5-01` — chép vào `changelog.md` & `edge_cases.csv`)* |
| `team` | `Nhóm 5 (AI20K K5)` |
| `proposer` | `Lã Thái Hòa` |
| `evidence` | `c01 f01–f20 (ảnh đã làm mờ biển số & mặt người: evidence_blurred/c01_f007_blurred.jpg)` |
| `current_rule` | `guideline_v0 mục 3.2: "Bị che ≤ 4 frame (0,8 s) và chắc chắn cùng vật thể → giữ ID cũ, bật occluded=true; > 4 frame thì ngắt track."` |
| `problem` | `Trong c01 xe máy chạy song song liên tục che một phần vạch ở giao lộ đúng ngưỡng 4–5 frame; 2 người hiểu là ngắt track mới, 1 người giữ ID cũ làm ID switch tăng ở IAA v0 ([điền số liệu IAA v0]).` |
| `proposed_rule` | `Cho phép giữ nguyên Track ID nếu vẫn thấy ít nhất 1 đoạn vạch dài ≥ 20 px thẳng hàng trước và sau xe máy trong ≤ 5 frame (1,0 s) và độ lệch tâm đường thẳng nối ≤ 8 px; ngược lại ngắt track.` |
| `impact` | `Lớp lane; ảnh hưởng [X] track trên c01, c02 và [Y] track trên c06, c08.` |
| `status` / `coach_note` | *(Coach điền sau Task 5: Approve / Reject / Need info)* |

---

## Form CR #2 — Người gửi: Phan Lê Hoàng Phúc (`2A202603180`)

| Cột Google Form | Nội dung chuẩn bị điền |
|---|---|
| `cr_id` | *(Mã tự sinh, VD: `CR-Team5-02`)* |
| `team` | `Nhóm 5 (AI20K K5)` |
| `proposer` | `Phan Lê Hoàng Phúc` |
| `evidence` | `c01 f01–f20 (ảnh đã làm mờ biển số & mặt người: evidence_blurred/c01_f007_blurred.jpg)` |
| `current_rule` | `guideline_v0 EC-02: "Tạm chỉ bọc hộp đèn 3 màu, bỏ bảng đếm ngược."` |
| `problem` | `Cụm đèn tại giao lộ Huế (c01) có bảng số đếm ngược gắn sát cạnh cụm đèn xanh/đỏ: pre-label gộp cả 2 thành 1 box lớn, còn annotator tách hoặc bỏ khiến IoU < 0,5 ([điền F1/Kappa traffic_light ở IAA v0]).` |
| `proposed_rule` | `Với đèn giao lộ có bảng đếm ngược gắn liền hoặc đặt cạnh: box traffic_light CHỈ bọc khung 3 bóng đèn chính (bắt đầu từ viền khung đèn), không mở rộng box sang bảng số đếm ngược (trừ trường hợp số đếm ngược hiển thị ngay trong thân 1 bóng tròn).` |
| `impact` | `Lớp traffic_light; ảnh hưởng [X] track trên c01, c03, c09.` |
| `status` / `coach_note` | *(Coach điền sau Task 5)* |

---

## Form CR #3 — Người gửi: Trịnh Đức Mạnh (`2A202603167`)

| Cột Google Form | Nội dung chuẩn bị điền |
|---|---|
| `cr_id` | *(Mã tự sinh, VD: `CR-Team5-03`)* |
| `team` | `Nhóm 5 (AI20K K5)` |
| `proposer` | `Trịnh Đức Mạnh` |
| `evidence` | `c03 f07–f20 (ảnh đã làm mờ mặt người & biển số: evidence_blurred/c03_f014_blurred.jpg)` *(kèm đối chiếu vạch mờ c02: `c02_f007_blurred.jpg`)* |
| `current_rule` | `guideline_v0 EC-04: "Nối polygon crosswalk + occluded khi bị che; không vẽ lane quá mờ."` |
| `problem` | `Khi đoàn người đi bộ hoặc nhiều xe máy chắn ngang vạch qua đường (crosswalk), một người vẽ thành 2–3 mảnh đa giác rời hai bên chân người đi bộ, người kia nối thành 1 polygon liền + occluded=true làm giảm IoU ở IAA v0 ([điền số liệu]).` |
| `proposed_rule` | `Nếu các vệt sơn trắng của cùng 1 cụm vạch qua đường vẫn thẳng hàng ở hai phía và khoảng bị người/xe che ≤ 50% bề rộng vạch, gán DUY NHẤT 1 polygon xuyên suốt bao trọn cả vùng bị che và bật occluded=true.` |
| `impact` | `Lớp crosswalk; ảnh hưởng [X] track trên c01, c03, c08, c09.` |
| `status` / `coach_note` | *(Coach điền sau Task 5)* |

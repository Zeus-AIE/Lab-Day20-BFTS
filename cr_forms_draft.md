# PHIẾU ĐỀ XUẤT & CHỐT SỬA GUIDELINE NỘI BỘ (`CR-BFTS` · TASK 5)

> **Mục tiêu:** Thống nhất rõ ràng **≥ 3 phiếu đề xuất sửa quy tắc** dựa trên bằng chứng bất đồng từ IAA v0 để cập nhật lên `guideline_v1.md` và `changelog.md` trước khi bước sang Round 2.  
> **Phân công soạn song song:** Phiếu #1: **Lã Thái Hòa** · Phiếu #2: **Phan Lê Hoàng Phúc** · Phiếu #3: **Trịnh Đức Mạnh**

---

## Quy tắc phân loại Triage (A–D) trước khi lập phiếu CR
* **Loại A (1 người gán sai):** Nhắc và sửa trực tiếp — **KHÔNG lập phiếu CR**.
* **Loại B (quy tắc chưa rõ) & Loại C (hình quá mờ/khó):** **Lập phiếu CR** để chốt quy tắc mới cho `guideline_v1`.
* **Loại D (lỗi dữ liệu: chói đèn, bóng râm sâu, frame mờ):** Ghi vào cột `note` của `sources.csv` và thêm vào **vùng không gán**.

## Checklist tự kiểm trước khi chốt vào `guideline_v1`
- [x] **Ghi rõ bằng chứng theo đúng chuẩn `clip + dải frame`.**
- [ ] **Cập nhật đúng số liệu IAA v0 & số track ảnh hưởng (`impact`)** sau khi chạy xong Task 4.
- [ ] **Quy tắc đề xuất viết cụ thể, đo kiểm được, không trái QCVN 41 / Road v2.0.**

---

## Phiếu CR #1 — Người đề xuất: Lã Thái Hòa (`2A202603069`)

| Mục | Nội dung đề xuất |
|---|---|
| `cr_id` | `CR-BFTS-01` |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Lã Thái Hòa` |
| `evidence` | `c01 f01–f20` |
| `current_rule` | `guideline_v0 mục 3.2: "Bị che ≤ 4 frame và chắc chắn cùng vật thể → giữ ID cũ, bật occluded=true; > 4 frame thì ngắt track."` |
| `problem` | `Trong c01 xe máy chạy song song liên tục che một phần vạch lane ở giao lộ đúng ngưỡng 4–5 frame; 2 người hiểu là ngắt track mới, 1 người giữ ID cũ làm ID switch tăng ở IAA v0 ([điền số liệu IAA v0]).` |
| `proposed_rule` | `Cho phép giữ nguyên Track ID của lane nếu vẫn thấy ít nhất 1 đoạn vạch dài ≥ 20 px thẳng hàng trước và sau xe máy trong ≤ 5 frame và độ lệch tâm đường thẳng nối ≤ 8 px; ngược lại ngắt track.` |
| `impact` | `Lớp lane; ảnh hưởng [X] track trên c01, c02 và [Y] track trên c05, c06, c08.` |
| `status` / `team_note` | `[Nhóm chốt sau họp Triage: Approve / Cần bổ sung / Huỷ]` |

---

## Phiếu CR #2 — Người đề xuất: Phan Lê Hoàng Phúc (`2A202603180`)

| Mục | Nội dung đề xuất |
|---|---|
| `cr_id` | `CR-BFTS-02` |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Phan Lê Hoàng Phúc` |
| `evidence` | `c02 f01–f20 (kèm đối chiếu c07 f01–f20)` |
| `current_rule` | `guideline_v0 EC-02: "Tạm chỉ vẽ đoạn thấy chân bó vỉa road_curb, bật occluded=true nếu bị che ngắn."` |
| `problem` | `Trên phố nội đô Hải Phòng Đà Nẵng (c02) và Đà Lạt (c07), hàng xe máy/ô tô đỗ ven đường che từng đoạn chân bó vỉa: một người nối polyline ước lượng xuyên sau hàng xe (+ occluded), người kia chỉ vẽ mẩu hở giữa hai xe làm tăng độ lệch px và ID switch ([điền số liệu IAA v0]).` |
| `proposed_rule` | `Với road_curb bị xe máy/ô tô đỗ che dọc vỉa hè: nếu thấy chân bó vỉa lộ rõ ở cả 2 đầu và khoảng bị che ≤ 30% chiều dài đoạn hiển thị thì nối 1 polyline thẳng hàng xuyên qua đoạn che + bật occluded=true; nếu hàng xe che kín > 30% không thấy điểm đầu/cuối thì ngắt track tại mép xe.` |
| `impact` | `Lớp road_curb; ảnh hưởng [X] track trên c02 và [Y] track trên c03, c07.` |
| `status` / `team_note` | `[Nhóm chốt sau họp Triage: Approve / Cần bổ sung / Huỷ]` |

---

## Phiếu CR #3 — Người đề xuất: Trịnh Đức Mạnh (`2A202603167`)

| Mục | Nội dung đề xuất |
|---|---|
| `cr_id` | `CR-BFTS-03` |
| `team` | `Nhóm BFTS (AI20K K5)` |
| `proposer` | `Trịnh Đức Mạnh` |
| `evidence` | `c03 f01–f17 (kèm đối chiếu giao lộ Huế c01 f01–f20 & c06)` |
| `current_rule` | `guideline_v0 EC-03: "Tạm nối stop_line thành 1 polyline xuyên suốt + occluded=true khi bị xe chắn giữa."` |
| `problem` | `Tại giao lộ đèn đỏ Ba Đình (c03) và Huế (c01), ô tô SUV hoặc xe máy dừng chờ chắn ngang vạch dừng (stop_line) làm pre-label chỉ phủ nửa lộ ra; một người chỉ vẽ phần nhìn thấy bên trái xe, người kia nối liền xuyên dưới gầm xe khiến F1 giảm ([điền số liệu]).` |
| `proposed_rule` | `Nếu vạch dừng trắng ngang bị xe dừng chờ che ≤ 50% bề rộng làn nhưng xác định rõ phương thẳng hàng từ đoạn lộ ra (độ lệch phương dọc ≤ 10 px), bắt buộc gán DUY NHẤT 1 track stop_line nối liền đến mép làn đối diện và bật occluded=true trong các frame có xe chắn.` |
| `impact` | `Lớp stop_line; ảnh hưởng [X] track trên c01 và [Y] track trên c03, c06, c09.` |
| `status` / `team_note` | `[Nhóm chốt sau họp Triage: Approve / Cần bổ sung / Huỷ]` |

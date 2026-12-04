# KỊCH BẢN THUYẾT TRÌNH 4 PHÚT (TASK 7 & PRESENT)

> **Mục tiêu ăn trọn +10 điểm cộng Present:**
> 1. **+4 điểm:** Giơ tay **xung phong ngay lượt đầu tiên** (bốc thăm chỉ +1đ).
> 2. **+4 điểm:** Trình bày đủ 4 tiêu chí — số liệu cụ thể, quy trình rõ, bài học đáng nhớ, phân vai rõ.
> 3. **+2 điểm:** **Nguyễn Huy Vượng** đặt 1 câu hỏi sắc bén cho nhóm bạn (hoặc trả lời Q&A hay).

---

## Phân công trình bày (Mục tiêu 3′45″ — chừa 15″ an toàn)

* **Điều khiển slide & hỗ trợ Q&A:** Nguyễn Thế Phách + Trịnh Đức Mạnh.
* **Speaker 1 (00:00 – 01:55 · 1′55″):** **Lã Thái Hòa** — Slide 1, Slide 2 & chốt Slide 5.
* **Speaker 2 (01:55 – 03:45 · 1′50″):** **Phan Lê Hoàng Phúc** — Slide 3 & Slide 4.

*(Bỏ chi tiết kỹ thuật dài dòng, đọc thẳng vào **số liệu** và **quyết định**; chắc chắn mọi ảnh trên slide đã làm mờ biển số & mặt người theo `QCD-26`.)*

---

## Lời thoại gợi ý theo từng Slide

### Slide 1 · Dữ liệu Việt Nam & Pre-label — *Lã Thái Hòa (50 giây)*
> *"Chào Coach và các bạn, nhóm mình tự thu thập 10 video giao thông Việt Nam cắt thành 10 clip × 20 frame = 200 frame (gồm `[X]` clip tự quay/dashcam và `[Y]` clip Creative Commons), phủ đủ 4 loại cảnh và đã loại `[N]` clip rung/nguồn không hợp lệ ở Task 0. Nhóm chọn 4–5 lớp gồm `[...]` và loại trừ chữ giờ/GPS khỏi vùng gán. Khi chạy thử pre-label bằng `[tên model]` trên `c03`, tỷ lệ giữ là `[XX%]`, sửa `[YY%]`, xoá `[ZZ%]` và bỏ sót `[M]` track do `[nêu 3 hạn chế trên cảnh VN]`, nên Round 1 nhóm dùng pre-label làm khung thô nhưng review 100% track."*

### Slide 2 · Quy trình & Phân vai — *Lã Thái Hòa (40 giây)*
> *"Ở Round 1, Phách làm Data Lead cắt 200 frame đúng hạn 10:05 và gán cùng Vượng, Mạnh; cả 3 người gán độc lập 2 overlap clip `c01, c02` để đo đồng thuận. Hòa giữ Reviewer + gán `c09`, Phúc giữ Guideline Owner + gán `c10`. Sang Round 2 nhóm đổi vai chéo: Hòa, Phúc, Phách sửa `c01, c02` theo v1; Vượng lên Reviewer chốt `team-gold` và kiểm ≥ 60 nhãn kèm `QCD-25..27`; Mạnh làm Data Lead chốt IAA v1 và memo quyết định."*

### Slide 3 · Đồng thuận IAA v0 → v1 — *Phan Lê Hoàng Phúc (55 giây)*
> *"Trên 2 overlap clip `c01, c02` (40 frame), từ v0 sang v1: F1 tăng từ `[0,XX]` lên `[0,YY]`, độ lệch đường vạch giảm từ `[X,X px]` xuống `[Y,Y px]` (ngưỡng `≤ 5 px`), Cohen's Kappa tăng từ `[0,XX]` lên `[0,YY]`, ID switch giảm từ `[A]` xuống `[B]` và flicker giảm từ `[A]` xuống `[B]`. Đối chiếu với `team-gold`, nhóm đạt F1 `[0,GG]` và Kappa `[0,GG]`."*

### Slide 4 · 2 Edge Case, Phân loại A–D & Form CR — *Phan Lê Hoàng Phúc (55 giây)*
> *"Sau khi đo IAA v0, nhóm phân loại `[N]` ca bất đồng theo 4 nhóm A–D: loại D lỗi dữ liệu được ghi vào `sources.csv` và vùng không gán, còn các ca B/C được gửi qua `[M ≥ 3]` Form CR (ảnh đã làm mờ biển số/mặt người). Tiêu biểu là `[CR-01]` tại `[c01 fXX–fYY]` được Coach duyệt `Approve` giúp sửa `[X]` track và `[CR-02]`. Mọi thay đổi trong `guideline_v1` đều đối chiếu `cr_id` trong `changelog.md`."*

### Slide 5 · QA mẫu, Quyết định & Bài học — *Lã Thái Hòa (45 giây)*
> *"Kiểm mẫu trên `[N ≥ 60]` nhãn từ clip riêng bằng Phiếu QC 2 mở rộng và `QCD-25..27` trên 200 frame: nhóm ghi nhận `[L_nang]` lỗi nặng, `[L_chinh]` lỗi chính chiếm `[X,X%]` (`≤ 5%`), `[L_nhe]` lỗi nhẹ và `[L_qcd]` lỗi dữ liệu. Theo cây quyết định, nhóm chốt **[RELEASE / HOLD / REWORK]** với rủi ro còn lại là `[...]`. Bài học lớn nhất của nhóm là `[1 câu có số liệu]`."*

---

## Gợi ý câu hỏi cho Nguyễn Huy Vượng hỏi nhóm bạn (+2đ)
1. *"Trong 10 clip tự thu thập của nhóm bạn, các bạn đã phải loại clip nào trước 10:05 hoặc gặp lỗi dữ liệu Loại D nào, và lỗi đó ảnh hưởng bao nhiêu phần trăm đến F1/ID switch ở Round 1?"*
2. *"Ở Round 1 của nhóm bạn, `Edit` trên pre-label cảnh Việt Nam chiếm bao nhiêu phần trăm, và có tình trạng F1 cao giả do cùng giữ lỗi model không?"*

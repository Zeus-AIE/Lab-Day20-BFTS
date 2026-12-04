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

*(Bỏ chi tiết kỹ thuật dài dòng, đọc thẳng vào **số liệu** và **quyết định**; chắc chắn mọi ảnh trên slide đã làm mờ biển số & mặt người theo `QCD-26` — dùng sẵn ảnh trong `evidence_blurred/`.)*

---

## Lời thoại gợi ý theo từng Slide

### Slide 1 · Dữ liệu Việt Nam & Pre-label — *Lã Thái Hòa (50 giây)*
> *"Chào Coach và các bạn, Nhóm BFTS tự thu thập 10 video giao thông Việt Nam (phục vụ học tập phi thương mại được GV cho phép) cắt thành 10 clip × 20 frame = 200 frame (`1280×720`), phủ đủ 4 loại cảnh (3 giao lộ đèn, 2 vạch rõ, 2 hẻm/vạch mờ, 3 nhiều biển, gồm 1 clip ban đêm `c09`) và đã loại 5 clip dính chợ quá đông/tay lái ở Task 0. Nhóm chọn 4 lớp hình học mặt đường cốt lõi gồm `drivable, lane, road_curb, stop_line`, loại trừ dải HUD GPS/tốc độ `c05` và gương `c09` khỏi vùng gán. Khi chạy pre-label GPU bằng Ensemble 4 mô hình (`YOLO26x + YOLOP BDD100K + Meta SAM 3 + Mask2Former Swin-L`) trên `c03`, trong 8 track toàn clip tỷ lệ giữ là `12,5%`, sửa `62,5%`, xoá `25%`, bỏ sót `≥ 3` vị trí và có `2` cặp ID switch (`stop_line` & `road_curb` bị người/xe cắt), nên Round 1 nhóm tận dụng 75% khung thô nhưng review 100% track."*

### Slide 2 · Quy trình & Phân vai — *Lã Thái Hòa (40 giây)*
> *"Ở Round 1, Phách làm Data Lead chuẩn hóa 200 frame đúng hạn 10:05 và gán cùng Vượng, Mạnh; cả 3 người gán độc lập 2 overlap clip `c01, c02` để đo đồng thuận. Hòa giữ Reviewer + gán `c09`, Phúc giữ Guideline Owner + gán `c10`. Sang Round 2 nhóm đổi vai chéo: Hòa, Phúc, Phách sửa `c01, c02` theo v1; Vượng lên Reviewer chốt `team-gold` và kiểm ≥ 60 nhãn kèm `QCD-25..27`; Mạnh làm Data Lead chốt IAA v1 và memo quyết định."*

### Slide 3 · Đồng thuận IAA v0 → v1 — *Phan Lê Hoàng Phúc (55 giây)* *(Điền số sau Task 4 & 6)*
> *"Trên 2 overlap clip `c01` (giao lộ có đèn) và `c02` (hẻm/vạch mờ) (40 frame), từ v0 sang v1: F1 tăng từ `[0,XX]` lên `[0,YY]`, độ lệch đường vạch giảm từ `[X,X px]` xuống `[Y,Y px]` (ngưỡng `≤ 5 px`), Cohen's Kappa tăng từ `[0,XX]` lên `[0,YY]`, ID switch giảm từ `[A]` xuống `[B]` và flicker giảm từ `[A]` xuống `[B]`. Đối chiếu với `team-gold`, nhóm đạt F1 `[0,GG]` và Kappa `[0,GG]`."*

### Slide 4 · 2 Edge Case, Phân loại A–D & Form CR — *Phan Lê Hoàng Phúc (55 giây)* *(Điền số sau Task 5)*
> *"Sau khi đo IAA v0, nhóm phân loại `[N ≥ 5]` ca bất đồng theo 4 nhóm A–D: loại D lỗi HUD/kính bẩn trên `c05` được ghi vào `sources.csv` và vùng không gán, còn các ca B/C (`c01` đứt lane, `c02` xe máy đỗ che `road_curb`, `c03` người đi bộ cắt `stop_line`) được gửi qua `[M ≥ 3]` Form CR kèm ảnh đã làm mờ trong `evidence_blurred/`. Tiêu biểu là `[CR-BFTS-01]` được Coach duyệt `Approve` giúp sửa `[X]` track và `[CR-BFTS-02]`. Mọi thay đổi trong `guideline_v1` đều đối chiếu `cr_id` trong `changelog.md`."*

### Slide 5 · QA mẫu, Quyết định & Bài học — *Lã Thái Hòa (45 giây)* *(Điền số sau Task 6)*
> *"Kiểm mẫu trên `[N ≥ 60]` nhãn từ clip riêng bằng Phiếu QC 2 mở rộng và `QCD-25..27` trên 200 frame: nhóm ghi nhận `[L_nang]` lỗi nặng, `[L_chinh]` lỗi chính chiếm `[X,X%]` (`≤ 5%`), `[L_nhe]` lỗi nhẹ và `[L_qcd]` lỗi dữ liệu. Theo cây quyết định, nhóm chốt **[RELEASE / HOLD / REWORK]** với rủi ro còn lại là `[...]`. Bài học lớn nhất của nhóm là `[1 câu gắn số liệu thực của nhóm]`."*

---

## Gợi ý câu hỏi cho Nguyễn Huy Vượng hỏi nhóm bạn (+2đ)
1. *"Trong 10 clip tự thu thập của nhóm bạn, các bạn đã phải loại clip nào trước 10:05 hoặc gặp lỗi dữ liệu Loại D nào, và lỗi đó ảnh hưởng bao nhiêu phần trăm đến F1/ID switch ở Round 1?"*
2. *"Ở Round 1 của nhóm bạn, tỷ lệ `Edit` trên pre-label cảnh Việt Nam chiếm bao nhiêu phần trăm, và các bạn kiểm soát thế nào để không bị F1 cao giả do cùng giữ lỗi của model?"*

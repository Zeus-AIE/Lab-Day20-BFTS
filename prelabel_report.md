# BÁO CÁO ĐÁNH GIÁ PRE-LABEL (TASK 2)

**Nhóm:** `[Tên nhóm]` · **Ngày:** `[YYYY-MM-DD]`  
**Phụ trách tổng hợp:** Phan Lê Hoàng Phúc (`2A202603180`) · **Chạy model:** Trịnh Đức Mạnh (`2A202603167`) · **Reviewer kiểm:** Lã Thái Hòa (`2A202603069`)

---

## 1. Thông tin Model Pre-label (thử nghiệm trên cảnh Việt Nam)

| Hạng mục | Thông tin nhóm chọn | Hạn chế đặc thù trên cảnh Việt Nam |
|---|---|---|
| **Nguồn chạy** | `[Model nhóm tự chọn / Pre-label dự phòng của lớp]` | *Ghi rõ nếu dùng dự phòng của lớp* |
| **Model vạch làn / vùng chạy** | `[VD: YOLOP / CLRNet / UFLD / SegFormer / OneFormer]` | Hay sai khi vạch mờ, hẻm không vạch, xe máy che kín làn, đường ngập, ban đêm |
| **Model đèn / biển** | `[VD: YOLO COCO (chỉ traffic light & stop sign)]` | Không cho màu đèn, không biết nhóm biển VN, không đọc biển phụ, dễ nhầm đèn đếm ngược |
| **Clip đánh giá (20 frame)** | `c03` *(nên chọn 1 clip riêng có giao lộ đèn)* | Xem 10 track đầu tiên sau khi import vào CVAT |

---

## 2. Bảng Review 10 Track đầu tiên (chia 3 annotator đếm song song)

| Track ID | Lớp nhãn | Người review | Phân loại (`giữ` / `sửa` / `xoá`) | Số `ID switch` trước khi sửa | Lỗi model trên cảnh Việt Nam |
|---:|---|---|---|---|---|
| `#01` | `[VD: lane]` | Nguyễn Huy Vượng | `[giữ / sửa / xoá]` | `[0]` | `[VD: Xe máy che đứt vạch nên tách thành 2 track]` |
| `#02` | `[ ]` | Nguyễn Huy Vượng | `[ ]` | `[ ]` | `[ ]` |
| `#03` | `[ ]` | Nguyễn Huy Vượng | `[ ]` | `[ ]` | `[ ]` |
| `#04` | `[ ]` | Trịnh Đức Mạnh | `[ ]` | `[ ]` | `[ ]` |
| `#05` | `[ ]` | Trịnh Đức Mạnh | `[ ]` | `[ ]` | `[ ]` |
| `#06` | `[ ]` | Trịnh Đức Mạnh | `[ ]` | `[ ]` | `[ ]` |
| `#07` | `[ ]` | Nguyễn Thế Phách | `[ ]` | `[ ]` | `[ ]` |
| `#08` | `[ ]` | Nguyễn Thế Phách | `[ ]` | `[ ]` | `[ ]` |
| `#09` | `[ ]` | Nguyễn Thế Phách | `[ ]` | `[ ]` | `[ ]` |
| `#10` | `[ ]` | Nguyễn Thế Phách | `[ ]` | `[ ]` | `[ ]` |

---

## 3. Tổng hợp số liệu Pre-label Acceptance (`prelabel_acceptance`)

> **Lưu ý:** Tỉ lệ xoá (`delete`) hoặc bỏ sót (`missed`) cao trên cảnh Việt Nam (vạch mờ, xe máy che, biển VN) **là kết quả có giá trị thực tế**, hãy ghi đúng con số thay vì cố giữ sai (nếu để `sửa = 0%`, đồng thuận Round 1 sẽ cao ảo vì cùng giữ lỗi model).

| Chỉ số (theo track) | Số lượng | Tỉ lệ (%) trên 10 track review | Ghi chú |
|---|---:|---:|---|
| **Giữ (Accept)** | `[ ]` | `[ %]` | Đúng, không cần sửa hình vẽ hay thuộc tính |
| **Sửa (Edit)** | `[ ]` | `[ %]` | Phải chỉnh hình vẽ, thuộc tính hoặc nối ID |
| **Xoá (Delete)** | `[ ]` | `[ %]` | Sai lớp, nhầm đèn đếm ngược hoặc dính đối tượng cấm gán (xe/người) |
| **Bỏ sót (Missed)** | `[ ]` | `—` | Model không nhận ra, người phải vẽ tay thêm |
| **Tổng ID switch trước khi sửa** | `[ ]` | `—` | Tổng số lần track bị đổi/đứt ID trong 10 track đầu |

---

## 4. Ba chỗ model bỏ sót trên cảnh Việt Nam (đưa vào `edge_cases.csv`)

1. **Chỗ bỏ sót #1:** Clip `c03`, Frame `[fXX–fYY]`, Lớp `[ ]`: `[VD: Vạch làn mờ bị xe máy che lấp 40% → model không bắt được]`
2. **Chỗ bỏ sót #2:** Clip `c03`, Frame `[fXX–fYY]`, Lớp `[ ]`: `[VD: Biển báo Việt Nam ngoài tập COCO bị bỏ sót 100%]`
3. **Chỗ bỏ sót #3:** Clip `c03`, Frame `[fXX–fYY]`, Lớp `[ ]`: `[Mô tả ngắn]`

---

## 5. Quyết định dùng Pre-label cho Round 1 (2 dòng lý do có số liệu)

* **Quyết định:** `[Dùng pre-label cho các lớp: ... / Bỏ pre-label với lớp: ...]`
* **Lý do (kèm số liệu):** `[VD: Pre-label giữ/sửa được X/10 track (A% giữ + E% sửa) cho lớp vạch/đèn để tiết kiệm thời gian dựng khung thô, nhưng phải xoá D% nhãn sai và vẽ tay thêm M track biển/vạch mờ bị model bỏ sót.]`

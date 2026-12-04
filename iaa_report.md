# BÁO CÁO ĐỒNG THUẬN (`iaa_report.md` · v0 → v1)

**Nhóm:** `[Tên nhóm]` · **Overlap Clip (2 clip × 20 frame = 40 frame):** `c01` (`[giao lộ có đèn]`), `c02` (`[hẻm / vạch mờ]`)  
**Công cụ đo:** `[Script iaa_video trên 2 overlap clip / Tính tay 10 frame cách đều (5 frame mỗi clip)]`  
**Phụ trách:** Phan Lê Hoàng Phúc (`2A202603180`, R1) → Trịnh Đức Mạnh (`2A202603167`, R2)

> **Lưu ý khi đọc & so sánh:**
> * Khi điền tab **Bảng đồng thuận** trong Sheet lớp, bắt buộc ghi rõ **loại cảnh của 2 overlap clip** (`c01`, `c02`).
> * Không so trực tiếp F1 giữa hẻm ban đêm với đường lớn ban ngày; hãy so **v0 → v1 của chính nhóm mình**.

---

## 1. Kết quả IAA v0 (Round 1 — theo `guideline_v0`)

**3 người gán nhãn độc lập:** Nguyễn Huy Vượng (`vuong`), Trịnh Đức Mạnh (`manh`), Nguyễn Thế Phách (`phach`).

### 1A. Chỉ số theo từng cặp Annotator (v0 · trung bình trên `c01` & `c02`)
| Cặp so sánh (v0) | F1 (IoU ≥ 0,5) | Độ lệch đường vạch (px, chuẩn ≤ 5) | Cohen's Kappa thuộc tính (≥ 0,8 tốt) | ID Switch | Flicker |
|---|---:|---:|---:|---:|---:|
| **Vượng – Mạnh** | `[0,XX]` | `[X,X px]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Vượng – Phách** | `[0,XX]` | `[X,X px]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Mạnh – Phách** | `[0,XX]` | `[X,X px]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Trung bình toàn nhóm (v0)** | **`[0,XX]`** | **`[X,X px]`** | **`[0,XX]`** | **`[ ]`** | **`[ ]`** |

### 1B. Chỉ số theo từng Lớp nhãn (v0)
| Lớp nhãn | F1 (IoU ≥ 0,5) | Độ lệch vạch (px) | Kappa thuộc tính | ID Switch | Flicker | Chẩn đoán nhanh |
|---|---:|---:|---:|---:|---:|---|
| `lane` | `[0,XX]` | `[X,X px]` | `[0,XX]` | `[ ]` | `[ ]` | `[VD: Hay đổi ID khi xe máy che]` |
| `drivable` | `[0,XX]` | `—` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `traffic_light` | `[0,XX]` | `—` | `[0,XX]` | `[ ]` | `[ ]` | `[VD: F1 cao nhưng Kappa < 0,6]` |
| `traffic_sign` | `[0,XX]` | `—` | `[0,XX]` | `[ ]` | `[ ]` | `[ ]` |
| `[Lớp thứ 5]` | `[0,XX]` | `[ ]` | `[0,XX]` | `[ ]` | `[ ]` | `[ ]` |

### 1C. Ba chỗ đồng thuận thấp nhất ở v0 (Đưa vào Task 5 Triage)
1. **Điểm thấp #1:** Lớp `[ ]`, chỉ số `[ ]` tại `[c01 fXX–fYY]` — *Nguyên nhân sơ bộ:* `[ ]`
2. **Điểm thấp #2:** Lớp `[ ]`, chỉ số `[ ]` tại `[c02 fXX–fYY]` — *Nguyên nhân sơ bộ:* `[ ]`
3. **Điểm thấp #3:** Lớp `[ ]`, chỉ số `[ ]` tại `[c01/c02 fXX–fYY]` — *Nguyên nhân sơ bộ:* `[ ]`

---

## 2. Kết quả IAA v1 (Round 2 — sau đổi vai & cập nhật `guideline_v1`)

**3 người gán nhãn độc lập R2:** Lã Thái Hòa (`hoa`), Phan Lê Hoàng Phúc (`phuc`), Nguyễn Thế Phách (`phach`).

### 2A. Chỉ số theo từng cặp Annotator (v1 · trên `c01` & `c02`)
| Cặp so sánh (v1) | F1 (IoU ≥ 0,5) | Độ lệch đường vạch (px) | Cohen's Kappa thuộc tính | ID Switch | Flicker |
|---|---:|---:|---:|---:|---:|
| **Hòa – Phúc** | `[0,XX]` | `[X,X px]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Hòa – Phách** | `[0,XX]` | `[X,X px]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Phúc – Phách** | `[0,XX]` | `[X,X px]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Trung bình toàn nhóm (v1)** | **`[0,XX]`** | **`[X,X px]`** | **`[0,XX]`** | **`[ ]`** | **`[ ]`** |

### 2B. Bảng tiến bộ `v0 → v1` (dùng cho Slide 3 & Memo quyết định)
| Chỉ số (2 overlap clip `c01, c02`) | Trung bình v0 | Trung bình v1 | Chênh lệch (Δ) | Đạt ngưỡng? |
|---|---:|---:|---:|---|
| **F1 (IoU ≥ 0,5)** | `[0,XX]` | `[0,YY]` | `[+0,ZZ]` | `[Có / Chưa]` |
| **Độ lệch đường vạch (px)** | `[X,X]` | `[Y,Y]` | `[-Z,Z]` | `[Đạt ≤ 5 px / Chưa]` |
| **Cohen's Kappa thuộc tính** | `[0,XX]` | `[0,YY]` | `[+0,ZZ]` | `[Đạt ≥ 0,8 / 0,6–0,79 / < 0,6]` |
| **ID Switch** | `[A]` | `[B]` | `[-C]` | `[Giảm ...]` |
| **Flicker** | `[A]` | `[B]` | `[-C]` | `[Giảm ...]` |

---

## 3. So sánh với Team-Gold (`teamX_c01_gold.xml` & `teamX_c02_gold.xml` — Vượng chốt)

*Thang điểm chất lượng nhãn (13 điểm): `F1 ≤ 0,50` → **0đ** · `F1 ≥ 0,85` → **13đ** · ở giữa tính theo tỷ lệ.*

| Người gán nhãn (R2) | F1 vs `team-gold` | Kappa vs `team-gold` | ID Switch vs `team-gold` | Ghi chú |
|---|---:|---:|---:|---|
| **Lã Thái Hòa** | `[0,XX]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Phan Lê Hoàng Phúc** | `[0,XX]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Nguyễn Thế Phách** | `[0,XX]` | `[0,XX]` | `[ ]` | `[ ]` |
| **Trung bình vs Team-Gold** | **`[0,XX]`** | **`[0,XX]`** | **`[ ]`** | *Điểm F1 dự kiến:* `[X,X / 13]` |

---

## 4. Giải thích ý nghĩa số liệu (bắt buộc gắn số cụ thể để tránh trừ −5đ)

* **Hình học & đường vạch:** `[VD: Nhờ CR-01 chuẩn hóa cách nối vạch bị xe máy che, độ lệch đường vạch giảm từ 6,4 px xuống 3,8 px (đạt ≤ 5 px), F1 tăng từ 0,68 lên 0,83.]`
* **Thuộc tính & thời gian:** `[VD: Nhờ CR-02 tách đèn đếm ngược khỏi traffic_light, Cohen's kappa tăng từ 0,59 lên 0,84, ID switch giảm từ 7 xuống 2 và flicker giảm từ 4 xuống 0.]`
* **Cập nhật Sheet lớp:** Đã điền 1 dòng vào tab *Bảng đồng thuận* kèm loại cảnh của `c01, c02` lúc `[HH:MM]`.

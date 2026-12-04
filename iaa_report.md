# BÁO CÁO ĐỒNG THUẬN (`iaa_report.md` · v0 → v1)

**Nhóm:** `Nhóm 5 (AI20K K5)` · **Overlap Clip (2 clip × 20 frame = 40 frame):** `c01` (`giao lộ có đèn — Huế`), `c02` (`hẻm / vạch mờ — Đà Lạt`)  
**Công cụ đo:** `Script iaa_video trên 2 overlap clip` *(hoặc tính tay 10 frame cách đều nếu thiếu script)*  
**Phụ trách:** Phan Lê Hoàng Phúc (`2A202603180`, R1) → Trịnh Đức Mạnh (`2A202603167`, R2)

> **Lưu ý khi đọc & so sánh:**
> * Khi điền tab **Bảng đồng thuận** trong Sheet lớp, bắt buộc ghi rõ **loại cảnh của 2 overlap clip** (`c01: giao lộ có đèn`, `c02: hẻm / vạch mờ`).
> * Không so trực tiếp F1 giữa hẻm ban đêm với đường lớn ban ngày; hãy so **v0 → v1 của chính nhóm mình**.

---

## 1. Kết quả IAA v0 (Round 1 — theo `guideline_v0` · *Điền tại Task 4*)

**3 người gán nhãn độc lập:** Nguyễn Huy Vượng (`vuong`), Trịnh Đức Mạnh (`manh`), Nguyễn Thế Phách (`phach`).

### 1A. Chỉ số theo từng cặp Annotator (v0 · trung bình trên `c01` & `c02`)
| Cặp so sánh (v0) | F1 (IoU ≥ 0,5) | Độ lệch đường vạch (px, chuẩn ≤ 5) | Cohen's Kappa thuộc tính (≥ 0,8 tốt) | ID Switch | Flicker |
|---|---:|---:|---:|---:|---:|
| **Vượng – Mạnh** | `[Điền sau Task 4]` | `[ px]` | `[ ]` | `[ ]` | `[ ]` |
| **Vượng – Phách** | `[Điền sau Task 4]` | `[ px]` | `[ ]` | `[ ]` | `[ ]` |
| **Mạnh – Phách** | `[Điền sau Task 4]` | `[ px]` | `[ ]` | `[ ]` | `[ ]` |
| **Trung bình toàn nhóm (v0)** | **`[Điền sau Task 4]`** | **`[ px]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** |

### 1B. Chỉ số theo từng Lớp nhãn (v0 · *Điền tại Task 4*)
| Lớp nhãn | F1 (IoU ≥ 0,5) | Độ lệch vạch (px) | Kappa thuộc tính | ID Switch | Flicker | Chẩn đoán nhanh |
|---|---:|---:|---:|---:|---:|---|
| `drivable` | `[ ]` | `—` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `lane` | `[ ]` | `[ px]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `traffic_light` | `[ ]` | `—` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `traffic_sign` | `[ ]` | `—` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `crosswalk` | `[ ]` | `—` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

### 1C. Ba chỗ đồng thuận thấp nhất ở v0 (Đưa vào Task 5 Triage)
1. **Điểm thấp #1:** Lớp `[ ]`, chỉ số `[ ]` tại `[c01 fXX–fYY]` — *Nguyên nhân sơ bộ:* `[ ]`
2. **Điểm thấp #2:** Lớp `[ ]`, chỉ số `[ ]` tại `[c02 fXX–fYY]` — *Nguyên nhân sơ bộ:* `[ ]`
3. **Điểm thấp #3:** Lớp `[ ]`, chỉ số `[ ]` tại `[c01/c02 fXX–fYY]` — *Nguyên nhân sơ bộ:* `[ ]`

---

## 2. Kết quả IAA v1 (Round 2 — sau đổi vai & cập nhật `guideline_v1` · *Điền tại Task 6*)

**3 người gán nhãn độc lập R2:** Lã Thái Hòa (`hoa`), Phan Lê Hoàng Phúc (`phuc`), Nguyễn Thế Phách (`phach`).

### 2A. Chỉ số theo từng cặp Annotator (v1 · trên `c01` & `c02`)
| Cặp so sánh (v1) | F1 (IoU ≥ 0,5) | Độ lệch đường vạch (px) | Cohen's Kappa thuộc tính | ID Switch | Flicker |
|---|---:|---:|---:|---:|---:|
| **Hòa – Phúc** | `[Điền sau Task 6]` | `[ px]` | `[ ]` | `[ ]` | `[ ]` |
| **Hòa – Phách** | `[Điền sau Task 6]` | `[ px]` | `[ ]` | `[ ]` | `[ ]` |
| **Phúc – Phách** | `[Điền sau Task 6]` | `[ px]` | `[ ]` | `[ ]` | `[ ]` |
| **Trung bình toàn nhóm (v1)** | **`[Điền sau Task 6]`** | **`[ px]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** |

### 2B. Bảng tiến bộ `v0 → v1` (dùng cho Slide 3 & Memo quyết định)
| Chỉ số (2 overlap clip `c01, c02`) | Trung bình v0 | Trung bình v1 | Chênh lệch (Δ) | Đạt ngưỡng? |
|---|---:|---:|---:|---|
| **F1 (IoU ≥ 0,5)** | `[ ]` | `[ ]` | `[ ]` | `[Có / Chưa]` |
| **Độ lệch đường vạch (px)** | `[ ]` | `[ ]` | `[ ]` | `[Đạt ≤ 5 px / Chưa]` |
| **Cohen's Kappa thuộc tính** | `[ ]` | `[ ]` | `[ ]` | `[Đạt ≥ 0,8 / 0,6–0,79 / < 0,6]` |
| **ID Switch** | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **Flicker** | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

---

## 3. So sánh với Team-Gold (`team5_c01_gold.xml` & `team5_c02_gold.xml` — Vượng chốt)

*Thang điểm chất lượng nhãn (13 điểm): `F1 ≤ 0,50` → **0đ** · `F1 ≥ 0,85` → **13đ** · ở giữa tính theo tỷ lệ.*

| Người gán nhãn (R2) | F1 vs `team-gold` | Kappa vs `team-gold` | ID Switch vs `team-gold` | Ghi chú |
|---|---:|---:|---:|---|
| **Lã Thái Hòa** | `[Điền sau Task 6]` | `[ ]` | `[ ]` | `[ ]` |
| **Phan Lê Hoàng Phúc** | `[Điền sau Task 6]` | `[ ]` | `[ ]` | `[ ]` |
| **Nguyễn Thế Phách** | `[Điền sau Task 6]` | `[ ]` | `[ ]` | `[ ]` |
| **Trung bình vs Team-Gold** | **`[Điền sau Task 6]`** | **`[ ]`** | **`[ ]`** | *Điểm F1 dự kiến:* `[ / 13]` |

---

## 4. Giải thích ý nghĩa số liệu (bắt buộc gắn số cụ thể để tránh trừ −5đ)

* **Hình học & đường vạch:** `[Điền sau Task 6 dựa trên kết quả đo thực tế của nhóm]`
* **Thuộc tính & thời gian:** `[Điền sau Task 6 dựa trên kết quả đo thực tế của nhóm]`
* **Cập nhật Sheet lớp:** Đã điền 1 dòng vào tab *Bảng đồng thuận* kèm loại cảnh của `c01` (`giao lộ có đèn`), `c02` (`hẻm / vạch mờ`) lúc `[HH:MM]`.

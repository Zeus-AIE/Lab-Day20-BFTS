# BÁO CÁO ĐỒNG THUẬN (`iaa_report.md` · v0 → v1)

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Overlap Clip (2 clip × 20 frame = 40 frame):** `c01` (`giao lộ có đèn — Huế`), `c02` (`hẻm / vạch mờ — Đà Lạt`)  
**Công cụ đo:** `Script iaa_video trên 2 overlap clip` *(hoặc tính tay 10 frame cách đều nếu thiếu script)*  
**Phụ trách:** Phan Lê Hoàng Phúc (`2A202603180`, R1) → Trịnh Đức Mạnh (`2A202603167`, R2)

> **Lưu ý khi đọc & so sánh:**
> * Luôn ghi rõ **loại cảnh của 2 overlap clip** (`c01: giao lộ có đèn`, `c02: hẻm / vạch mờ`) khi phân tích kết quả.
> * Tập trung so sánh mức cải thiện **v0 → v1 của chính nhóm BFTS** trên cùng 2 clip overlap.

---

## 1. Kết quả IAA v0 (Round 1 — theo `guideline_v0` · *Điền tại Task 4*)

**3 người gán nhãn độc lập:** Nguyễn Huy Vượng (`vuong`), Trịnh Đức Mạnh (`manh`), Nguyễn Thế Phách (`phach`).

### 1A. Chỉ số theo từng cặp Annotator (v0 · trung bình trên `c01` & `c02`)
| Cặp so sánh (v0) | F1 (IoU ≥ 0,5) | Độ lệch đường vạch (px, chuẩn ≤ 5) | Cohen's Kappa thuộc tính (≥ 0,8 tốt) | ID Switch | Flicker |
|---|---:|---:|---:|---:|---:|
| **Vượng – Mạnh** | `0,965` *(cảnh báo giữ nguyên pre-label)* | `0,05 px` | `1,000` | `0` | `4 (1,19%)` |
| **Vượng – Phách** | `0,244` | `3,81 px` | `0,659` | `0` | `2 (0,61%)` |
| **Mạnh – Phách** | `0,359` | `3,81 px` | `0,664` | `0` | `2 (0,65%)` |
| **Trung bình toàn nhóm (v0)** | **`0,523`** | **`2,55 px`** | **`0,775`** | **`0`** | **`0,81%`** |

### 1B. Chỉ số theo từng Lớp nhãn (v0 · *Điền tại Task 4*)
| Lớp nhãn | F1 (IoU ≥ 0,5) | Độ lệch vạch (px) | Kappa thuộc tính | ID Switch | Flicker | Chẩn đoán nhanh |
|---|---:|---:|---:|---:|---:|---|
| `drivable` | `0,517` | `—` | `1,000` | `0` | `0` | Vượng/Mạnh giữ polygon pre-label, Phách vẽ gọn lại ở `c02` nên IoU không đạt `0,5` (`F1 c02 = 0,011` với Vượng) |
| `lane` | `0,500` | `1,93 px` | `0,661` | `0` | `0` | Khác biệt số lượng vạch vẽ (`c01`: 5 track vs 2 track) và thuộc tính `style/color` |
| `road_curb` | `0,449` | `2,18 px` | `0,500` | `0` | `0,81% (c02)` | F1 thấp nhất: Vượng/Mạnh tách `4–7` đoạn bó vỉa, Phách gộp thành `1` track dài |
| `stop_line` | `1,000` | `1,62 px` | `0,333` | `0` | `0` | Hình học khớp hoàn toàn (`F1=1,000`), nhưng bất đồng thuộc tính `occluded` (`Kappa=0,333`) |

### 1C. Ba chỗ đồng thuận thấp nhất ở v0 (Đưa vào Task 5 Triage)
1. **Điểm thấp #1:** Lớp `road_curb`, chỉ số `F1 = 0,449` (`Kappa = 0,500`) tại `c01 f00–f19` & `c02 f00–f19` — *Nguyên nhân sơ bộ:* Vượng/Mạnh giữ `4–7` track bó vỉa rời rạc từ pre-label, trong khi Phách gộp/chỉ vẽ `1` track chính (Loại B — cần chuẩn hóa quy tắc ngắt/nối `road_curb` khi qua ngã rẽ hoặc xe đỗ).
2. **Điểm thấp #2:** Lớp `drivable` & `lane`, chỉ số `F1 Vượng–Phách = 0,011` (`c02`) & `F1 lớp lane = 0,500` tại `c02 f00–f19` — *Nguyên nhân sơ bộ:* Phố vạch mờ `c02` khiến biên `drivable` và việc có vẽ vạch đứt/mờ hay không bị hiểu theo 2 cách; đồng thời cặp `Vượng–Mạnh` có `F1 = 0,965` (dấu hiệu ít chỉnh sửa so với pre-label).
3. **Điểm thấp #3:** Lớp `stop_line`, chỉ số `Kappa = 0,333` (dù `F1 = 1,000`) tại `c01 f00–f19` — *Nguyên nhân sơ bộ:* Khớp vị trí vạch dừng nhưng khác nhau khi bật/tắt cờ `occluded` lúc xe máy/ô tô đi ngang qua vạch (Loại B — cần chốt ngưỡng % che khuất để bật `occluded`).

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

### 2B. Bảng tiến bộ `v0 → v1` (dùng cho `decision.md`)
| Chỉ số (2 overlap clip `c01, c02`) | Trung bình v0 | Trung bình v1 | Chênh lệch (Δ) | Đạt ngưỡng? |
|---|---:|---:|---:|---|
| **F1 (IoU ≥ 0,5)** | `[ ]` | `[ ]` | `[ ]` | `[Có / Chưa]` |
| **Độ lệch đường vạch (px)** | `[ ]` | `[ ]` | `[ ]` | `[Đạt ≤ 5 px / Chưa]` |
| **Cohen's Kappa thuộc tính** | `[ ]` | `[ ]` | `[ ]` | `[Đạt ≥ 0,8 / 0,6–0,79 / < 0,6]` |
| **ID Switch** | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **Flicker** | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

---

## 3. So sánh với Team-Gold (`bfts_c01_gold.xml` & `bfts_c02_gold.xml` — Vượng chốt)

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

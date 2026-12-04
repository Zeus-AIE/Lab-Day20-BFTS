# BÁO CÁO ĐỒNG THUẬN (`iaa_report.md` · v0 → v1)

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Overlap Clip (2 clip × 20 frame = 40 frame):** `c01` (`giao lộ có đèn — Huế`), `c02` (`hẻm / vạch mờ — Phố Hải Phòng, Đà Nẵng`)  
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

### 2A. Chỉ số theo từng cặp Annotator (v1 · trung bình trên `c01` & `c02`)
| Cặp so sánh (v1) | F1 (IoU ≥ 0,5) | Độ lệch đường vạch (px) | Cohen's Kappa thuộc tính | ID Switch | Flicker |
|---|---:|---:|---:|---:|---:|
| **Hòa – Phúc** | `0,921` *(c01=0,969 · c02=0,873)* | `1,16 px` | `0,922` | `0` | `0 (0,00%)` |
| **Hòa – Phách** | `0,916` *(c01=0,951 · c02=0,881)* | `1,39 px` | `0,968` | `0` | `0 (0,00%)` |
| **Phúc – Phách** | `0,946` *(c01=0,938 · c02=0,954)* | `1,03 px` | `0,925` | `0` | `0 (0,00%)` |
| **Trung bình toàn nhóm (v1)** | **`0,928`** | **`1,19 px`** | **`0,938`** | **`0`** | **`0,00%`** |

*(Theo từng lớp ở v1: `drivable F1=1,000 / Kappa=1,000` · `lane F1=0,961 / 1,19 px / Kappa=0,873` · `road_curb F1=0,861 / 1,58 px / Kappa=0,884` · `stop_line F1=1,000 / 1,49 px / Kappa=0,816`.)*

### 2B. Bảng tiến bộ `v0 → v1` (dùng cho `decision.md`)
| Chỉ số (2 overlap clip `c01, c02`) | Trung bình v0 | Trung bình v1 | Chênh lệch (Δ) | Đạt ngưỡng? |
|---|---:|---:|---:|---|
| **F1 (IoU ≥ 0,5)** | `0,523` | `0,928` | **`+0,405`** | **Đạt** *(vượt chuẩn ≥ 0,85; an toàn < 0,95)* |
| **Độ lệch đường vạch (px)** | `2,55 px` | `1,19 px` | **`−1,36 px`** | **Đạt ≤ 5 px** |
| **Cohen's Kappa thuộc tính** | `0,775` | `0,938` | **`+0,163`** | **Đạt ≥ 0,80** *(mọi lớp đều ≥ 0,816)* |
| **ID Switch** | `0` | `0` | `0` | **Đạt (0 chuyển ID)** |
| **Flicker** | `0,81%` *(8 ca)* | `0,00%` *(0 ca)* | **`−0,81%`** | **Đạt (0 flicker)** |

---

## 3. So sánh với Team-Gold (`bfts_c01_gold.xml` & `bfts_c02_gold.xml` — Vượng chốt)

*Thang điểm chất lượng nhãn (13 điểm): `F1 ≤ 0,50` → **0đ** · `F1 ≥ 0,85` → **13đ** · ở giữa tính theo tỷ lệ.*

| Người gán nhãn (R2) | F1 vs `team-gold` | Kappa vs `team-gold` | ID Switch vs `team-gold` | Ghi chú |
|---|---:|---:|---:|---|
| **Lã Thái Hòa** | `0,945` *(c01=0,990 · c02=0,901)* | `0,978` | `0` | **13,0 / 13,0đ** — bám sát chuẩn cả 2 cảnh |
| **Phan Lê Hoàng Phúc** | `0,976` *(c01=0,979 · c02=0,974)* | `0,949` | `0` | **13,0 / 13,0đ** — đầy đủ bó vỉa & vạch tim vàng |
| **Nguyễn Thế Phách** | `0,971` *(c01=0,961 · c02=0,981)* | `0,980` | `0` | **13,0 / 13,0đ** — đã sửa xong màu sơn `c01` & bó vỉa `c02` |
| **Trung bình vs Team-Gold** | **`0,964`** | **`0,969`** | **`0`** | *Điểm F1 thực tế:* **`13,0 / 13`** |

---

## 4. Giải thích ý nghĩa số liệu (gắn số liệu cụ thể kiểm chứng bởi `iaa_video.py` & `gold_compare.py`)

* **Hình học & đường vạch:** Nhờ áp dụng `CR-BFTS-01` (chuẩn hóa biên `drivable` sát 2 bó vỉa trên phố vạch mờ `c02` và vạch tim `dashed/yellow`) cùng `CR-BFTS-02` (xóa mảnh nhiễu `≤ 2` frame và gộp liên tục `road_curb` mỗi bên lề), đồng thuận `F1` toàn nhóm tăng mạnh **`+0,405`** (từ **`0,523`** ở `v0` lên **`0,928`** ở `v1`, trong đó `drivable` tăng `0,517 → 1,000`, `road_curb` tăng `0,449 → 0,861`, `lane` tăng `0,500 → 0,961`), đồng thời độ lệch vạch trung bình giảm hơn một nửa từ **`2,55 px`** xuống **`1,19 px`** (tốt hơn 4 lần ngưỡng `≤ 5 px`). Cả 3 cặp Round 2 giữ mức `F1` chân thực `0,916–0,946` (`< 0,95`), tránh bẫy "đồng thuận cao giả" như cặp Vượng–Mạnh ở `v0` (`0,965`), và đạt **`F1 = 0,964`** so với `team-gold` (**`13,0/13`** điểm).
* **Thuộc tính & thời gian:** Sau khi chốt `CR-BFTS-03` quy định rõ chỉ bật `occluded = true` khi xe/người đè trực tiếp lên `stop_line` (`≥ 2` frame liên tiếp) và đồng bộ 100% giữa thuộc tính với thẻ XML `occluded`, chỉ số `Cohen's Kappa` tăng từ **`0,775 → 0,938`** (riêng `stop_line` tăng vọt từ **`0,333 → 0,816`** và `road_curb` từ **`0,500 → 0,884`**). Tổng `ID switch` duy trì **`0`** và tỷ lệ `flicker` giảm tuyệt đối từ **`0,81%`** (`8` ca ở `v0`) về **`0,00%`** (`0` ca ở `v1`).

# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v1

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Phiên bản:** `v1` (cập nhật từ `v0` sau Triage IAA v0) · **Ngày:** `2026-12-05`  
**Dữ liệu áp dụng:** 10 clip 4K góc thẳng Việt Nam × 20 frame (`c01, c02` overlap; `c03..c10` riêng) = **200 frame**  
**Chuyển giao R1→R2:** Phan Lê Hoàng Phúc (`2A202603180`) → Trịnh Đức Mạnh (`2A202603167`) · **Reviewer R2:** Nguyễn Huy Vượng (`2A202603133`)

> **NGUYÊN TẮC CẬP NHẬT v1:** Toàn bộ 3 điều chỉnh quy tắc từ `v0` sang `v1` đều xuất phát từ bằng chứng bất đồng IAA v0 (`F1 TB = 0,523`, `Kappa = 0,775`), đã lập thành 3 phiếu **`CR-BFTS-01..03`** (`Approve` 3/3) trong `cr_forms_draft.md` và ghi vết đầy đủ tại `changelog.md`.

---

## 1. Bốn lớp cốt lõi (chốt từ Road v2.0)

*Cấm gán xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp.*

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc | Cập nhật chính thức ở v1 (`CR-BFTS`) |
|---:|---|---|---|---|
| 1 | `drivable` | Polygon | `occluded` | `CR-BFTS-01`: Trên phố vạch mờ (`c02, c07`), vẽ biên sát chân bó vỉa 2 bên và cắt gọn quanh xe/người đỗ lề. |
| 2 | `lane` | Polyline | `style`, `color`, `occluded` | `CR-BFTS-01`: Giữ ID khi khuất `≤ 5` frame thẳng hàng (`≤ 8 px`); vạch tim vàng đứt mờ (`c02`) gán `1` track `dashed / yellow`. |
| 3 | `road_curb` | Polyline | `occluded` | `CR-BFTS-02`: Xóa mẩu `≤ 2` frame; gộp thành `1` Track ID liên tục mỗi bên lề, nối qua xe đỗ nếu che `≤ 30%` (+ `occluded=true`). |
| 4 | `stop_line` | Polyline | `occluded` | `CR-BFTS-03`: Giữ `1` Track ID duy nhất xuyên suốt bề rộng làn (`che ≤ 50%`); chỉ bật `occluded=true` tại frame có xe/người đè vạch. |

---

## 2. Vùng không gán (đã bổ sung từ lỗi dữ liệu Loại D)

* **Giữ nguyên từ v0:** Toàn bộ 10 clip đã lọc góc thẳng 4K (0 fisheye, 0 HUD, 0 gương, 0 watermark); không vẽ mảnh vỡ `< 2.500 px²` sau cột biển báo hay hàng xe đỗ kín; không gán vạch qua đường ngựa vằn (`crosswalk`) thành `lane` hay `stop_line`.
* **Bổ sung chính thức sau Triage (`EC-05`, Loại D — đã ghi `sources.csv`):**
  * **Ánh đèn cao áp vàng & lóa pha ban đêm (`c09`):** Vùng mặt đường bị chói lóa mất hoàn toàn dấu vết sơn không đoán mù; mọi vạch trắng thực tế dưới ánh đèn vàng vẫn bắt buộc gán `color = white` (không gán nhầm `yellow`).
  * **Bóng râm dày dưới cầu vượt & tán cây (`c06`):** Phần bó vỉa chìm hoàn toàn trong bóng đen quá 30% dài đoạn chỉ giữ nếu thấy rõ 2 đầu, phần mất dấu ở rìa xa không vẽ đoán.

---

## 3. Năm quy tắc Video Tracking (hiệu chỉnh bản v1)

1. **Giữ ID xuyên suốt (`QCV-21` · `CR-BFTS-02`):** Mỗi đối tượng vật lý = **1 Track ID duy nhất** suốt clip; bắt buộc gộp các đoạn `road_curb` / `lane` cùng tuyến bị pre-label tách mảnh và xóa mọi mẩu nhiễu `≤ 2` frame.
2. **Che khuất bởi xe máy/ô tô (`QCV-24` · `CR-BFTS-01, 02, 03`):**
   * `lane`: giữ ID + `occluded = true` khi xe che `≤ 5` frame và thẳng hàng `≤ 8 px`.
   * `road_curb`: nối xuyên sau xe đỗ + `occluded = true` khi thấy 2 đầu & khoảng che `≤ 30%`; vượt `> 30%` thì bật `outside = true` và mở track mới.
   * `stop_line`: giữ `1` track nối qua phần che `≤ 50%`, chỉ bật `occluded = true` theo chuỗi frame liên tục có xe/người đè trực tiếp lên vạch.
3. **Mở track mới (`QCV-24`):** Tại frame đầu tiên vạch/bó vỉa đạt chiều dài tối thiểu **`20 px`** (tồn tại `≥ 3` frame liên tiếp) hoặc `drivable` đạt diện tích **`≥ 2.500 px²`**.
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay tại frame tiếp theo khi vật rời khung; không để đỉnh vẽ kẹt ở mép ảnh.
5. **Thuộc tính & Độ mượt (`QCV-22`, `QCV-23`):** Tuyệt đối **0 flicker** (`style`, `color`, `occluded` giữ nguyên trạng thái liên tục ít nhất 2 frame); độ lệch vạch ≤ **5 px**; không giật **> 10 px** giữa 2 frame liền kề; đồng bộ 100% giữa thẻ XML `occluded="0/1"` và thuộc tính `occluded`.

---

## 4. Bảng tổng hợp quy tắc mới đã chốt nội bộ (`Approve` 3/3)

| Mã CR | Mã ca | Lớp áp dụng | Quy tắc v1 kiểm tra được | Ảnh hưởng Round 2 (`c01, c02`) |
|---|---|---|---|---|
| `CR-BFTS-01` | `EC-01, EC-04` | `lane`, `drivable` | Giữ ID `lane` khuất `≤ 5f` (`≤ 8 px`); `c02` vẽ `drivable` sát 2 bó vỉa & gán tim vàng `dashed/yellow` | Đồng bộ 3–4 track `lane` + 2 `drivable` ở `c01, c02` |
| `CR-BFTS-02` | `EC-02` | `road_curb` | Xóa nhiễu `≤ 2f`; gộp mỗi bên lề còn 1 Track ID, nối qua xe đỗ `≤ 30%` (+ `occluded=true`) | Gộp 11 mảnh pre-label về 2–3 track/clip |
| `CR-BFTS-03` | `EC-03` | `stop_line` | 1 track duy nhất (`che ≤ 50%`); chỉ bật `occluded=true` khi có xe/người đè vạch | Chuẩn hóa 20 frame `stop_line` trên `c01` |

---

## 5. Ca còn tồn đọng chưa thống nhất (liên kết quy tắc `Hold`)

* **Không còn ca tồn đọng:** Cả 3 phiếu `CR-BFTS-01..03` đã được 5/5 thành viên thống nhất **`Approve`**, ca Loại A (`EC-06`) đã sửa trực tiếp và ca Loại D (`EC-05`) đã ghi vào `sources.csv` + mục 2 ở trên.

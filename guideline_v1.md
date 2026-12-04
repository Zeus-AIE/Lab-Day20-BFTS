# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v1

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Phiên bản:** `v1` (cập nhật từ `v0`) · **Ngày:** `2026-12-04` · **Cơ sở:** Guideline Road v2.0  
**Dữ liệu áp dụng:** 10 clip 4K góc thẳng Việt Nam × 20 frame (`c01, c02` overlap; `c03..c10` riêng) = **200 frame**  
**Chuyển giao R1→R2:** Phan Lê Hoàng Phúc (`2A202603180`) → Trịnh Đức Mạnh (`2A202603167`) · **Reviewer R2:** Nguyễn Huy Vượng (`2A202603133`)

> **NGUYÊN TẮC CẬP NHẬT v1:** Mọi điều chỉnh quy tắc từ `v0` sang `v1` đều phải có **Phiếu đề xuất nội bộ (`CR-BFTS-XX`)** đã được cả nhóm thống nhất chốt trong `cr_forms_draft.md` và ghi vết đầy đủ tại `changelog.md` (cùng phần bổ sung **vùng không gán** cho lỗi dữ liệu Loại D). Không sửa miệng thiếu ghi nhận.

---

## 1. Bốn lớp cốt lõi (chốt từ Road v2.0)

*Cấm gán xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp.*

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc | Ghi chú cập nhật ở v1 |
|---:|---|---|---|---|
| 1 | `drivable` | Polygon | `occluded` | `[Giữ nguyên từ v0 / Cập nhật theo CR-BFTS-XX sau Triage]` |
| 2 | `lane` | Polyline | `style`, `color`, `occluded` | `[Cập nhật ngưỡng nối track / chuẩn màu vạch đêm theo CR-BFTS-01]` |
| 3 | `road_curb` | Polyline | `occluded` | `[Chốt quy tắc bó vỉa bị xe đỗ dọc vỉa hè che theo CR-BFTS-02]` |
| 4 | `stop_line` | Polyline | `occluded` | `[Chốt quy tắc nối vạch dừng bị SUV/xe máy chắn giữa theo CR-BFTS-03]` |

---

## 2. Vùng không gán (đã bổ sung từ lỗi dữ liệu Loại D)

* **Giữ nguyên từ v0:** Toàn bộ 10 clip đã được lọc góc thẳng 4K (không fisheye, không HUD, không gương xe, không watermark); không đoán mù vạch sơn trong vùng lóa đèn pha ban đêm (`c09`) hoặc bóng râm dày dưới cầu vượt (`c06`); không vẽ mảnh vỡ `< 2.500 px²` sau cột biển báo hay xe đỗ kín.
* **Bổ sung thêm sau Triage (Loại D — đã ghi `sources.csv`):** `[Điền bổ sung hoặc ghi "Không phát sinh vùng mới ngoài lóa đèn pha c09 & bóng râm c06"]`

---

## 3. Năm quy tắc Video Tracking (đã hiệu chỉnh theo v1)

1. **Giữ ID xuyên suốt (`QCV-21`):** 1 vật thể = 1 Track ID qua toàn bộ 20 frame; không gộp 2 vật thể vào 1 ID. `[Gắn CR-BFTS-XX nếu sửa]`
2. **Che khuất bởi xe máy/ô tô (`QCV-24`):** Giữ ID + `occluded = true` khi khuất **≤ 4 frame**; vượt ngưỡng hoặc không chắc chắn thì ngắt `outside = true` và mở track mới. `[Gắn CR-BFTS-XX nếu sửa]`
3. **Mở track mới (`QCV-24`):** Tại frame đầu tiên vật đạt chiều dài tối thiểu **`20 px`** (polyline) hoặc diện tích **`≥ 2.500 px²`** (`drivable`). `[Gắn CR-BFTS-XX nếu sửa]`
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay khi rời khung. `[Gắn CR-BFTS-XX nếu sửa]`
5. **Thuộc tính & Độ mượt (`QCV-22`, `QCV-23`):** Không flicker `style`/`color` trên `lane` (giữ đúng `white` trên `c09` dù đèn đường vàng); độ lệch vạch ≤ **5 px**; không giật **> 10 px** giữa 2 frame liền kề. `[Gắn CR-BFTS-XX nếu sửa]`

---

## 4. Quy tắc mới bổ sung đã chốt nội bộ nhóm (`Approve`)

| Mã CR | Mã ca (`edge_cases.csv`) | Lớp áp dụng | Quy tắc cụ thể, kiểm tra được trong v1 | Ảnh hưởng Round 2 (`c01, c02`) |
|---|---|---|---|---|
| `[CR-BFTS-01]` | `EC-01` | `lane` | `[Điền nguyên văn quy tắc nhóm đã thống nhất chốt]` | `[Sửa ... track trên c01, c02]` |
| `[CR-BFTS-02]` | `EC-02` | `road_curb` | `[Điền nguyên văn quy tắc nhóm đã thống nhất chốt]` | `[Sửa ... track trên c02]` |
| `[CR-BFTS-03]` | `EC-03` | `stop_line` | `[Điền nguyên văn quy tắc nhóm đã thống nhất chốt]` | `[Sửa ... track trên c01]` |

---

## 5. Ca còn tồn đọng chưa thống nhất (liên kết quy tắc `Hold`)

* `[Ghi "Không còn ca tồn đọng" nếu mọi CR đã được nhóm thống nhất chốt; nếu còn ca chưa rõ cần xử lý tiếp, ghi rõ mã CR để đánh dấu Hold trong decision.md.]`

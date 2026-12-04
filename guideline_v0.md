# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v0

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Phiên bản:** `v0` · **Ngày:** `2026-12-04` · **Cơ sở:** Guideline Road v2.0  
**Dữ liệu:** 10 clip 4K góc thẳng Việt Nam (`c01..c10`) × 20 frame (`1280×720`) = **200 frame** (`c01, c02` overlap)  
**Guideline Owner (R1):** Phan Lê Hoàng Phúc (`2A202603180`) · **Reviewer (R1):** Lã Thái Hòa (`2A202603069`)

> **PHẠM VI CẤM GÁN:** Tuyệt đối **KHÔNG gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các đối tượng này che phần tử đường, bật thuộc tính `occluded = true` cho phần tử đường đó.

## 1. Bốn lớp cốt lõi đã chọn & Lý do loại trừ (từ 9 lớp Road v2.0)

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc | Lý do chọn theo 10 clip thực tế của Nhóm BFTS |
|---:|---|---|---|---|
| 1 | `drivable` | Polygon | `occluded` | Có ở **10/10 clip**, cốt lõi cho cảnh phố vạch mờ (`c02, c07`), giao lộ (`c01, c03, c06`) và ban đêm (`c09`) |
| 2 | `lane` | Polyline | `style`, `color`, `occluded` | Có ở **10/10 clip** (đủ trắng/vàng, nét đứt/liền), đo độ lệch (`≤ 5 px`), `Kappa` (`style/color`) & `ID switch` |
| 3 | `road_curb` | Polyline | `occluded` | Có ở **10/10 clip** (bó vỉa đá, bê tông, sơn đỏ-trắng `c03, c06, c08`, cầu `c04`), định ranh giới mặt đường rõ |
| 4 | `stop_line` | Polyline | `occluded` | Nổi bật tại **4/10 clip** giao lộ (`c01` overlap, `c03`, `c06` ngày & `c09` đêm), tách rõ vạch dừng ngang khỏi `lane` |

*Lý do loại 5 lớp còn lại:* Tập trung 100% vào nhóm **hình học mặt đường (Road Geometry & Surface)** để đồng nhất mô hình pre-label (`SAM 3 + YOLOP + Mask2Former`) và đạt tốc độ/độ chính xác cao; loại `traffic_light`, `traffic_sign`, `crosswalk`, `road_arrow`, `road_text` để tránh phân tán sang nhãn khung hộp (box) và ký hiệu phụ.

## 2. Vùng không gán (cụ thể trên dữ liệu Nhóm BFTS)

* **Lóa đèn pha, bóng râm & rìa mép khung (`c06`, `c09`):** Đã loại bỏ hoàn toàn các video bị cong fisheye, HUD, gương chiếu hậu và watermark. Với vùng phản chiếu đèn pha quá chói trên mặt đường ban đêm (`c09`) hoặc bóng đổ tối sâu dưới cầu vượt/tán cây (`c06`), **không đoán mù** vạch sơn không nhìn thấy dấu vết.
* **Rìa xa & vùng vỡ vụn sau vật cản:** Không vẽ các mảnh `drivable` / `road_curb` vỡ vụn `< 2.500 px²` sau cột biển báo hoặc sau hàng xe đỗ kín vỉa hè (`c02, c07`); không gán vạch qua đường ngựa vằn (`crosswalk`) thành `lane` hay `stop_line`.

## 3. Năm quy tắc bắt buộc cho Video Tracking (20 frame / clip)

1. **Giữ nguyên ID (`QCV-21`):** Mỗi vùng `drivable`, vạch `lane`, mép `road_curb`, vạch dừng `stop_line` giữ **1 Track ID duy nhất** suốt 20 frame; cấm gộp 2 vật thể vào 1 ID.
2. **Che khuất bởi xe máy/ô tô (`QCV-24`):** Bị che **≤ 4 frame** và chắc chắn cùng vạch/mép đường → giữ ID cũ, bật `occluded = true`. Che **> 4 frame** hoặc mất dấu → bật `outside = true`, mở track mới và ghi vào `edge_cases.csv`.
3. **Mở track mới (`QCV-24`):** Tạo track tại frame đầu tiên vạch/bó vỉa đạt chiều dài tối thiểu **`20 px`** (polyline) hoặc diện tích **`≥ 2.500 px²`** (`drivable`).
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay tại frame vật thể rời khung hình; không để đỉnh vẽ kẹt ở mép ảnh.
5. **Thuộc tính & Nội suy mượt (`QCV-22`, `QCV-23`):** Giữ ổn định `style`/`color` của `lane` (cấm flicker, kể cả dưới đèn vàng ban đêm `c09`). Vẽ tại keyframe (cách 4–5 frame) rồi để CVAT nội suy; độ lệch vạch **≤ 5 px**, không giật **> 10 px** giữa 2 frame liền kề.

## 4. Các ca còn chưa rõ cần kiểm chứng khi gán Pilot (`edge_cases.csv`)

| Mã | Clip + Frame | Lớp | Hai cách hiểu đang phân vân | Hướng gán tạm ở v0 |
|---|---|---|---|---|
| `EC-01` | `c01 f01–f20` | `lane` | Vạch bị xe máy che 3–5 frame liên tiếp giữ ID hay cắt track mới | Tạm giữ ID + `occluded=true` nếu khuất `≤ 4` frame |
| `EC-02` | `c02, c07` | `road_curb` | Hàng xe đỗ dọc vỉa hè phố nội đô: nối ước lượng xuyên sau xe hay ngắt | Tạm chỉ vẽ đoạn thấy chân bó vỉa, bật `occluded=true` nếu che ngắn |
| `EC-03` | `c01, c03` | `stop_line` | Vạch dừng bị ô tô SUV/xe máy chắn ngang giữa làn: vẽ 1 track hay tách 2 | Tạm nối thành 1 polyline xuyên suốt + `occluded=true` |
| `EC-04` | `c02, c09` | `lane` | Vạch tim vàng đứt mờ (`c02`) & vạch trắng bị đèn vàng ám màu (`c09`) | Tạm gán đúng màu gốc thực tế (`yellow` ở `c02`, `white` ở `c09`) |

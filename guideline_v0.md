# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v0

**Nhóm:** `Nhóm BFTS (AI20K K5)` · **Phiên bản:** `v0` · **Ngày:** `2026-12-04` · **Cơ sở:** Guideline Road v2.0  
**Dữ liệu:** 10 clip Việt Nam (`c01..c10`) × 20 frame (4 s @ 5 fps, `1280×720`) = **200 frame** (`c01, c02` overlap)  
**Guideline Owner (R1):** Phan Lê Hoàng Phúc (`2A202603180`) · **Reviewer (R1):** Lã Thái Hòa (`2A202603069`)

> **PHẠM VI CẤM GÁN:** Tuyệt đối **KHÔNG gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các đối tượng này che phần tử đường, bật thuộc tính `occluded = true` cho phần tử đường đó.

## 1. Bốn lớp cốt lõi đã chọn & Lý do loại trừ (từ 9 lớp Road v2.0)

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc | Lý do chọn theo 10 clip thực tế của Nhóm BFTS |
|---:|---|---|---|---|
| 1 | `drivable` | Polygon | `occluded` | Có ở **10/10 clip**, cốt lõi cho cảnh hẻm/vạch mờ (`c02, c07`) và mặt đường giao lộ/ban đêm (`c03, c09`) |
| 2 | `lane` | Polyline | `style`, `color`, `occluded` | Có ở **9/10 clip**, phục vụ đo độ lệch đường vạch (`≤ 5 px`), `Kappa` (`style/color`) & `ID switch` khi xe máy che |
| 3 | `road_curb` | Polyline | `occluded` | Có ở **10/10 clip** (bó vỉa hè, dải phân cách, mép cầu `c04`), định ranh giới mặt đường rõ và giàu ca `occluded` do xe đỗ lề (`c02, c07`) |
| 4 | `stop_line` | Polyline | `occluded` | Xuất hiện rõ tại các giao lộ (`c01` overlap, `c03`), giúp kiểm chứng quy tắc vạch ngang tách biệt với vạch dọc `lane` |

*Lý do loại 5 lớp còn lại:* Tập trung 100% vào nhóm **hình học mặt đường (Road Geometry & Surface)** để đồng nhất mô hình pre-label (`SAM 3 + YOLOP + Mask2Former`) và đạt tốc độ/độ lệch vạch cao trong 30′; loại `traffic_light`, `traffic_sign`, `crosswalk`, `road_arrow`, `road_text` để tránh phân tán sang lớp khung hộp (box) và các ký hiệu mặt đường xuất hiện thưa.

## 2. Vùng không gán (cụ thể trên dữ liệu Nhóm BFTS)

* **HUD camera hành trình (`c05`):** Thanh chữ ngày/giờ, tốc độ `km/h`, tọa độ GPS và logo 70mai ở dải đáy khung hình (`y ≥ 670 px`) — không vẽ `drivable`, `lane`, `road_curb` đè lên; **che thanh GPS khi trích ảnh ra ngoài (`QCD-26`)**.
* **Bộ phận xe quay (`c08`, `c09`):** Gương chiếu hậu xe máy góc dưới trái & watermark nhỏ mép đáy ở `c09`; mép tay lái/người ngồi trước ở `c08`.
* **Nhiễu thị giác (`c05`):** Giọt nước mưa/bụi bám cố định trên kính chắn gió và vùng phản chiếu táp-lô.

## 3. Năm quy tắc bắt buộc cho Video Tracking (20 frame / clip @ 5 fps)

1. **Giữ nguyên ID (`QCV-21`):** Mỗi vùng `drivable`, vạch `lane`, mép `road_curb`, vạch dừng `stop_line` giữ **1 Track ID duy nhất** suốt 20 frame; cấm gộp 2 vật thể vào 1 ID.
2. **Che khuất bởi xe máy/ô tô (`QCV-24`):** Bị che **≤ 4 frame (0,8 s)** và chắc chắn cùng vạch/mép đường → giữ ID cũ, bật `occluded = true`. Che **> 4 frame** hoặc mất dấu → bật `outside = true`, mở track mới và ghi vào `edge_cases.csv`.
3. **Mở track mới (`QCV-24`):** Tạo track tại frame đầu tiên vạch/bó vỉa đạt chiều dài tối thiểu **`20 px`** (polyline) hoặc diện tích **`≥ 2.500 px²`** (`drivable`).
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay tại frame vật thể rời khung hình; không để đỉnh vẽ kẹt ở mép ảnh.
5. **Thuộc tính & Nội suy mượt (`QCV-22`, `QCV-23`):** Giữ ổn định `style`/`color` của `lane` (cấm flicker). Vẽ tại keyframe (cách 4–5 frame) rồi để CVAT nội suy; độ lệch vạch **≤ 5 px**, không giật **> 10 px** giữa 2 frame liền kề.

## 4. Các ca còn chưa rõ cần kiểm chứng khi gán Pilot (`edge_cases.csv`)

| Mã | Clip + Frame | Lớp | Hai cách hiểu đang phân vân | Hướng gán tạm ở v0 |
|---|---|---|---|---|
| `EC-01` | `c01 f01–f20` | `lane` | Vạch bị xe máy che 3–5 frame liên tiếp giữ ID hay cắt track mới | Tạm giữ ID + `occluded=true` nếu khuất `≤ 4` frame |
| `EC-02` | `c02, c07` | `road_curb` | Hàng xe máy đỗ kín dọc vỉa hè: vẽ đường ước lượng xuyên sau xe hay ngắt bỏ | Tạm chỉ vẽ đoạn thấy chân bó vỉa, bật `occluded=true` nếu bị che ngắn |
| `EC-03` | `c01, c03` | `stop_line` | Vạch dừng bị xe máy/người đi bộ chia đôi 2 bên: vẽ 1 track liền hay tách 2 | Tạm nối thành 1 polyline xuyên suốt + `occluded=true` |
| `EC-04` | `c02 f01–f20` | `lane` | Vạch sơn trên phố dốc Đà Lạt quá mờ/đứt hẳn: ước lượng hay bỏ qua | Tạm chỉ gán `drivable` & `road_curb`, bỏ `lane` quá mờ |

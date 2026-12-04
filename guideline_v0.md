# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v0

**Nhóm:** `Nhóm 5 (AI20K K5)` · **Phiên bản:** `v0` · **Ngày:** `2026-12-04` · **Cơ sở:** Guideline Road v2.0  
**Dữ liệu:** 10 clip Việt Nam (`c01..c10`) × 20 frame (4 s @ 5 fps, `1280×720`) = **200 frame** (`c01, c02` overlap)  
**Guideline Owner (R1):** Phan Lê Hoàng Phúc (`2A202603180`) · **Reviewer (R1):** Lã Thái Hòa (`2A202603069`)

> **PHẠM VI CẤM GÁN:** Tuyệt đối **KHÔNG gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các đối tượng này che phần tử đường, bật thuộc tính `occluded = true` cho phần tử đường đó.

## 1. Năm lớp cốt lõi đã chọn & Lý do loại trừ (từ 9 lớp Road v2.0)

| STT | Lớp nhãn | Hình học | Thuộc tính bắt buộc | Lý do chọn theo 10 clip thực tế của Nhóm 5 |
|---:|---|---|---|---|
| 1 | `drivable` | Polygon | `occluded` | Có ở **10/10 clip**, bắt buộc cho 2 clip hẻm/vạch mờ (`c02, c07`) không vẽ được vạch làn |
| 2 | `lane` | Polyline | `style`, `color`, `occluded` | Có ở **8/10 clip**, phục vụ đo độ lệch vạch (`≤ 5 px`) & `ID switch` khi xe máy che |
| 3 | `traffic_light` | Box | `color` (`red`/`yellow`/`green`/`off`), `occluded` | Rõ ở `c01` (overlap), `c03`, `c09` (đêm), đo `flicker` (`QCV-22`) & `Kappa` màu đèn |
| 4 | `traffic_sign` | Box | `group` (`prohibitory`/`danger`/`mandatory`/`informative`), `occluded` | Xuất hiện dày ở `c01, c05, c06, c08, c10`, kiểm tra `Kappa` nhóm biển QCVN 41 |
| 5 | `crosswalk` | Polygon | `occluded` | Rõ ở `c01, c03, c08, c09`; đặc biệt `c03` giàu ca người đi bộ che vạch (`occluded`) |

*Lý do loại 4 lớp còn lại:* Không chọn `road_curb` vì xe máy đỗ kín lề đường gây sai lệch biên lớn (F1 thấp); `stop_line`, `road_arrow`, `road_text` xuất hiện thưa và dễ mờ ở 10 clip của nhóm.

## 2. Vùng không gán (cụ thể trên dữ liệu Nhóm 5)

* **HUD camera hành trình (`c05`):** Thanh chữ ngày/giờ, tốc độ `km/h`, tọa độ GPS và logo 70mai ở dải đáy khung hình (`y ≥ 672 px`) — không vẽ `drivable` hoặc `lane` đè lên; **che thanh GPS nếu trích ảnh ra ngoài (`QCD-26`)**.
* **Bộ phận xe quay (`c08`, `c09`):** Gương chiếu hậu xe máy góc dưới trái & watermark nhỏ mép đáy ở `c09`; mép mũ/tay lái hoặc mũi xe ở `c08`.
* **Nhiễu thị giác (`c05`):** Giọt nước mưa/bụi bám cố định trên kính chắn gió và vùng phản chiếu táp-lô.

## 3. Năm quy tắc bắt buộc cho Video Tracking (20 frame / clip @ 5 fps)

1. **Giữ nguyên ID (`QCV-21`):** Mỗi vạch, biển, đèn chỉ mang **1 Track ID duy nhất** suốt 20 frame; cấm gộp 2 vật thể vào 1 ID.
2. **Che khuất bởi xe máy/ô tô (`QCV-24`):** Bị che **≤ 4 frame (0,8 s)** và chắc chắn cùng vật thể → giữ ID cũ, bật `occluded = true`. Che **> 4 frame** hoặc mất dấu → bật `outside = true`, mở track mới và ghi vào `edge_cases.csv`.
3. **Mở track mới (`QCV-24`):** Tạo track tại frame đầu tiên vật thể đạt kích thước tối thiểu **`12×12 px`** (box) hoặc dài **`20 px`** (polyline).
4. **Kết thúc track (`QCV-24`):** Bật `outside = true` ngay tại frame vật thể rời khung hình; không để hình vẽ kẹt ở mép ảnh.
5. **Thuộc tính & Nội suy mượt (`QCV-22`, `QCV-23`):** Chỉ đổi `color` đèn tại frame chuyển màu thật, cấm flicker. Vẽ tại keyframe (cách 4–5 frame) rồi dùng nội suy CVAT; độ lệch vạch **≤ 5 px**, không giật **> 10 px** giữa 2 frame liền kề.

## 4. Các ca còn chưa rõ cần kiểm chứng khi gán Pilot (`edge_cases.csv`)

| Mã | Clip + Frame | Lớp | Hai cách hiểu đang phân vân | Hướng gán tạm ở v0 |
|---|---|---|---|---|
| `EC-01` | `c01 f05–f12` | `lane` | Vạch bị xe máy che 3–5 frame liên tiếp giữ ID hay cắt track mới | Tạm giữ ID + `occluded=true` nếu khuất `≤ 4` frame |
| `EC-02` | `c01 f01–f20` | `traffic_light` | Bảng số đếm ngược cạnh hộp đèn có gộp vào box `traffic_light` không | Tạm chỉ bọc hộp đèn 3 màu, bỏ bảng đếm ngược |
| `EC-03` | `c01, c06` | `traffic_sign` | Biển phụ nhỏ gắn ngay dưới biển cấm chính gộp 1 box hay tách 2 box | Tạm tách nếu khác nhóm biển, gộp nếu là biển chữ phụ |
| `EC-04` | `c02, c03` | `lane / crosswalk` | Vạch mờ hẳn (`c02`) hoặc người đi bộ che kín dải vạch (`c03`) xử lý sao | Không vẽ `lane` quá mờ; nối polygon `crosswalk` + `occluded` |

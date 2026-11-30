# Ch.04 – Lấy nét tự động (AF) bằng đo tương phản

> **Vì sao cần cho máy ảnh:** Module OV5640 bản AF có motor cuộn dây (VCM) đẩy ống kính. AF tương phản là bài toán
> **tìm cực đại của một hàm nhiễu** bằng ít lần đo nhất, vì mỗi lần đo tốn một frame.
>
> **Cần học trước:** Ch.00, Phase 1 L5.7 (firmware AF của OV5640) · **Thời gian ước tính:** lõi 12 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** Bảng so sánh 6 thước đo độ nét × 5 chiến lược tìm, AF tự viết (single + continuous), đo thời gian lấy nét.

## 1. Mục tiêu
- Điều khiển trực tiếp vị trí ống kính (VCM).
- Đo "độ nét" của vùng ảnh bằng nhiều thước đo, hiểu thước nào bền với nhiễu/ánh sáng yếu.
- Tìm vị trí nét nhất nhanh, không "săn" (hunting).

## 2. Nguyên lý
- Ảnh nét thì có nhiều **thành phần tần số cao** (cạnh sắc). Hàm "độ nét theo vị trí ống kính" có **một đỉnh** (trong
  trường hợp tốt), nhưng có nhiễu, có đỉnh phụ khi cảnh phức tạp, và **phẳng** khi cảnh không có chi tiết.
- **Điều khiển VCM**: cách 1 là qua firmware AF của OV5640 (lệnh ở thanh ghi 0x3022 [CHƯA KIỂM]). Cách 2 là ghi trực tiếp
  thanh ghi vị trí VCM nếu được (đọc app note AF của OmniVision). Phải đo **thời gian ổn định** của ống kính sau mỗi bước.

## 3. Các cách giải

### 3.1 Thước đo độ nét (trên vùng lấy nét, kênh Y)
| Cách | Công thức | Bền nhiễu | Chi phí |
|---|---|---|---|
| A. Tenengrad | Σ (Sobel_x² + Sobel_y²) | Tốt | Vừa |
| B. **Phương sai Laplacian** | Var(∇²I) | Trung bình | Vừa |
| C. Brenner | Σ (I(x+2) − I(x))² | Kém hơn | Rẻ |
| D. Năng lượng gradient đơn giản | Σ \|I(x+1) − I(x)\| | Kém | Rất rẻ |
| E. Năng lượng tần số cao (FFT / DCT) | Tổng hệ số tần cao | Tốt | Cao (rẻ nếu lấy từ JPEG DCT) |
| F. Thống kê AF có sẵn của cảm biến | Đọc thanh ghi | — | Miễn phí |

### 3.2 Chiến lược tìm
| Cách | Mô tả | Số lần đo | Rủi ro |
|---|---|---|---|
| A. Quét toàn bộ | Đo mọi vị trí | Nhiều nhất | Chậm, chắc chắn |
| B. **Thô rồi tinh** | Bước lớn tìm vùng đỉnh, bước nhỏ quanh đỉnh | Vừa | Có thể bỏ lỡ đỉnh hẹp |
| C. Leo đồi (hill climbing) | Đi theo hướng tăng, dừng khi giảm | Ít | Kẹt đỉnh phụ, nhạy nhiễu |
| D. Tìm tỉ lệ vàng / Fibonacci | Thu hẹp khoảng chứa đỉnh | Ít, tối ưu với hàm một đỉnh | Sai nếu nhiều đỉnh |
| E. Khớp parabol quanh 3 điểm tốt nhất | Nội suy vị trí đỉnh giữa các bước | Thêm 0 lần | Cần dữ liệu gần đỉnh |

**AF liên tục (video):** chỉ dò lại khi độ nét giảm quá ngưỡng **và** cảnh ổn định; dùng bước nhỏ để không thấy "giật nét".

## 4. Lab

### L4.1 – Điều khiển VCM và đặc tính (lõi)
Quét vị trí 0 → max, mỗi vị trí chụp vùng giữa. Vẽ đường cong độ nét. Đo thời gian ổn định ống kính (frame bị nhoè sau mỗi bước).

### L4.2 – Sáu thước đo (lõi: A, B, C; rộng: D, E, F)
Cùng dữ liệu quét: vẽ 6 đường cong, chuẩn hoá. Lặp với ánh sáng yếu (nhiễu cao) và cảnh ít chi tiết. Thước nào cho đỉnh rõ nhất?

### L4.3 – Năm chiến lược (lõi: B, C + E; rộng: A, D)
Mô phỏng trên PC bằng **dữ liệu quét thật** (thêm nhiễu), rồi trên máy ảnh. Bảng: số frame tới nét, sai số vị trí, tỉ lệ
thất bại trên 50 lần.

### L4.4 – AF vùng và ưu tiên mặt
Chọn vùng lấy nét theo nút bấm (giữa/trái/phải) hoặc theo khuôn mặt (Ch.09). Đo thời gian.

### L4.5 – AF liên tục cho video (rộng)
Cài logic phát hiện "mất nét" + dò lại bước nhỏ. Quay video vật lại gần/ra xa.

## 5. Nâng cao
- **Phase-detect AF** (máy ảnh/điện thoại hiện đại): vì sao nhanh hơn, cần phần cứng gì. Đọc để hiểu.
- **Depth from defocus**: ước lượng khoảng cách từ độ nhoè.
- **Focus stacking**: ghép nhiều ảnh nét ở nhiều độ sâu (Ch.05).

## 6. Tự kiểm tra
1. Leo đồi bắt đầu ở vị trí mà đường cong phẳng (vật quá xa). Thuật toán làm gì? Sửa thế nào?
2. Vì sao Laplacian nhạy nhiễu hơn Tenengrad trong ánh sáng yếu?
3. Bỏ qua thời gian ổn định ống kính, đo ngay frame kế tiếp. Đường cong độ nét bị méo thế nào?

## 7. Tài liệu
- Pertuz, Puig, Garcia, *Analysis of focus measure operators for shape-from-focus* (Pattern Recognition 2013).
- OV5640 Auto Focus Camera Module Application Note (OmniVision).
- Video: `contrast detection autofocus explained`, `phase detection vs contrast autofocus`.

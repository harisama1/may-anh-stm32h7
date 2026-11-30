# Ch.05 – NPU Neural-ART: chạy mô hình Phase 3 nhanh hơn nhiều lần

> **Vì sao cần cho máy ảnh:** Ở Phase 3, AI trên M7 chậm (mỗi giây chỉ vài lần). NPU cho phép phát hiện mặt và nhận diện
> cảnh **mỗi frame**, và mở ra mô hình lớn hơn (phát hiện nhiều loại vật thể, phân đoạn người để làm mờ nền).
>
> **Cần học trước:** Ch.03, Phase 3 Ch.07–09 · **Thời gian ước tính:** lõi 12 h · rộng thêm 15 h
>
> **Kết quả bàn giao:** Mô hình Phase 3 chạy trên NPU, bảng so sánh H7 vs M55 vs NPU (thời gian, năng lượng, độ chính xác).

## 1. Mục tiêu
- Hiểu NPU khác CPU thế nào: luồng dữ liệu, bộ nhớ trên chip, toán tử được hỗ trợ.
- Triển khai bằng công cụ của ST, đọc báo cáo phân tích (lớp nào chạy NPU, lớp nào rơi về CPU).
- So sánh định lượng với Phase 3.

## 2. Nguyên lý
- NPU là mảng đơn vị nhân–cộng (MAC) chuyên dụng + bộ nhớ đệm, chạy **các toán tử cố định** (conv, depthwise conv,
  pooling, activation…) trên số nguyên 8 bit [CHƯA KIỂM danh sách].
- Toán tử **không được hỗ trợ** sẽ chạy trên CPU (M55): chậm và tốn chép dữ liệu qua lại. Thiết kế mô hình phải tránh.
- **Bộ nhớ** thường là nút thắt: trọng số và kích hoạt phải được đặt khéo giữa RAM trong và flash/RAM ngoài.
- Đo **năng lượng mỗi suy luận** (mJ), không chỉ thời gian.

## 3. Các cách giải
| Cách | Ưu | Nhược |
|---|---|---|
| A. **ST Edge AI → NPU** | Cách chính thức, tối ưu | Phải học công cụ + báo cáo |
| B. Cùng mô hình trên M55 (CMSIS-NN Helium) | Mốc so sánh | Chậm hơn |
| C. Mô hình từ ST Model Zoo đã tối ưu cho N6 | Chạy nhanh ngay | Không phải mô hình của bạn |
| D. Sửa kiến trúc mô hình cho hợp NPU (thay toán tử không hỗ trợ) | Học thiết kế mô hình theo phần cứng | Phải huấn luyện lại |

## 4. Lab

### L5.1 – Mô hình nhận diện cảnh (lõi)
Mô hình Phase 3 Ch.08 → ST Edge AI cho N6. Đọc báo cáo: lớp nào trên NPU, lớp nào CPU, RAM/flash. Đo thời gian.

### L5.2 – Phát hiện mặt mỗi frame (lõi)
Mô hình Phase 3 Ch.09 trên NPU ở fps preview. Đo fps thật và độ trễ từ frame tới khung mặt trên màn hình.

### L5.3 – Bảng so sánh (lõi)
| Mô hình | H7 (P3) ms | M55 CPU ms | M55 Helium ms | NPU ms | Năng lượng/suy luận | Độ chính xác |
|---|---|---|---|---|---|---|

Đo năng lượng bằng INA226 (dòng × điện áp × thời gian), trừ dòng nền.

### L5.4 – Sửa mô hình cho NPU (rộng)
Tìm toán tử rơi về CPU, thay bằng toán tử được hỗ trợ, huấn luyện lại, đo lại.

### L5.5 – [Rộng] Mô hình lớn hơn
Phân đoạn người (person segmentation) để làm mờ nền (hiệu ứng "chân dung"), hoặc phát hiện nhiều loại vật thể. Thử với Model Zoo.

## 5. Nâng cao
- **Pipeline song song**: ISP → NPU → encoder chạy cùng lúc trên các khối khác nhau. Lập lịch để không tranh băng thông bộ nhớ.
- **Lượng tử hoá theo kênh** (per-channel) vs theo tensor.

## 6. Tự kiểm tra
1. Báo cáo cho thấy 90% lớp chạy NPU nhưng thời gian chỉ nhanh hơn M55 gấp 2. Nghi phạm là gì?
2. Vì sao đo mJ/suy luận quan trọng với máy ảnh chạy pin?

## 7. Tài liệu
- ST Edge AI docs (phần Neural-ART), ST Model Zoo, RM STM32N6 (NPU).
- Video: `STM32N6 Neural-ART accelerator`, `NPU vs CPU vs GPU explained`.

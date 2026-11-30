# Ch.10 – Bài tập lớn Phase 3: chế độ "Auto thông minh" + bộ lọc

> Ghép mọi thuật toán Phase 3 thành tính năng máy ảnh thật, có thang kiểm chứng dành cho **thuật toán** (khác với thang
> kiểm chứng phần cứng).

## 1. Đặc tả firmware v0.3

| ID | Yêu cầu | Chương |
|---|---|---|
| A1 | AE tự viết thay AE cảm biến: hội tụ < 1 s khi bật/tắt đèn, không dao động, không sọc dưới đèn 50 Hz | Ch.02 |
| A2 | AWB tự viết: sai số góc trung vị ≤ 3°, video không nhảy màu | Ch.03 |
| A3 | AF tự viết: lấy nét < 1 s, tỉ lệ thất bại < 5% trên bảng thử | Ch.04 |
| A4 | 5 bộ lọc/chế độ: đen trắng, cổ điển, làm sắc, đêm (trung bình nhiều frame), HDR | Ch.05 |
| A5 | Nhận diện cảnh tự chọn chế độ, không nhảy chế độ | Ch.08 |
| A6 | Phát hiện mặt → AE/AF ưu tiên mặt, khung mặt trên LCD | Ch.09 |
| A7 | Preview vẫn ≥ 20 fps khi bật A1–A3 + A6 | Ch.06 |
| A8 | Mọi thuật toán có bản tham chiếu Python + unit test so khớp | README §2 |

## 2. Thang kiểm chứng cho thuật toán

| Bậc | Nội dung | Đạt khi |
|---|---|---|
| 1. Tính toán / phân tích | Ngân sách thời gian mỗi frame (ms) cho từng thuật toán, ngân sách RAM | Tổng ≤ thời gian frame ở fps mục tiêu, có biên 20% |
| 2. Bản tham chiếu đúng | Python trên bộ ảnh thử, thước đo khách quan (ΔE, sai số góc, MTF, precision/recall) | Đạt chỉ tiêu A1–A6 trên PC |
| 3. Cài đặt đúng | Unit test C vs Python (bit-exact hoặc sai số ≤ ngưỡng), chạy trên PC và trên MCU | 100% pass |
| 4. Thực tế | Bảng thử nghiệm trên máy ảnh ở các cảnh chuẩn | Bảng dưới |

### Bảng thử thực tế
| # | Cảnh | Đo | Đạt khi |
|---|---|---|---|
| R1 | Bật/tắt đèn phòng | Log AE | Hội tụ < 1 s, vọt lố < 0.5 EV |
| R2 | Đèn huỳnh quang 50 Hz | Ảnh | Không sọc |
| R3 | Thẻ xám dưới 3 nguồn sáng | Sai số góc | ≤ 3° trung vị |
| R4 | Bảng màu ánh sáng ngày | ΔE trung bình | So với ISP OV5640 |
| R5 | Bảng thử độ nét ở 3 khoảng cách | Thời gian AF, MTF50 | < 1 s, MTF gần max |
| R6 | Ngược sáng có người | Ảnh | Mặt đúng sáng (±0.5 EV) |
| R7 | Phòng tối | Chế độ đêm | Nhiễu giảm ≥ 2× (độ lệch chuẩn) so với 1 frame |
| R8 | Đi trong nhà ↔ ngoài trời | Log chế độ | Đổi đúng, không nhảy |
| R9 | Preview đầy đủ tính năng | fps | ≥ 20 |

## 3. Bàn giao
- `phase3_algo/`: Python tham chiếu, C, unit test, notebook huấn luyện, dữ liệu (không gồm ảnh mặt người khác).
- Bảng so sánh của từng chương (đủ các cách đã thử).
- Bảng thử thực tế R1–R9 + ảnh minh hoạ.

## 4. Tự đánh giá (nguyên liệu báo cáo)
1. Thuật toán "đơn giản" nào thắng thuật toán "hiện đại" ở bài toán của bạn, và vì sao?
2. Ở đâu giới hạn là **bộ nhớ**, ở đâu là **tính toán**, ở đâu là **dữ liệu**?
3. Phần nào sẽ nhanh hơn bao nhiêu lần trên STM32N6 (ISP phần cứng, NPU, Helium)? Đây là giả thuyết để kiểm ở Phase 4.

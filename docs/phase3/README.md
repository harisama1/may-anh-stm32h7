# Phase 3 – Xử lý ảnh và AI trên máy ảnh STM32H7

> Phase 3 bắt đầu khi board Phase 2 và firmware nền đã chạy. Mục tiêu: **tự viết** các thuật toán mà cảm biến/điện
> thoại làm sẵn (phơi sáng, cân bằng trắng, lấy nét, bộ lọc), rồi thêm AI (nhận diện cảnh, phát hiện khuôn mặt).
> Mỗi bài toán có **nhiều thuật toán**, bạn **cài hết, đo hết**: độ chính xác, tốc độ trên M7, bộ nhớ.

## 1. Mục lục

| # | Chương | Nội dung | Lõi |
|---|---|---|---|
| 00 | [00_nen_tang_xu_ly_anh.md](00_nen_tang_xu_ly_anh.md) | Ảnh số là gì, quy trình "PC trước, MCU sau", bộ ảnh thử, thước đo chất lượng | L0.1–L0.4 |
| 01 | [01_isp_va_raw.md](01_isp_va_raw.md) | Tự làm ISP từ RAW: black level, demosaic (5 cách), ma trận màu, gamma | L1.1–L1.3 |
| 02 | [02_tu_dong_phoi_sang_ae.md](02_tu_dong_phoi_sang_ae.md) | Đo sáng (6 cách), vòng điều khiển phơi sáng, chống nhấp nháy | L2.1–L2.4 |
| 03 | [03_can_bang_trang_awb.md](03_can_bang_trang_awb.md) | 6 thuật toán AWB, đo sai số góc với bảng màu | L3.1–L3.3 |
| 04 | [04_lay_net_af.md](04_lay_net_af.md) | 6 thước đo độ nét, 5 chiến lược tìm, điều khiển motor VCM | L4.1–L4.4 |
| 05 | [05_bo_loc_va_hieu_ung.md](05_bo_loc_va_hieu_ung.md) | Phép toán điểm, histogram/CLAHE, tích chập, khử nhiễu, HDR, hiệu ứng màu | L5.1–L5.5 |
| 06 | [06_toi_uu_tren_m7.md](06_toi_uu_tren_m7.md) | Xử lý theo ô, cache, fixed-point, SIMD, CMSIS-DSP, DMA2D, JPEG codec | L6.1–L6.4 |
| 07 | [07_ml_cho_nhung.md](07_ml_cho_nhung.md) | Học máy cho thiết bị nhúng: dữ liệu, huấn luyện, lượng tử hoá, 4 cách triển khai | L7.1–L7.4 |
| 08 | [08_nhan_dien_canh.md](08_nhan_dien_canh.md) | Phân loại cảnh: đặc trưng thủ công vs CNN nhỏ vs MobileNet | L8.1–L8.4 |
| 09 | [09_phat_hien_khuon_mat.md](09_phat_hien_khuon_mat.md) | Viola-Jones, HOG+SVM, CNN; ưu tiên mặt cho AE/AF | L9.1–L9.4 |
| 10 | [10_capstone_phase3.md](10_capstone_phase3.md) | Bài tập lớn: chế độ Auto thông minh + bộ lọc, thang kiểm chứng thuật toán | Toàn bộ |

## 2. Quy trình chung cho mọi thuật toán (bắt buộc)

![Quy trình chung cho mọi thuật toán: PC trước, MCU sau](../img/p3-quy-trinh.drawio.png)

Lý do: debug thuật toán trên MCU rất chậm. Tách "thuật toán sai" khỏi "cài đặt trên MCU sai" bằng cách có bản tham chiếu.

## 3. Phần cứng / công cụ cần thêm
| Món | Để làm gì |
|---|---|
| **Thẻ xám 18%** (gray card) | Đo phơi sáng, cân bằng trắng |
| **Bảng màu 24 ô** (ColorChecker hoặc bản in có số Lab công bố) | Đo sai số màu, ma trận màu |
| **Bảng thử độ nét** (ISO 12233 / slanted-edge in laser) | AF, sharpen, đo MTF |
| Đèn có nhiệt độ màu khác nhau (đèn vàng 2700 K, trắng 6500 K, đèn huỳnh quang) | AWB, chống nhấp nháy |
| Python + NumPy + OpenCV + Jupyter trên PC | Bản tham chiếu |
| Google Colab (đã dùng ở TinyML) | Huấn luyện mô hình |

## 4. Liên hệ với các dự án học khác của bạn
- `~/workspace/TinyML_learning`: kiến thức lượng tử hoá, TFLite Micro → dùng ở Ch.07–09.
- `~/workspace/Control_learning`: vòng điều khiển → AE (Ch.02), AF (Ch.04).

## 5. Thời gian
Không giới hạn. Ước tính lõi ~150 h; đường rộng (cài mọi thuật toán) thêm ~150 h.

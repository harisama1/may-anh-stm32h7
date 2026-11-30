# Ch.01 – Cortex-M55, Helium, bộ nhớ và boot trên STM32N6

> **Vì sao cần cho máy ảnh:** N6 khác H7 ở những điểm nền tảng: lõi mới (Armv8.1-M), **không có flash trong** (boot từ
> flash ngoài) [CHƯA KIỂM], TrustZone. Không hiểu những điểm này thì không nạp nổi chương trình đầu tiên.
>
> **Cần học trước:** Ch.00, Phase 1 Ch.01–03 · **Thời gian ước tính:** lõi 10 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Blink + UART + clock tối đa trên dev kit; bảng bản đồ bộ nhớ N6; benchmark Helium vs M7.

## 1. Mục tiêu
- Biết khác biệt Cortex-M7 (Armv7E-M) và Cortex-M55 (Armv8.1-M) ảnh hưởng tới code của bạn.
- Hiểu chuỗi boot khi chip không có flash trong.
- Viết vòng lặp vector Helium đầu tiên và đo so với M7.

## 2. Nguyên lý

### 2.1 Cortex-M55 [CHƯA KIỂM chi tiết với RM]
- **Helium (MVE)**: thanh ghi vector 128 bit, xử lý 16 × 8 bit / 8 × 16 bit / 4 × 32 bit / float một lệnh, có
  **tail predication** (vòng lặp không cần xử lý phần dư riêng). Khác hẳn SIMD 32 bit của M7.
- **TrustZone-M**: chia bộ nhớ/ngoại vi thành Secure / Non-secure (Ch.06).
- Cache, TCM vẫn có. Các vấn đề cache/DMA của Phase 1 Ch.02 **vẫn áp dụng**.

### 2.2 Boot không có flash trong
ROM khởi động đọc chương trình từ **flash ngoài (xSPI)**, có thể kèm kiểm tra chữ ký (Ch.06), chép hoặc chạy (XIP) theo
cấu hình [CHƯA KIỂM]. Hệ quả: quy trình nạp, debug, và bootloader khác H7. Đọc kỹ "boot" trong RM và user manual dev kit.

### 2.3 Môi trường
CubeMX/CubeIDE hỗ trợ N6, CMake như Phase 1. Gói phần mềm cho ISP/NPU (ST Edge AI, thư viện ISP) có phiên bản riêng.

## 3. Các cách giải

### 3.1 Cách bắt đầu trên chip mới
| Cách | Ưu | Nhược |
|---|---|---|
| A. **Chạy ví dụ của ST trên dev kit trước, rồi tháo dần** | Biết phần cứng tốt, có mốc so sánh | Ví dụ thường phức tạp |
| B. Từ project trống CubeMX | Hiểu từng bước | Dễ kẹt ở boot/xSPI |
| C. Bare-metal như Phase 1 L1.5 | Hiểu tận gốc | Rất khó với chip boot từ flash ngoài; để sau |

### 3.2 Viết code vector
| Cách | Ví dụ |
|---|---|
| A. Để compiler tự vector hoá (`-O3`, `-mcpu=cortex-m55`) | Dễ, không chắc |
| B. Intrinsics Helium (`arm_mve.h`) | Kiểm soát, học nhiều |
| C. CMSIS-DSP/CMSIS-NN bản Helium | Có sẵn |

## 4. Lab

### L1.1 – Ví dụ ST + đọc chuỗi boot (lõi)
Chạy ví dụ blink/LCD của dev kit. Vẽ lại sơ đồ chuỗi boot (ROM → flash ngoài → app) từ RM + user manual.

### L1.2 – Project của bạn (lõi)
CubeMX + CMake: blink, UART log, clock tối đa (đo bằng cách Phase 1 L3.1). Nạp và debug.

### L1.3 – Bảng bộ nhớ và master (lõi)
Lập bảng giống Phase 1 Ch.02 L2.x cho N6: vùng nhớ, kích thước, ai (CPU, DMA, NPU, ISP, encoder) truy cập được.

### L1.4 – Helium vs M7 (lõi)
Lấy 3 hàm từ Phase 3 Ch.06 (chuyển màu, Gauss, histogram). Viết bản A, B, C. Bảng chu kỳ/pixel: M7 (P3) vs M55 thường vs M55 Helium.

## 5. Nâng cao
- **Armv8.1-M PACBTI** (chống tấn công ROP/JOP) nếu có trên lõi [CHƯA KIỂM].
- **Low-overhead branch** (lệnh vòng lặp phần cứng).

## 6. Tự kiểm tra
1. Chip không có flash trong. Bạn nạp sai image vào flash ngoài. Làm sao cứu? (gợi ý: chế độ boot dev/ROM qua USB/UART)
2. Tail predication giải quyết vấn đề gì của SIMD M7?

## 7. Tài liệu
- RM + datasheet STM32N6, Arm *Cortex-M55 Technical Reference Manual*, *Helium Programmer's Guide* (Arm), *Armv8-M Architecture Reference Manual* (phần cần thiết).
- Video: `Arm Helium MVE introduction`, `Cortex-M55 overview`, `STM32N6 getting started`.

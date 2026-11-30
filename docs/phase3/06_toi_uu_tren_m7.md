# Ch.06 – Tối ưu xử lý ảnh trên Cortex-M7

> **Vì sao cần cho máy ảnh:** Ảnh 640×480 có 307 200 pixel. Ở 550 MHz, mỗi pixel chỉ có ~60 chu kỳ nếu muốn 30 fps. Bản C
> "thẳng" của các thuật toán Ch.01–05 thường chậm 5–20 lần so với mức cần. Chương này dạy cách thu hẹp khoảng cách đó.
>
> **Cần học trước:** Phase 1 Ch.01b, Ch.02 (cache, TCM, MPU), Ch.03 (DWT) · **Thời gian ước tính:** lõi 12 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** Bảng tối ưu từng bước cho 3 thuật toán (chuyển màu, Gauss, CLAHE), quy tắc tối ưu rút ra từ số đo.

## 1. Mục tiêu
- Đo trước, tối ưu sau: biết chính xác thời gian đi đâu.
- Áp dụng có hệ thống: bộ nhớ → thuật toán → kiểu số → SIMD → phần cứng chuyên dụng.
- Giữ đúng kết quả: mỗi bước tối ưu phải qua lại unit test so với bản tham chiếu.

## 2. Nguyên lý: thời gian đi đâu
1. **Bộ nhớ**: ảnh trong SDRAM (chậm, qua FMC) vs AXI SRAM vs DTCM. Cache 32 KB [CHƯA KIỂM] chỉ chứa vài dòng ảnh.
   Truy cập theo cột (stride lớn) phá cache.
2. **Thuật toán**: O(k²) vs O(k) (tách được), tính lại vs dùng lại (cửa sổ trượt, integral image).
3. **Kiểu số**: float có FPU nhanh, nhưng số nguyên 8/16 bit cho phép SIMD.
4. **SIMD của M7** (DSP extension): xử lý 2×16 bit hoặc 4×8 bit trong một lệnh (`__SMLAD`, `__UADD8`, `__USAT16`…).
   M7 **không có Helium** (đó là M55, Phase 4).
5. **Phần cứng chuyên dụng**: DMA2D (chuyển định dạng, trộn alpha), JPEG codec (nếu có), DMA (chép ô ảnh vào DTCM song song với tính).

## 3. Các cách tối ưu (áp dụng lần lượt, đo sau mỗi bước)

| Bước | Kỹ thuật | Kỳ vọng |
|---|---|---|
| 0 | Bản C thẳng, `-O0` → `-O2` | Baseline |
| 1 | **Xử lý theo ô (tile)**: DMA/MDMA chép ô (ví dụ 64×16) từ SDRAM vào DTCM, xử lý, chép ra | Lớn nếu ảnh ở SDRAM |
| 2 | Double-buffer ô: DMA chép ô kế tiếp trong khi CPU xử lý ô hiện tại | Ẩn độ trễ bộ nhớ |
| 3 | Đổi thuật toán: tách được, cửa sổ trượt, LUT | Lớn |
| 4 | Fixed-point Q8/Q15 thay float | Vừa |
| 5 | SIMD intrinsics / CMSIS-DSP | 2–4× ở vòng lặp nóng |
| 6 | Code nóng ở ITCM, loop unrolling, `restrict` | Nhỏ–vừa |
| 7 | Phần cứng: DMA2D, JPEG codec | Tuỳ bài |
| 8 | Giảm việc: xử lý ảnh nhỏ hơn (half-size, ROI), bỏ frame | Thường lớn nhất! |

Thư viện:
| Cách | Ưu | Nhược |
|---|---|---|
| A. Tự viết C | Hiểu sâu | Chậm phát triển |
| B. **CMSIS-DSP** (Arm) | Hàm tối ưu cho Cortex-M, có SIMD | Ít hàm ảnh 2D |
| C. Thư viện xử lý ảnh nhúng nhỏ (ví dụ phần image của OpenMV, mã nguồn mở) | Nhiều hàm ảnh | Kiểm giấy phép; chất lượng không đồng đều |
| D. [DỰ ÁN KHÁC] OpenCV | Đầy đủ | Không chạy trên MCU |

## 4. Lab

### L6.1 – Hồ sơ hiệu năng (lõi)
Dùng DWT đo từng hàm trong chuỗi xử lý preview. Biểu đồ "thời gian theo hàm". Chọn 3 điểm nóng.

### L6.2 – Bậc thang tối ưu cho chuyển màu YUV→RGB (lõi)
Áp dụng bước 0 → 7 (nếu áp dụng được). Bảng: bước | chu kỳ/pixel | sai số tối đa so với tham chiếu | kích thước code.

### L6.3 – Bậc thang cho Gauss 5×5 và CLAHE (lõi)
Như L6.2. Đặc biệt so sánh ảnh ở SDRAM vs ở AXI SRAM, có/không tile + DMA.

### L6.4 – Kiểm tra đúng sau tối ưu (lõi)
Unit test chạy trên MCU (qua shell CDC): ảnh mẫu → kết quả → CRC so với CRC của bản tham chiếu (hoặc sai số ≤ ngưỡng).
Chạy lại sau **mỗi** bước tối ưu.

### L6.5 – [Rộng] Mô hình roofline
Tính "cường độ số học" (phép tính/byte) của từng thuật toán, so với băng thông bộ nhớ và hiệu năng đỉnh của M7. Thuật
toán nào bị giới hạn bởi bộ nhớ, cái nào bởi tính toán?

## 5. Nâng cao
- Đọc assembly sinh ra, so với lý thuyết dual-issue của M7.
- **Branchless code** cho clamp/saturate.
- Chuẩn bị Phase 4: Helium (MVE) trên M55 khác SIMD của M7 thế nào (vector 128 bit, tail predication).

## 6. Tự kiểm tra
1. Lọc theo cột trên ảnh lưu theo hàng trong SDRAM chậm hơn lọc theo hàng nhiều lần. Giải thích bằng cache line.
2. Fixed-point Q8 cho chuyển màu sai tối đa 2 mức xám. Có chấp nhận được không, và kiểm thế nào?
3. Vì sao "giảm việc" (bước 8) thường thắng mọi tối ưu khác?

## 7. Tài liệu
- Arm: *Cortex-M7 Technical Reference Manual*, CMSIS-DSP docs, PM0253 (lệnh DSP).
- ST AN4891 (hiệu năng bộ nhớ H7), AN4839 (cache).
- Video: `CMSIS-DSP tutorial`, `loop tiling cache optimization`, `roofline model explained`.

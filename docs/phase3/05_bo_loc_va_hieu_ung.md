# Ch.05 – Bộ lọc, nâng cao chất lượng và hiệu ứng

> **Vì sao cần cho máy ảnh:** Đây là phần người dùng thấy rõ nhất: ảnh sắc hơn, ít nhiễu hơn, có chế độ đen trắng/màu
> cổ điển, HDR khi ngược sáng. Đây cũng là "phòng tập" kinh điển của xử lý ảnh: phép toán điểm, histogram, tích chập, khử nhiễu.
>
> **Cần học trước:** Ch.00–01 · **Thời gian ước tính:** lõi 15 h · rộng thêm 25 h
>
> **Kết quả bàn giao:** Thư viện bộ lọc (Python + C), bảng chất lượng/tốc độ, chế độ chụp: đen trắng, cổ điển, HDR, khử nhiễu đêm.

## 1. Mục tiêu
- Nắm 5 họ thuật toán: phép toán điểm, histogram, tích chập, khử nhiễu, ghép nhiều ảnh.
- Với mỗi họ: cài nhiều biến thể, đo chất lượng và tốc độ trên M7.

## 2. Nguyên lý tóm tắt
| Họ | Ý tưởng | Ví dụ |
|---|---|---|
| Phép toán điểm | Pixel ra chỉ phụ thuộc pixel vào → **bảng tra (LUT)** | Độ sáng, tương phản, gamma, đường cong, đen trắng, sepia |
| Histogram | Phân phối lại mức xám | Cân bằng histogram, CLAHE |
| Tích chập (lân cận tuyến tính) | Tổng có trọng số của lân cận | Làm mờ Gauss, làm sắc (unsharp mask), phát hiện cạnh |
| Phi tuyến lân cận | Hàm không tuyến tính của lân cận | Median, bilateral |
| Nhiều ảnh | Kết hợp nhiều lần chụp | Trung bình giảm nhiễu, HDR, focus stacking |

**Tách được (separable)**: lọc Gauss 2D = lọc 1D theo hàng rồi theo cột → từ k² xuống 2k phép nhân mỗi pixel.

## 3. Các cách giải theo bài toán

### 3.1 Tăng tương phản
| Cách | Ưu | Nhược |
|---|---|---|
| A. Kéo giãn tuyến tính (min–max) | Rẻ | Nhạy điểm ngoại lai |
| B. Cân bằng histogram toàn cục | Tự động | Quá gắt, tăng nhiễu |
| C. **CLAHE** (theo ô, giới hạn tương phản) | Đẹp, cục bộ | Tốn hơn; phải ghép ô mượt |
| D. Đường cong S qua LUT | Kiểm soát nghệ thuật | Không tự thích nghi |

### 3.2 Làm sắc
| Cách | Mô tả |
|---|---|
| A. Kernel sharpen 3×3 | Rẻ, tăng nhiễu |
| B. **Unsharp mask** (ảnh + k·(ảnh − mờ)) có ngưỡng | Chuẩn trong nhiếp ảnh |
| C. Làm sắc chỉ trên kênh Y | Không tạo viền màu |

### 3.3 Khử nhiễu
| Cách | Giữ cạnh | Chi phí | Khi nào |
|---|---|---|---|
| A. Box / Gauss | ✗ | Rẻ | Baseline |
| B. Median 3×3 | Khá (tốt với nhiễu muối tiêu) | Vừa | |
| C. **Bilateral** (rút gọn/xấp xỉ) | ✓ | Cao | Ảnh đêm |
| D. **Trung bình nhiều frame** (căn chỉnh nếu rung) | ✓✓ | Rẻ/frame, cần RAM (SDRAM) | **Chế độ đêm** |
| E. Non-local means | ✓✓ | Rất cao | [DỰ ÁN KHÁC] PC/NPU |
| F. Khử nhiễu trên RAW trước demosaic | ✓ | Vừa | Học |

### 3.4 HDR khi ngược sáng
| Cách | Mô tả | Ghi chú |
|---|---|---|
| A. **Exposure fusion (Mertens)** | Ghép trực tiếp 3 ảnh khác phơi sáng theo trọng số (tương phản, bão hoà, phơi sáng tốt), dùng kim tự tháp Laplacian | Không cần tone mapping; hợp MCU nếu làm theo ô |
| B. Ghép HDR tuyến tính + tone mapping (Reinhard) | Dựng ảnh dải động cao rồi nén lại | Đúng vật lý hơn, phức tạp hơn |
| C. Tone mapping cục bộ trên 1 ảnh (CLAHE) | Không cần nhiều ảnh | Giới hạn bởi dải động cảm biến |

### 3.5 Hiệu ứng màu
Đen trắng (trọng số BT.601 vs trung bình đơn giản), sepia (ma trận màu), tăng/giảm bão hoà (trong YCbCr vs HSV), "phim
cổ" (đường cong + nhiễu hạt + vignette). Phần lớn chỉ là **LUT + ma trận 3×3**.

## 4. Lab

### L5.1 – Phép toán điểm bằng LUT (lõi)
Viết khung LUT (256 phần tử mỗi kênh). Cài độ sáng, tương phản, gamma, đường cong S, đen trắng, sepia. Đo trên M7:
LUT vs tính trực tiếp.

### L5.2 – Histogram và CLAHE (lõi)
Python: cân bằng toàn cục vs CLAHE (tự viết, đối chiếu OpenCV). C trên M7 cho 640×480. Bảng thời gian.

### L5.3 – Tích chập (lõi)
Gauss 5×5: 2D trực tiếp vs tách được vs xấp xỉ bằng box lặp 3 lần. Unsharp mask trên kênh Y. Đo thời gian và PSNR so với
bản float.

### L5.4 – Khử nhiễu (lõi: A, B, D; rộng: C, F)
Ảnh tối gain cao. Đo PSNR/SSIM so với ảnh tham chiếu (trung bình 64 frame của cảnh tĩnh = "ảnh sạch"). Thời gian.

### L5.5 – HDR (lõi: A; rộng: B, C)
Chụp 3 mức phơi sáng (−2, 0, +2 EV) liên tiếp từ AE (Ch.02). Exposure fusion trên PC rồi trên MCU (theo ô, dùng SDRAM).
Đo thời gian, so ảnh.

### L5.6 – [Rộng] Focus stacking
Chụp nhiều ảnh ở nhiều vị trí VCM, ghép vùng nét nhất (dùng thước đo Ch.04).

## 5. Nâng cao
- **Ổn định ảnh điện tử (EIS)**: cần IMU + crop: [DỰ ÁN KHÁC] hoặc v2.
- **Panorama**: đặc trưng (ORB), ghép homography: nặng cho M7, hợp Phase 4.
- **Super-resolution nhiều frame**.

## 6. Tự kiểm tra
1. Vì sao làm sắc trên RGB từng kênh tạo viền màu, còn trên Y thì không?
2. Lọc Gauss 7×7 tách được tiết kiệm bao nhiêu phép nhân mỗi pixel so với 2D trực tiếp?
3. Trung bình 4 frame giảm nhiễu ngẫu nhiên bao nhiêu lần (theo độ lệch chuẩn)? Vì sao nhiễu cố định (FPN) không giảm?

## 7. Tài liệu
- Gonzalez & Woods (chương point/spatial/filtering), Szeliski (chương image processing, HDR).
- Mertens, Kautz, Van Reeth, *Exposure Fusion* (2007); Zuiderveld, *CLAHE* (Graphics Gems IV, 1994); Tomasi & Manduchi, *Bilateral filtering* (1998).
- Video: **First Principles of Computer Vision** `image filtering`, `Computerphile` các bài blur/edge/sharpen.

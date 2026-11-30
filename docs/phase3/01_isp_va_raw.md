# Ch.01 – Tự làm ISP từ ảnh RAW

> **Vì sao cần cho máy ảnh:** ISP trong OV5640 là "hộp đen". Tự viết lại từng khối từ RAW giúp bạn hiểu ảnh màu được
> tạo ra thế nào, và là nền cho AE/AWB/AF ở các chương sau. Phase 4 (STM32N6) có ISP phần cứng, bạn sẽ hiểu từng thanh ghi của nó.
>
> **Cần học trước:** Ch.00 · **Thời gian ước tính:** lõi 12 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** ISP Python hoàn chỉnh (RAW → sRGB), bảng so sánh 5 thuật toán demosaic, ma trận màu đã hiệu chuẩn.

## 1. Mục tiêu
- Cài từng khối ISP và hiểu thứ tự của chúng.
- So sánh các thuật toán demosaic về chất lượng và chi phí.
- Hiệu chuẩn ma trận màu (CCM) bằng bảng màu 24 ô.

## 2. Nguyên lý: chuỗi ISP

![Chuỗi ISP bạn tự cài từ RAW](../img/p3-isp.drawio.png)

- **Black level**: cảm biến cộng một mức nền (ví dụ 16/64) để nhiễu âm không bị cắt. Trừ đi trước mọi việc khác.
- **Lens shading**: mép ảnh tối hơn tâm (vignetting). Nhân với một bản đồ hệ số.
- **White balance gain**: nhân R, B với hệ số để vật trắng ra trắng (Ch.03 ước lượng hệ số).
- **Demosaic**: mỗi pixel chỉ có một màu, nội suy hai màu còn lại.
- **CCM**: lọc màu của cảm biến khác màu chuẩn sRGB. Ma trận 3×3 chuyển "RGB cảm biến" sang "RGB chuẩn".
- **Gamma**: mã hoá theo đường cong sRGB.

## 3. Các thuật toán demosaic

| Cách | Nguyên lý | Chất lượng | Chi phí | Khi nào |
|---|---|---|---|---|
| A. Nearest neighbor | Copy pixel cùng màu gần nhất | Răng cưa, viền màu | Rất rẻ | Preview siêu nhanh |
| B. **Bilinear** | Trung bình các lân cận cùng màu | Mờ, viền màu ở cạnh | Rẻ | Baseline |
| C. Malvar–He–Cutler (2004) | Bilinear + hiệu chỉnh bằng gradient kênh khác (bộ lọc 5×5 cố định) | Tốt hơn nhiều | Vừa | **Hợp cho MCU** |
| D. Edge-aware (Hamilton–Adams, nội suy theo hướng) | Nội suy dọc theo cạnh, không cắt ngang | Tốt ở cạnh | Vừa–cao | Học |
| E. Half-size (gộp mỗi khối 2×2 RGGB thành 1 pixel) | Không nội suy, ảnh nhỏ đi một nửa | Sạch, không viền màu | Rất rẻ | **Preview / AI input** |
| F. [DỰ ÁN KHÁC] Demosaic bằng mạng nơ-ron | Học từ dữ liệu | Tốt nhất | Rất cao | GPU/NPU (Phase 4) |

### Ước lượng CCM
| Cách | Mô tả |
|---|---|
| Bình phương tối thiểu tuyến tính | Giải `M = argmin ‖M·RGB_đo − RGB_chuẩn‖²` trên 24 ô |
| Có ràng buộc tổng hàng = 1 | Giữ màu trắng không đổi |
| Tối ưu trực tiếp ΔE trong Lab | Tốt hơn về cảm nhận, phi tuyến |

## 4. Lab

### L1.1 – ISP tối thiểu (lõi)
Python: black level → WB (hệ số tay) → bilinear → gamma sRGB. Hiển thị cạnh JPEG của OV5640 cùng cảnh.

### L1.2 – Năm cách demosaic (lõi: B, C, E; rộng: A, D)
Cài và đo trên ảnh có cạnh sắc + bảng thử độ nét: PSNR so với ảnh tham chiếu (tạo bằng cách mô phỏng Bayer từ ảnh màu đầy đủ
rồi demosaic lại), quan sát viền màu (zipper, false color), thời gian Python.

### L1.3 – Hiệu chuẩn CCM (lõi)
Chụp RAW bảng màu dưới ánh sáng ngày. Tìm vị trí 24 ô, tính RGB trung bình (sau WB), giải CCM bằng bình phương tối thiểu
(có ràng buộc). Đo ΔE trước/sau.

### L1.4 – Lens shading
Chụp RAW một mặt phẳng trắng sáng đều (tờ giấy trước nguồn sáng khuếch tán). Lập bản đồ hệ số (lưới thô 16×12 + nội suy).
Áp dụng, đo độ đồng đều.

### L1.5 – Đưa lên MCU (rộng)
Bản C của chuỗi E (half-size) + CCM + gamma LUT cho ảnh RAW 640×480 → 320×240 RGB565 cho preview. Đo ms/frame.

## 5. Nâng cao
- **Mô hình nhiễu và khử nhiễu trên RAW** trước demosaic (Ch.05).
- **Chuẩn DNG**: lưu RAW kèm metadata để Lightroom/darktable mở được.
- **ISP của OV5640 vs của bạn**: so ΔE và độ nét. Bạn thắng ở đâu, thua ở đâu?

## 6. Tự kiểm tra
1. Quên trừ black level rồi mới nhân hệ số WB. Màu vùng tối bị lệch thế nào?
2. Vì sao demosaic bilinear tạo viền màu ở cạnh đen–trắng?
3. Vì sao CCM phải áp dụng trên dữ liệu tuyến tính, trước gamma?

## 7. Tài liệu
- Malvar, He, Cutler, *High-quality linear interpolation for demosaicing of Bayer-patterned color images* (ICASSP 2004).
- Ramanath et al., *Color image processing pipeline* (IEEE Signal Processing Magazine 2005).
- Tài liệu ISP của ST cho STM32N6 (đọc trước để chuẩn bị Phase 4).
- Video: **First Principles of Computer Vision** `image sensing`, `color`; `How a camera ISP works`.

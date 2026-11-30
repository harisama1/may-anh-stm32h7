# Ch.00 – Nền tảng xử lý ảnh số và cách làm việc

> **Vì sao cần cho máy ảnh:** Mọi chương sau đều thao tác trên mảng pixel. Phải nắm chắc ảnh số được biểu diễn thế nào,
> đo chất lượng ảnh thế nào, và có bộ ảnh thử cố định để so sánh thuật toán một cách công bằng.
>
> **Cần học trước:** Phase 1 Ch.05–07, Ch.10 · **Thời gian ước tính:** lõi 8 h · rộng thêm 6 h
>
> **Kết quả bàn giao:** Môi trường Python, công cụ lấy ảnh từ máy ảnh lên PC, bộ ảnh thử, thư viện thước đo chất lượng.

## 1. Mục tiêu
- Hiểu ảnh số: lưới pixel, kênh màu, độ sâu bit, không gian màu, tuyến tính vs gamma.
- Dựng quy trình "PC trước, MCU sau" có kiểm thử tự động.
- Có thước đo khách quan: PSNR, SSIM, sai số màu ΔE, sai số góc AWB, MTF.

## 2. Nguyên lý

### 2.1 Ảnh số
- Ảnh = mảng H × W × C. Mỗi giá trị 8 bit (0–255) hoặc 10–16 bit (RAW).
- **Tuyến tính vs phi tuyến**: giá trị cảm biến tỉ lệ với ánh sáng (tuyến tính). Ảnh JPEG/sRGB đã qua **gamma** (≈ mũ 1/2.2)
  để khớp với cảm nhận của mắt. **Thuật toán vật lý (AWB, ghép HDR, trung bình độ sáng) phải chạy trên dữ liệu tuyến tính.**
  Chạy trên dữ liệu đã gamma là sai cơ bản.
- **Không gian màu**: RGB, YCbCr (tách sáng/màu), HSV (màu sắc/bão hoà/độ sáng), CIE Lab (gần cảm nhận mắt, dùng tính ΔE).

### 2.2 Thước đo
| Thước đo | Đo gì | Ghi chú |
|---|---|---|
| PSNR | Sai số trung bình bình phương (dB) | Dễ tính, không khớp hẳn với cảm nhận |
| SSIM | Độ giống cấu trúc | Gần cảm nhận hơn |
| ΔE (CIE76/CIEDE2000) | Sai lệch màu trên bảng 24 ô | Đánh giá ma trận màu, AWB |
| Sai số góc (angular error) | Góc giữa màu nguồn sáng ước lượng và thật | Chuẩn đánh giá AWB |
| MTF50 (slanted-edge) | Độ nét | Đánh giá AF, sharpen |
| Thời gian (ms), RAM (KB) | Trên M7 | Bắt buộc cho mọi thuật toán |

### 2.3 Bộ ảnh thử
Cố định một bộ ảnh (cả RAW và JPEG) chụp bằng **chính máy ảnh của bạn** + một ít ảnh công khai có giấy phép rõ ràng. Mỗi
ảnh có ghi chú: điều kiện sáng, nguồn sáng, có thẻ xám/bảng màu không. **Không thay đổi bộ ảnh** giữa các lần so sánh.

## 3. Các cách lấy ảnh từ máy ảnh lên PC

| Cách | Ưu | Nhược |
|---|---|---|
| A. Chép từ thẻ SD | Đơn giản | Chậm vòng lặp thử |
| B. **USB CDC/MSC + script** (Phase 1 Ch.12) | Tự động: lệnh `capture raw` → file trên PC | Cần firmware |
| C. UVC (máy ảnh làm webcam) | Xem trực tiếp | Chỉ ảnh đã xử lý |

## 4. Lab

### L0.1 – Môi trường (lõi)
venv Python: numpy, opencv-python, scikit-image, matplotlib, jupyter, colour-science (tính ΔE). Thư mục
`phase3_algo/{ref_py, c_impl, data, tests}`.

### L0.2 – Đọc ảnh RAW của máy ảnh (lõi)
Viết `load_raw.py` đọc file RAW8/RAW10 từ Phase 1 L10.8 (rộng, cao, mẫu Bayer). Hiển thị kênh R, G, B riêng. Vẽ histogram.

### L0.3 – Bộ ảnh thử (lõi)
Chụp ≥ 30 cảnh: ngoài trời nắng, trong nhà đèn vàng, đèn huỳnh quang, ngược sáng, tối, cận cảnh, có người (bạn tự chụp
mình, không chụp người khác khi chưa xin phép), bảng màu dưới 3 nguồn sáng. Lưu RAW + JPEG + file mô tả.

### L0.4 – Thư viện thước đo (lõi)
`metrics.py`: PSNR, SSIM (dùng scikit-image để đối chiếu với bản tự viết), ΔE trên bảng 24 ô (tự tìm vị trí ô), sai số góc,
MTF50 slanted-edge (tự viết theo nguyên lý ISO 12233, đối chiếu với công cụ mở như MTF Mapper nếu có).

## 5. Nâng cao
- **Lấy mẫu và aliasing** (Nyquist trong không gian): vì sao thu nhỏ ảnh phải lọc trước.
- **Mô hình nhiễu cảm biến**: nhiễu photon (Poisson), nhiễu đọc (Gauss), nhiễu cố định (FPN). Đo bằng ảnh tối + ảnh phẳng.

## 6. Tự kiểm tra
1. Bạn lấy trung bình hai ảnh JPEG (đã gamma) để "giảm nhiễu". Độ sáng kết quả đúng không? Vì sao?
2. PSNR cao hơn nhưng ảnh trông tệ hơn. Có thể xảy ra không? Cho ví dụ.
3. Vì sao không được thay ảnh trong bộ ảnh thử giữa chừng dự án?

## 7. Tài liệu
- Gonzalez & Woods, *Digital Image Processing* (sách giáo trình chuẩn).
- Szeliski, *Computer Vision: Algorithms and Applications* (bản PDF miễn phí từ tác giả).
- IEC 61966-2-1 (sRGB), ISO 12233 (độ phân giải) – đọc tóm tắt.
- Video: **First Principles of Computer Vision** (Shree Nayar, Columbia, kênh YouTube), `Computerphile image processing`.

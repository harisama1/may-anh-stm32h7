# Ch.10 – Chụp ảnh tĩnh: chế độ preview/capture, JPEG, EXIF

> **Vì sao cần cho máy ảnh:** Chức năng chính của máy ảnh: bấm nút → ra một file ảnh tốt, nhanh.
>
> **Cần học trước:** Ch.06, Ch.08, Ch.09. · **Thời gian ước tính:** lõi 8 h · rộng thêm 25 h (tự viết bộ nén JPEG)
>
> **Kết quả bàn giao:** Chuỗi chụp ảnh hoàn chỉnh có EXIF, bảng phân rã độ trễ chụp (shutter lag).

## 1. Mục tiêu

- Hiểu và cài đặt chuỗi chụp ảnh của một máy ảnh thật: preview → S1 (khoá AE/AF) → S2 → đổi chế độ cảm biến →
  bắt frame → ghi file → về preview.
- Hiểu định dạng JPEG tới mức **tự giải mã header bằng tay** và **tự viết một bộ nén JPEG baseline**.
- Thêm EXIF (thời gian, thông số phơi sáng). Đo **shutter lag** và phân rã nó.
- Chụp bằng **5 cách** khác nhau, so chất lượng, thời gian, bộ nhớ.

## 2. Nguyên lý

### 2.1 Chế độ preview và capture
Cảm biến không thể vừa xuất 320×240 cho màn hình vừa xuất 2592×1944 cho ảnh. Máy ảnh thật **đổi chế độ**:
- Preview: độ phân giải thấp, fps cao, thường **binning/skipping**.
- Capture: toàn cảm biến, fps thấp, PLL/timing khác.

Khi đổi chế độ, **thời gian một dòng thay đổi**. Exposure tính theo **số dòng**, nên phải **quy đổi exposure và gain**
để ảnh chụp sáng giống preview. OmniVision mô tả công thức trong Software Application Note (phần chuyển từ preview sang
capture). Ý chính: `exposure_capture_lines = exposure_preview_lines × (line_time_preview / line_time_capture)`,
cộng xử lý banding và giới hạn max exposure. **Tự đọc app note và viết lại bằng lời của bạn trong nhật ký.**

Sau khi đổi chế độ, vài frame đầu thường hỏng hoặc chưa ổn định → **bỏ N frame đầu** (đo N ở L10.1).

### 2.2 Cấu trúc file JPEG (ITU-T T.81 + JFIF)
![Cấu trúc file JPEG](../img/p1-jpeg-cau-truc.drawio.png)

Các bước nén: RGB→YCbCr → giảm mẫu màu (4:2:2/4:2:0) → chia khối **8×8** → **DCT 2D** → **lượng tử hoá** (chia
cho bảng Q, mất mát ở đây) → **zig-zag** → **RLE** các hệ số 0 → **Huffman**.
Chất lượng/kích thước điều khiển bằng **hệ số scale bảng Q**.

Cảm biến OV5640 làm hết việc này bằng phần cứng; thanh ghi quality scale (QS, thanh ghi 0x4407) đổi bảng Q.

### 2.3 EXIF
APP1 chứa cấu trúc **TIFF** (IFD, tag) bên trong: `DateTimeOriginal`, `ExposureTime`, `ISOSpeedRatings`, `Make`,
`Model`, `Orientation`, thumbnail… Chuẩn CIPA DC-008. Thời gian lấy từ **RTC** của STM32 (cần pin VBAT ở Phase 2).

### 2.4 Shutter lag
![Các mốc tạo nên độ trễ chụp (shutter lag)](../img/p1-shutter-lag.drawio.png)
Mỗi đoạn đo bằng GPIO + analyzer. Máy ảnh thật giảm lag bằng: khoá AE/AF ở S1, **giữ sẵn chế độ capture** (ZSL –
zero shutter lag, cần buffer vòng frame full-res: Phase 2 có SDRAM).

## 3. Các cách chụp

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Đổi sang JPEG full-res, snapshot, buffer cả ảnh trong RAM, rồi ghi | Ch.06 cách G | Đơn giản, an toàn | Ảnh phải vừa RAM (board dev: chất lượng thấp; PCB: SDRAM) | **Dự án (PCB)** |
| B. JPEG full-res, **stream thẳng ra SD** theo chunk trong lúc chụp | Circular DMA + task ghi | Không cần RAM lớn | Thẻ busy 250 ms → mất dữ liệu nếu buffer không đủ | Board dev khi ảnh không vừa RAM; học giới hạn |
| C. Chụp YUV, nén JPEG **bằng phần mềm** | Encoder JPEG viết tay / thư viện nhỏ | Toàn quyền chất lượng, xử lý ảnh trước khi nén (Phase 3) | Chậm (đo!), YUV full-res không vừa RAM → làm theo dải 16 dòng (MCU row) | **Học**, Phase 3 |
| D. Chụp YUV, nén bằng **JPEG codec phần cứng** của H7 | Ngoại vi JPEG + MDMA | Nhanh, cho phép xử lý trước khi nén | Chỉ khi RM0468 có chương JPEG; nhiều khả năng H723 **không có**, kiểm ở L10.7 | Phase 3 |
| E. Chụp **RAW Bayer** | Lưu dữ liệu cảm biến thô (+ header tự định nghĩa, hoặc DNG) | Chất lượng tối đa, tự làm ISP ở PC | File rất lớn; DNG phức tạp | Phase 3: demosaic, AWB tự viết |

**Chọn:** A (đích cuối, trên PCB có SDRAM). Trên board dev làm A ở độ phân giải/chất lượng vừa RAM, và B để học.
C và E là nền cho Phase 3.

## 4. Lab

### L10.1 – Chuỗi chụp cơ bản (lõi)
1. Preview QVGA RGB565 → nhấn S2 → ghi cấu hình JPEG (bắt đầu 1280×720) → bỏ N frame → snapshot → về preview.
2. Đo N tối thiểu: lưu frame 1, 2, 3… sau khi đổi chế độ, xem frame nào hỏng/sai sáng.
3. Ghi file `IMG_0001.JPG` (Ch.08), số thứ tự lưu trong file hoặc quét thư mục khi khởi động.

**Đạt:** 50 ảnh liên tiếp mở được trên PC, không ảnh hỏng.

### L10.2 – Giải mã header JPEG bằng tay (lõi)
1. Lấy một ảnh vừa chụp. Viết script Python (không dùng thư viện ảnh) liệt kê marker, độ dài, nội dung SOF0 (kích
   thước, subsampling), in bảng DQT dạng 8×8.
2. Đổi thanh ghi quality cảm biến → so sánh bảng DQT thay đổi thế nào.
3. Chụp cùng cảnh ở 5 mức quality: kích thước file, nhìn chi tiết (zoom 400%).

**Đạt:** bảng quality → hệ số DQT[0] → kích thước file + ảnh so sánh.

### L10.3 – Shutter lag (lõi)
Đặt GPIO ở từng mốc §2.4, đo 20 lần. Bảng phân rã thời gian. Đề xuất 2 cách giảm lag, thử ít nhất 1 cách
(ví dụ: chuyển cảm biến sang chế độ capture ngay khi S1).

### L10.4 – Thêm EXIF
Tự xây APP1 (IFD0 + Exif IFD) với DateTime từ RTC, Make/Model, ExposureTime đọc từ thanh ghi cảm biến. Chèn trước
dữ liệu JPEG (bỏ APP0 cảm biến nếu có). Kiểm bằng `exiftool` trên PC.

### L10.5 – Stream thẳng ra SD (cách B)
Ảnh 5 MP JPEG lớn hơn RAM: DMA circular 2 × 32 KB → task ghi. Đo xem bao nhiêu % lần chụp thành công. Liên hệ với
max latency ở L8.3. Viết kết luận: vì sao PCB cần SDRAM.

### L10.6 – Tự viết bộ nén JPEG baseline (cách C, rộng nhưng rất giá trị)
Bước dần, mỗi bước kiểm chứng trên PC trước (viết bằng C, chạy trên PC trước, rồi mới lên MCU):
1. DCT 8×8 dạng công thức trực tiếp (O(N⁴)) → so với `scipy.fft.dctn`.
2. DCT nhanh (AAN hoặc tách hàng/cột) bằng số nguyên.
3. Lượng tử hoá với bảng chuẩn trong phụ lục K của T.81, zig-zag, RLE, Huffman với bảng chuẩn.
4. Ghi header đúng thứ tự §2.2. Mở được bằng trình xem ảnh = đạt.
5. Lên MCU: ảnh YUV 640×480 từ cảm biến, nén theo dải 16 dòng. Đo ms/ảnh. Tối ưu bằng SIMD/ITCM, đo lại.

**Bảng:** phiên bản encoder | ms/ảnh VGA | kích thước | PSNR so với ảnh gốc (tính ở PC).

### L10.7 – JPEG codec phần cứng (cách D)
Nếu RM0468 có ngoại vi JPEG: nén frame YUV bằng phần cứng, so tốc độ với L10.6.

### L10.8 – RAW (cách E)
Cấu hình cảm biến RAW8 ở độ phân giải nhỏ, lưu `.raw` + file mô tả (rộng, cao, mẫu Bayer). Script Python demosaic
(bilinear) ra PNG. So với JPEG của cảm biến ở cùng cảnh.

## 5. Nâng cao
- **Progressive JPEG**, **arithmetic coding**, **JPEG XL/HEIF**: vì sao máy ảnh vẫn dùng baseline.
- **Chụp liên tiếp (burst)** và **chụp hẹn giờ/timelapse**: tối ưu cho số ảnh/giây.
- **ZSL**: vòng buffer full-res + chọn frame tại thời điểm S2 (cần SDRAM, Phase 2).
- **Đánh giá chất lượng ảnh**: biểu đồ thử ISO 12233 (in giấy), đo độ nét (MTF) bằng phần mềm mở ở PC. Chuẩn bị Phase 3.

## 6. Tự kiểm tra
1. Ảnh chụp sáng hơn preview gấp đôi. Nguyên nhân khả dĩ trong cơ chế đổi chế độ là gì?
2. Vì sao trong dữ liệu nén JPEG byte FF phải được nhồi thành FF00? Nếu bộ giải mã gặp FFD9 giữa dữ liệu thì sao?
3. Bảng DQT của bạn có hệ số [0] = 2 và hệ số góc phải dưới = 60. Nói gì về các tần số bị bỏ nhiều nhất?
4. Bộ nén phần mềm theo dải 16 dòng cho 4:2:0. Vì sao 16 mà không phải 8?

## 7. Tài liệu
- **ITU-T T.81** (JPEG), JFIF 1.02, **CIPA DC-008** (EXIF).
- OV5640 datasheet + Software Application Note (chế độ capture, JPEG).
- RM0468: JPEG codec (nếu có), RTC.
- Video: **Computerphile** `JPEG DCT`, `JPEG Huffman`; `Branch Education how digital cameras work`; `Reducible JPEG`.

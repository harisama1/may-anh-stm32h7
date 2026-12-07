# Ch.11 – Quay video: MJPEG, container AVI, buffer, điều khiển bitrate

> **Vì sao cần cho máy ảnh:** Quay video là bài toán khó nhất về băng thông: dữ liệu đến đều đặn nhưng thẻ thì lúc nhanh lúc dừng.
>
> **Cần học trước:** Ch.08, Ch.09, Ch.10. · **Thời gian ước tính:** lõi 10 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** File AVI phát được trên PC, mô phỏng buffer bằng dữ liệu thật (số cho Phase 2).

## 1. Mục tiêu

- Quay video MJPEG liên tục ra thẻ, phát được trên PC; biết chính xác bao nhiêu frame rơi và vì sao.
- Hiểu container: RIFF/AVI tới từng byte, và lý do các container khác tồn tại (OpenDML, MP4).
- **Tính** buffer cần thiết từ số đo độ trễ thẻ, **mô phỏng** bằng Python trước khi chạy thật.
- Áp dụng **điều khiển vòng kín**: điều chỉnh chất lượng JPEG theo mức đầy buffer (rate control).

## 2. Nguyên lý

### 2.1 MJPEG
Mỗi frame là một ảnh JPEG độc lập. Không có nén liên khung (inter-frame) như H.264, nên file to hơn 5–10 lần ở cùng chất
lượng [ASSUME], nhưng **encoder đơn giản** (cảm biến làm sẵn) và **mỗi frame tự giải mã được** (dễ chỉnh sửa, chịu lỗi).

### 2.2 AVI (RIFF)
![Cấu trúc file AVI (RIFF)](../img/p1-avi-cau-truc.drawio.png)
- Mọi chunk: 4 byte ID + 4 byte size (little-endian) + dữ liệu + pad chẵn.
- Header chứa **tổng số frame** và **kích thước** mà lúc bắt đầu chưa biết → ghi giá trị tạm, **quay lại sửa (patch)**
  khi dừng. Cần `f_lseek` (Ch.08 cách E).
- `idx1` ghi cuối: phải **giữ index trong RAM** (16 B × số frame: 1 giờ 30 fps = 1.7 MB, không vừa!) → ghi index ra
  file tạm trên thẻ rồi nối vào, hoặc dùng OpenDML (index phân đoạn).
- Giới hạn kích thước: offset trong `idx1` là 32 bit, nên AVI 1.0 không vượt quá 2–4 GB, và nhiều trình phát chỉ đọc ổn
  định dưới 1 GB. FAT32 giới hạn 4 GB mỗi file. Video dài thì chia nhiều file hoặc dùng OpenDML (AVI 2.0).

### 2.3 Thời gian
fps khai báo trong header phải khớp fps thật, nếu không thì video phát nhanh/chậm. Frame rơi → hoặc chèn lại frame trước
(giữ thời gian đúng), hoặc ghi nhận và sửa fps trung bình.

### 2.4 Buffer: từ thống kê độ trễ tới kích thước
Producer: frame size Sᵢ tới đều mỗi 33 ms. Consumer: ghi thẻ với độ trễ ngẫu nhiên theo histogram đo được (L8.3).
Buffer đầy → drop. Đây là **bài toán hàng đợi**. Không cần giải tích: **mô phỏng Monte-Carlo** bằng Python với dữ liệu
thật là đủ chính xác (L11.2).

### 2.5 Rate control
Kích thước frame JPEG phụ thuộc nội dung (cảnh nhiều chi tiết → to). Nếu băng thông thẻ không đủ, **giảm quality**
khi buffer đầy dần, **tăng lại** khi buffer vơi. Đây là vòng điều khiển:
- Biến đo: mức đầy buffer (hoặc bitrate trung bình).
- Biến điều khiển: thanh ghi quality của cảm biến.
- Bộ điều khiển: bang-bang có trễ (hysteresis) → P → PI. Có liên hệ trực tiếp với kiến thức `Control_learning` của bạn.

## 3. Các cách giải

### 3.1 Container

| Cách | Ưu | Nhược | Khi nào |
|---|---|---|---|
| A. File `.mjpeg` thô (nối các JPEG) | Không cần header, mất điện vẫn xem được tới frame cuối | Không có fps/thời gian; ít trình phát hỗ trợ (ffplay được) | Debug, an toàn mất điện |
| B. **AVI 1.0 + idx1** | Phổ biến, đơn giản | Nên giữ mỗi file dưới 1 GB; mất điện thì thiếu `idx1` (nhiều trình phát vẫn đọc được) | **Dự án** |
| C. AVI OpenDML (AVI 2.0) | Vượt 1 GB, index phân đoạn | Phức tạp hơn | Video dài |
| D. MP4/MOV (ISO BMFF) | Chuẩn hiện đại | `moov` ở cuối, mất điện = file hỏng (trừ fragmented MP4) | [DỰ ÁN KHÁC] khi có H.264 (STM32N6) |

### 3.2 Đường dữ liệu

| Cách | Mô tả | Ưu | Nhược |
|---|---|---|---|
| A. Frame buffer pool (mỗi buffer = 1 frame max size) | DCMI JPEG → buffer → queue → Storage | Đơn giản | Lãng phí: buffer theo max size mà frame thường nhỏ hơn |
| B. **Ring buffer byte liên tục** | Frame ghi nối tiếp vào ring lớn; Storage ghi theo khối 32 KB căn cluster | Tận dụng RAM tối đa | DMA phải xử lý vòng quanh ring (MDMA linked-list hoặc 2 phần) |
| C. Ghi index tạm ra file phụ | Index không giữ RAM | Video dài | Thêm một luồng ghi |

### 3.3 Rate control

| Cách | Mô tả |
|---|---|
| A. Quality cố định | Baseline |
| B. Bang-bang + hysteresis | Buffer > 70% → giảm quality 1 nấc; < 30% → tăng |
| C. P / PI | Quality = f(sai lệch bitrate so với mục tiêu) |
| D. Theo khung trước | Dự đoán kích thước frame tới từ frame trước |

**Chọn:** AVI 1.0 (B) + ring buffer (B) + rate control B, rồi thử C. Trên board dev (không SDRAM): mục tiêu VGA 30 fps
hoặc 720p chất lượng thấp. 720p30 đầy đủ là việc của PCB.

## 4. Lab

### L11.1 – MJPEG thô rồi AVI (lõi)
1. Ghi `.mjpeg` thô 10 s VGA. Phát bằng `ffplay -f mjpeg`.
2. Viết `avi_writer` (start/add_frame/stop) **trên PC trước** (C thuần, unit test), với nguồn frame là các JPEG có sẵn.
   Kiểm `ffprobe` không cảnh báo, VLC phát đúng thời lượng.
3. Đưa lên MCU. Quay 60 s.

**Đạt:** `ffprobe` báo đúng fps, số frame = số frame firmware đếm, thời lượng đúng ±1 frame.

### L11.2 – Mô phỏng buffer (lõi)
1. Script Python: đọc histogram độ trễ ghi (L8.3/L8.4) + phân bố kích thước frame thật (log từ L11.1).
2. Mô phỏng 1 giờ với các kích thước buffer 128 KB … 2 MB. Vẽ xác suất drop theo kích thước buffer.
3. Kết luận: buffer tối thiểu cho drop = 0 trong 1 giờ ở 720p30 với thẻ của bạn → **số cho Phase 2 chọn SDRAM**.

### L11.3 – Đo thật và so với mô phỏng (lõi)
Quay 10 phút với buffer bằng RAM còn trống của board dev. Đếm drop thật. So với dự đoán L11.2. Nếu lệch, giải thích.

### L11.4 – Rate control
Quay cảnh thay đổi (từ tường trắng sang lá cây nhiều chi tiết). Cách A vs B vs C: vẽ quality, mức buffer, kích thước
frame theo thời gian. Có dao động (oscillation) không? Chỉnh hysteresis/hệ số.

### L11.5 – Mất điện khi quay
Rút điện giữa chừng: file AVI có phát được không? Thử chiến lược: ghi header tạm hợp lệ định kỳ (cập nhật số frame mỗi
10 s); hoặc tool PC "sửa AVI" quét `00dc` dựng lại idx1. Viết tool sửa bằng Python.

### L11.6 – [Nâng cao] OpenDML hoặc chia file
Quay quá 1 GB: chia file tự động (`VID_0001_01.AVI`, `_02`) hoặc cài OpenDML. So độ phức tạp.

### L11.7 – [DỰ ÁN KHÁC] Đọc cấu trúc MP4
Dùng một file MP4 từ điện thoại, script Python liệt kê box (`ftyp`, `moov`, `mdat`, `trak`…). Giải thích vì sao MP4 không chịu mất điện còn fragmented MP4 thì chịu được.

## 5. Nâng cao
- **Âm thanh**: thêm stream PCM từ micro I2S/PDM (`01wb`), đồng bộ A/V. [Mở rộng v2]
- **Timestamp phần cứng**: dùng timer ghi thời điểm VSYNC từng frame (input capture) → biết chính xác jitter.
- **Variable frame rate** khi thiếu sáng (exposure dài hơn 33 ms).
- **Tại sao H.264 không khả thi trên M7**: ước lượng số phép tính motion estimation cho 720p30 so với 480 MHz. Đây là
  lập luận cho v2 STM32N6.

## 6. Tự kiểm tra
1. Header AVI khai báo 30 fps nhưng thực tế bạn ghi được 27 fps trung bình. Video phát trên PC trông thế nào? Sửa ở đâu?
2. Vì sao chunk AVI phải pad về số chẵn? Nếu quên pad, triệu chứng là gì?
3. Ring buffer 1 MB, mỗi frame ~100 KB, thẻ busy 250 ms. Có drop không ở 30 fps? Tính.
4. Rate control kiểu P với hệ số quá lớn gây gì? Liên hệ với phần ổn định của hệ điều khiển.

## 7. Tài liệu
- Microsoft: *AVI RIFF File Reference*; *OpenDML AVI File Format Extensions*.
- ISO/IEC 14496-12 (ISO BMFF) – đọc phần tổng quan box.
- FFmpeg `ffprobe` documentation (công cụ kiểm tra).
- Video: `AVI file format explained`, `video container vs codec`, `MP4 box structure`.

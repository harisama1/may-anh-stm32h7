# Ch.04 – Video H.264 phần cứng và file MP4

> **Vì sao cần cho máy ảnh:** MJPEG ở Phase 1 cho file to và giới hạn độ phân giải. H.264 nén liên khung, file nhỏ hơn
> nhiều ở cùng chất lượng. Đây là bước từ "máy ảnh tự làm" tới "máy quay thật".
>
> **Cần học trước:** Ch.03, Phase 1 Ch.08, Ch.11 · **Thời gian ước tính:** lõi 15 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** Quay H.264 ra MP4 phát được trên PC/điện thoại, chịu mất điện, bảng so sánh với MJPEG Phase 1.

## 1. Mục tiêu
- Hiểu nén video liên khung: I/P frame, GOP, ước lượng chuyển động, điều khiển bitrate.
- Đóng gói H.264 vào MP4 (ISO BMFF) và làm cho file **chịu mất điện**.
- So sánh với MJPEG: kích thước, chất lượng, CPU, năng lượng.

## 2. Nguyên lý
- **I-frame**: nén độc lập (như JPEG nâng cao). **P-frame**: chỉ mã hoá phần khác so với frame trước, dùng **vector
  chuyển động**. **GOP**: chuỗi từ I tới I kế tiếp. GOP dài thì file nhỏ hơn nhưng tua chậm và lỗi lan xa hơn.
- **Rate control**: CBR (bitrate cố định, hợp ghi thẻ) vs VBR (chất lượng đều hơn). Encoder phần cứng có sẵn bộ điều khiển
  (so với rate control tự viết Phase 1 L11.4).
- **NAL unit**, **SPS/PPS** (thông số luồng); định dạng **Annex B** (start code) vs **AVCC** (độ dài) trong MP4.
- **MP4**: box `ftyp`, `moov` (chỉ mục, thường ở cuối), `mdat` (dữ liệu). Mất điện trước khi ghi `moov` → file hỏng.
  **Fragmented MP4** (`moof` + `mdat` từng đoạn) chịu mất điện.

## 3. Các cách giải

### 3.1 Container
| Cách | Chịu mất điện | Tương thích | Độ khó |
|---|---|---|---|
| A. Luồng `.h264` thô (Annex B) | ✓ | Chỉ ffplay/VLC | Dễ |
| B. MP4 thường (`moov` cuối) | ✗ | Tốt nhất | Vừa |
| C. **Fragmented MP4** | ✓ (mất ≤ 1 đoạn) | Tốt (trình phát hiện đại) | Vừa–khó |
| D. MPEG-TS | ✓ | Tốt | Vừa (dùng trong camera hành trình) |
| E. MP4 thường + ghi `moov` tạm định kỳ | Một phần | Tốt | Khó |

### 3.2 Thông số mã hoá
Thử ma trận: độ phân giải (720p/1080p) × GOP (15/30/60) × bitrate (2/4/8 Mbit/s) × CBR/VBR.

## 4. Lab

### L4.1 – Luồng thô (lõi)
Encoder → `.h264` (Annex B) trên thẻ SD. Phát bằng `ffplay`. Phân tích bằng `ffprobe -show_frames`: I/P, kích thước từng frame.

### L4.2 – MP4 writer tự viết (lõi)
Viết trên PC trước (như AVI ở Phase 1): B rồi C. Unit test với `ffprobe`/MP4Box. Rồi lên N6.

### L4.3 – Mất điện (lõi)
Rút điện giữa lúc quay, 20 lần, cho B, C, D. Bảng: file phát được không, mất bao nhiêu giây.

### L4.4 – Ma trận thông số + so với MJPEG (lõi)
Quay cùng cảnh: kích thước file/phút, chất lượng (PSNR/SSIM so với nguồn, tính bằng ffmpeg trên PC), CPU, dòng điện.
So với MJPEG Phase 1.

### L4.5 – Băng thông thẻ (rộng)
Thẻ ở chế độ UHS-I 1.8 V có được không (N6 SDMMC + chuyển mức?) [CHƯA KIỂM]. Đo tốc độ ghi + độ trễ như Phase 1 L8.3.

## 5. Nâng cao
- **Âm thanh AAC** + đồng bộ A/V.
- **Streaming** (RTSP) qua Ethernet/Wi-Fi: [DỰ ÁN KHÁC].
- **H.265/HEVC**: vì sao không có trên MCU (chi phí tính toán + bản quyền).

## 6. Tự kiểm tra
1. GOP = 60 ở 30 fps. Mất một I-frame do lỗi thẻ. Bao nhiêu giây video bị ảnh hưởng?
2. Vì sao MP4 thường hỏng khi mất điện còn fragmented MP4 thì không?
3. CBR 4 Mbit/s cho cảnh tĩnh và cảnh lá cây rung: chất lượng khác nhau thế nào?

## 7. Tài liệu
- ITU-T H.264 (tổng quan), ISO/IEC 14496-12 (ISO BMFF), 14496-15 (AVC trong MP4).
- RM STM32N6 (video encoder), ví dụ ST.
- Video: `H.264 explained I P B frames`, `how video compression works`, `MP4 fragmented explained`.

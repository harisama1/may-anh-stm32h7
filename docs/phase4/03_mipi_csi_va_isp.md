# Ch.03 – MIPI CSI-2 và ISP phần cứng

> **Vì sao cần cho máy ảnh:** Đây là lý do chính để lên N6. Cảm biến hiện đại dùng MIPI CSI-2 thay cho DVP song song, và
> ISP phần cứng làm (trong vài ms) những gì Phase 3 làm bằng phần mềm. Bạn sẽ so trực tiếp với code của chính mình.
>
> **Cần học trước:** Ch.01–02, Phase 1 Ch.05–06, Phase 3 Ch.01–04 · **Thời gian ước tính:** lõi 15 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** Ảnh từ cảm biến MIPI qua ISP lên màn hình; bảng so sánh ISP phần cứng vs ISP/3A Phase 3.

## 1. Mục tiêu
- Hiểu MIPI CSI-2 từ lớp vật lý (D-PHY) tới gói tin.
- Cấu hình ISP phần cứng, hiểu từng khối tương ứng với chương nào của Phase 3.
- So sánh 3A (AE/AWB/AF) của ST với thuật toán bạn tự viết.

## 2. Nguyên lý

### 2.1 MIPI CSI-2
- **D-PHY**: một cặp vi sai clock + 1–4 cặp vi sai dữ liệu (lane). Hai chế độ: tốc độ cao (HS, điện áp nhỏ ~200 mV) để
  truyền ảnh, và năng lượng thấp (LP) để báo hiệu.
- **Gói tin**: short packet (đầu/cuối frame, đầu/cuối dòng) và long packet (dữ liệu dòng) có **Data Type** (RAW8/RAW10/
  YUV422…) và **Virtual Channel**, có kiểm lỗi (ECC header + CRC dữ liệu).
- So với DVP: ít dây hơn, nhanh hơn nhiều, ít nhiễu (vi sai), nhưng PCB khó hơn (Ch.07).

### 2.2 ISP phần cứng của N6 [CHƯA KIỂM: tên khối và thứ tự trong RM]
Các khối dự kiến: black level, bad pixel, demosaic, AWB gain, CCM, gamma, thống kê cho 3A, scale/crop, nhiều đầu ra
(ảnh lớn để lưu + ảnh nhỏ để preview/AI). ST cung cấp thư viện 3A và công cụ tuning [CHƯA KIỂM tên công cụ].

### 2.3 Cảm biến
Dev kit đi kèm một module camera MIPI [CHƯA KIỂM loại]. Các lựa chọn khác: IMX219, IMX335, OV5640 bản MIPI. Kiểm hàng VN
và **tài liệu đăng ký thanh ghi** (nhiều cảm biến Sony không công khai datasheet đầy đủ).

## 3. Các cách giải

### 3.1 Dùng ISP thế nào
| Cách | Ưu | Nhược |
|---|---|---|
| A. **ISP + thư viện 3A của ST, tuning bằng công cụ ST** | Nhanh, chất lượng của hãng | Hộp đen |
| B. ISP phần cứng + **3A của bạn** (từ Phase 3) dùng thống kê phần cứng | Học sâu, so sánh trực tiếp | Phải hiểu thống kê ISP |
| C. Bỏ qua ISP: lấy RAW, xử lý phần mềm trên M55 Helium | So sánh với Phase 3 trên lõi mới | Chậm hơn ISP |

Làm **cả ba**, đo cùng bảng thử R1–R9 của Phase 3.

## 4. Lab

### L3.1 – Ảnh đầu tiên (lõi)
Ví dụ ST: cảm biến → CSI → ISP → màn hình. Rồi project của bạn với lớp `camera_if` (Ch.02).

### L3.2 – Đọc gói CSI-2 (lõi)
Đọc thanh ghi trạng thái/lỗi của khối CSI (ECC, CRC). Cố tình cấu hình sai số lane hoặc data type → quan sát lỗi.

### L3.3 – ISP từng khối (lõi)
Bật/tắt từng khối ISP, chụp lại, đối chiếu với code Phase 3 Ch.01 (cùng ảnh RAW). Bảng: khối | tham số | kết quả phần cứng vs Python của bạn.

### L3.4 – 3A: A vs B vs C (lõi)
Chạy bảng R1–R9 (Phase 3 Ch.10). Bảng so sánh: chất lượng + thời gian + CPU load.

### L3.5 – [Rộng] Tuning
Dùng công cụ tuning của ST hiệu chuẩn CCM/AWB cho cảm biến của bạn với bảng màu. So ΔE với CCM tự hiệu chuẩn ở Phase 3 L1.3.

## 5. Nâng cao
- **C-PHY** và CSI-2 v2+ (điện thoại cao cấp).
- **Nhiều camera** qua virtual channel.
- **HDR cảm biến** (DOL-HDR, staggered).

## 6. Tự kiểm tra
1. Vì sao MIPI dùng tín hiệu vi sai biên độ nhỏ thay vì CMOS 3.3 V như DVP?
2. Tăng từ 2 lane lên 4 lane được gì, mất gì (PCB, công suất)?
3. ISP phần cứng nhanh hơn, vậy có lý do gì vẫn tự viết 3A?

## 7. Tài liệu
- MIPI CSI-2 / D-PHY (bản đặc tả đầy đủ chỉ cho thành viên MIPI; dùng tài liệu tóm tắt công khai + chương CSI trong RM của ST).
- RM STM32N6 (CSI, ISP/DCMIPP), tài liệu ISP/3A của ST, datasheet cảm biến.
- Video: `MIPI CSI-2 explained`, `D-PHY HS LP mode`, `STM32N6 ISP`.

# Ch.05 – Camera và LCD trên PCB: đầu nối, mức logic, nguồn sạch, đèn nền

> **Vì sao cần cho máy ảnh:** Đây là hai khối "mắt" và "màn hình". Sai pinout đầu nối FPC là cháy module, còn sai mức
> logic thì camera chạy chập chờn theo nhiệt độ.
>
> **Cần học trước:** Ch.01–02, Phase 1 Ch.05 (OV5640), Ch.07 (LCD) · **Thời gian ước tính:** lõi 8 h · rộng thêm 6 h
>
> **Kết quả bàn giao:** Sheet `camera` và `lcd`, bảng pinout đã đối chiếu với module thật.

## 1. Mục tiêu

- Chọn đầu nối FPC đúng (bước chân, tiếp điểm trên/dưới) và đối chiếu pinout với module đã mua ở Phase 1.
- Quyết định **mức điện áp I/O** giữa OV5640 và STM32 bằng tính toán, có so sánh các cách.
- Thiết kế đèn nền LCD đúng theo thông số panel.

## 2. Nguyên lý

### 2.1 Đầu nối FPC
- Module OV5640 phổ biến dùng FPC **24 chân bước 0.5 mm**. Có **hai kiểu tiếp điểm**: trên (top contact) và dưới
  (bottom contact). Chọn sai thì cáp phải lật, pinout thành ngược thứ tự.
- Có **nhiều biến thể pinout** của "module OV5640 24 chân". **Chỉ tin pinout đo trên module bạn đang có** (Phase 1 O2).

### 2.2 Mức logic giữa cảm biến và MCU
- DOVDD của OV5640 quyết định mức logic DVP và SCCB. DOVDD tối đa của OV5640 [CHƯA KIỂM: ~3.0 V], nên **không** cho
  chạy 3.3 V.
- STM32 ở VDD = 3.3 V: ngưỡng V_IH ≈ 0.7 × VDD ≈ 2.31 V [CHƯA KIỂM]. Cảm biến ra V_OH ≈ DOVDD − vài trăm mV.
  Biên = V_OH(min) − V_IH(min). Phải tính bằng số thật từ hai datasheet.

### 2.3 Nhiễu nguồn → nhiễu ảnh
Gợn trên AVDD ở tần số nguồn xung (1–2 MHz) có thể hiện thành **sọc/nhiễu cố định** trong ảnh. Vì vậy dùng LDO PSRR cao
(Ch.02) + đặt LDO **gần đầu nối camera**, tụ theo datasheet cảm biến.

### 2.4 LCD
- Panel ILI9341 2.4–2.8" trên module có header thì dễ. Panel trần có **FPC 37–40 chân** [CHƯA KIỂM pinout theo panel].
- **Đèn nền**: các LED song song (cần điện trở hạn dòng + MOSFET PWM) hoặc nối tiếp (cần **boost LED driver**). Tra
  "backlight V_F, I_F" trong datasheet panel.
- Chân TE (tearing) nên đưa về MCU (Phase 1 L7.3).

## 3. Các cách giải

### 3.1 Mức I/O camera

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. **DOVDD = 2.8 V, MCU 3.3 V, nối thẳng** | Dựa vào V_IH ≤ V_OH | Ít linh kiện | Biên hẹp, phải tính; MCU xuất 3.3 V vào cảm biến (XCLK, PWDN, RESET, SCCB) có thể **vượt** mức cho phép | Chỉ khi tính ra biên đủ **và** các chân MCU→cảm biến được giới hạn |
| B. Cả hệ thống chạy VDD = 3.0 V | Giảm VDD toàn board, DOVDD 2.8 V | Biên tốt hơn, chân ra MCU ≤ 3.0 V | SD/SDRAM/LCD phải chịu 3.0 V (kiểm từng datasheet) | Đáng cân nhắc, phải kiểm mọi linh kiện |
| C. Dịch mức bằng IC | SN74LVC/TXS (hai chiều tự động) / bus switch | Tách biệt điện áp rõ ràng | Thêm trễ (ảnh hưởng PCLK cao), thêm chân, IC tự động hướng không hợp tín hiệu nhanh | Khi DOVDD = 1.8 V |
| D. DOVDD = 1.8 V + dịch mức | Dùng 1.8 V như module điện thoại | Ít nhiễu, ít công suất | Bắt buộc dịch mức | [DỰ ÁN KHÁC] cảm biến chỉ 1.8 V |
| E. Điện trở nối tiếp giới hạn dòng trên các chân MCU → cảm biến | Hạn dòng qua diode bảo vệ | Rẻ | Không phải giải pháp "đúng chuẩn" | Board thử nghiệm |

**Chọn:** quyết định **bằng số**: L5.2 tính biên cho A và B, kiểm "absolute maximum ratings" chân I/O OV5640. Nếu A vi
phạm absolute max khi MCU xuất 3.3 V vào XCLK/SCCB, chọn B hoặc C cho các chân chiều MCU → cảm biến.

### 3.2 Đầu nối LCD

| Cách | Ưu | Nhược |
|---|---|---|
| A. Header 2.54 mm cho module ILI9341 có sẵn | Dễ, thay module được | To, dày |
| B. **FPC cho panel trần** | Gọn, giống sản phẩm thật | Phải tìm panel + datasheet pinout, khó thay |
| C. Board-to-board connector + board LCD riêng | Linh hoạt cơ khí | Thêm một PCB |

### 3.3 Đèn nền
| Cách | Khi nào |
|---|---|
| Điện trở + MOSFET PWM | LED song song, V_F ≈ 3.0–3.2 V, nguồn 3.3 V hơi sát → kiểm |
| Driver boost LED (TPS61160 hoặc tương đương) | LED nối tiếp, dòng chính xác, hiệu suất cao |
| Nguồn từ VSYS (pin) + điện trở | Tránh tải lên rail 3V3 |

## 4. Lab

### L5.1 – Đối chiếu pinout module (lõi)
Dùng module OV5640 Phase 1: đo thông mạch từ chân FPC tới các điểm đã biết (GND, nguồn, chân DVP qua firmware toggle).
Lập bảng pinout của **chính module này**. Chọn đầu nối FPC 24P 0.5 mm đúng kiểu tiếp điểm, có hàng VN.

### L5.2 – Tính biên mức logic (lõi)
Từ datasheet OV5640 (V_OH/V_OL/V_IH/V_IL, absolute max) và DS H723: tính biên cho cách A và B ở cả hai chiều. Kết luận có
số. Nếu chọn B: kiểm SDRAM, thẻ SD, ILI9341, flash, IC nguồn có chạy ở 3.0 V không.

### L5.3 – Vẽ sheet `camera` (lõi)
LDO 2.8 V + 1.5 V đặt sát đầu nối, tụ theo datasheet OV5640, điện trở nối tiếp 22–33 Ω trên XCLK (gần MCU) và PCLK (gần
cảm biến) [ASSUME, giảm ringing], pull-up SCCB về DOVDD, load switch cho cả khối camera (tắt hẳn khi không dùng), test
point VSYNC/HREF/PCLK.

### L5.4 – Vẽ sheet `lcd` (lõi)
Theo panel chọn ở 3.2. Đèn nền theo 3.3 với tính dòng. TE về EXTI. RESET từ MCU. Load switch.

### L5.5 – [Rộng] Mô phỏng ringing PCLK
KiCad ngspice: nguồn xung 24 MHz sườn 2 ns, đường truyền (mô hình T-line) 50 mm, tải tụ 5 pF. So có/không điện trở
nối tiếp 33 Ω. Đây là bài học về khi nào cần termination.

## 5. Nâng cao
- **Đặt camera ở đâu trên board** khi chưa có cơ khí: trục quang học, ống kính không bị che, cáp FPC uốn được.
- **Chống nhiễu cho cảm biến**: tách GND analog? (thường **không** tách mặt GND; dùng một mặt GND liền + đặt linh kiện hợp lý). Đọc MT-031.
- **MIPI CSI-2** cho Phase 4: cặp vi sai 100 Ω, cân chiều dài trong cặp và giữa các lane.

## 6. Tự kiểm tra
1. Bạn mua đầu nối FPC kiểu bottom contact nhưng module cần top contact. Chuyện gì xảy ra khi cắm cáp? Có hỏng không?
2. MCU xuất 3.3 V vào chân XCLK của cảm biến có absolute max = DOVDD + 0.3 V = 3.1 V. Dòng chạy đi đâu? Hậu quả lâu dài?
3. Vì sao LDO camera nên đặt gần đầu nối chứ không phải gần buck-boost?

## 7. Tài liệu
- Datasheet OV5640 (điện áp, I/O, absolute max), datasheet đầu nối FPC (Hirose/Molex/hãng có hàng VN).
- Datasheet panel LCD + ILI9341, datasheet driver LED nếu dùng.
- Board tham chiếu ST có đầu nối camera (STM32H7B3I-DK / STM32H747I-DISCO).
- Video: **Phil's Lab** `camera interface PCB`, `level shifting explained`.

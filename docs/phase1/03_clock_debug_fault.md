# Ch.03 – Clock, khởi động, kênh debug, phân tích lỗi (fault)

> **Vì sao cần cho máy ảnh:** Mọi ngoại vi chạy theo clock: sai clock thì UART ra rác, SD lỗi, USB không nhận. Khi chương trình sập, bạn cần biết nó sập ở dòng nào.
>
> **Cần học trước:** Ch.01, Ch.02. · **Thời gian ước tính:** lõi 6 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Clock 480 MHz đã kiểm chứng, hàm xử lý lỗi (fault handler) chỉ ra dòng code gây lỗi, kênh log không làm lệch thời gian thực.

## 1. Mục tiêu

- Tính tay được cấu hình PLL cho SYSCLK, và clock riêng (kernel clock) cho DCMI/SDMMC/USB/FMC/I2C.
- Biết vì sao muốn chạy 480 MHz phải đổi điện áp lõi (VOS) và wait state của flash, và đúng thứ tự.
- Dùng được 6 kênh debug, biết kênh nào ảnh hưởng thời gian thực ít nhất.
- Bắt được mọi loại fault, đọc thanh ghi để chỉ ra **dòng code gây lỗi**.

## 2. Nguyên lý

### 2.1 Nguồn clock

| Nguồn | Tần số | Đặc điểm |
|---|---|---|
| HSI | 64 MHz | RC nội, sai số ~1%, có sẵn khi reset |
| CSI | 4 MHz | RC tiết kiệm năng lượng |
| HSE | Thạch anh trên board (FK STM32H750VBT6: 25 MHz? **kiểm schematic**) | Chính xác (ppm) |
| HSI48 | 48 MHz | Cho USB, hiệu chỉnh bằng CRS theo gói SOF |
| LSE | 32.768 kHz | RTC |
| LSI | ~32 kHz | Watchdog IWDG |

### 2.2 PLL

```
f_ref = f_src / DIVM          (yêu cầu nằm trong dải ref của PLL, xem RM: PLLxRGE)
f_vco = f_ref × (DIVN + FRACN/8192)   (trong dải VCO: wide/medium)
f_P = f_vco / DIVP,  f_Q = f_vco / DIVQ,  f_R = f_vco / DIVR
```

H7 có 3 PLL. Mỗi PLL có 3 đầu ra P/Q/R. Ngoại vi chọn **kernel clock** từ nhiều nguồn khác nhau, độc lập với clock bus.
Ví dụ: SDMMC chọn PLL1Q hoặc PLL2R, USB chọn HSI48 hoặc PLL3Q.

**Bài tập tay (bắt buộc trước khi mở CubeMX):** với HSE = 25 MHz, tìm DIVM/DIVN/DIVP cho SYSCLK = 480 MHz; PLL1Q cho
SDMMC = 200 MHz (để chia ra 50 MHz cho thẻ); PLL3Q = 48 MHz cho USB. Kiểm tra mọi giới hạn trong datasheet (dải VCO,
dải f_ref, max của từng bus: ở 480 MHz thì AXI/AHB tối đa 240 MHz, APB tối đa 120 MHz). Rồi so với CubeMX.

### 2.3 VOS và flash latency

- Tần số càng cao cần điện áp lõi càng cao. H750 chỉ chạy **480 MHz** ở **VOS0**, và chỉ với chip
  **revision V**; chip revision Y tối đa 400 MHz [CHƯA KIỂM: đọc mã revision in trên chip, bảng "General operating
  conditions" của datasheet và errata].
- Flash cần **wait state** (LATENCY) và **WRHIGHFREQ** phù hợp với tần số AXI.
- **Thứ tự đúng khi tăng tần số:** tăng VOS → chờ VOSRDY → tăng flash latency → mới đổi clock. Khi giảm thì ngược lại.
  Sai thứ tự → hard fault ngẫu nhiên hoặc đọc flash sai.

### 2.4 Khởi động và nguồn reset

`RCC_RSR` cho biết lý do reset: chân NRST, power-on, brown-out, IWDG, WWDG, software, low-power.
Đọc và log giá trị này **ngay đầu main**, rồi xoá cờ (RMVF). Sau này watchdog reset sẽ hiện rõ trong log (Ch.15).

### 2.5 Exception và fault của Cortex-M7

| Fault | Khi nào | Thanh ghi |
|---|---|---|
| MemManage | Vi phạm MPU, thực thi vùng XN | `CFSR.MMFSR`, `MMFAR` |
| BusFault | Truy cập địa chỉ không tồn tại, lỗi bus | `CFSR.BFSR`, `BFAR` (nếu `BFARVALID`) |
| UsageFault | Lệnh không hợp lệ, chia 0 (nếu bật `DIV_0_TRP`), unaligned (nếu bật `UNALIGN_TRP`), trạng thái Thumb sai | `CFSR.UFSR` |
| HardFault | Fault leo thang (handler kia chưa bật), hoặc fault trong fault | `HFSR` |

Khi exception xảy ra, phần cứng **tự đẩy 8 word** vào stack: R0, R1, R2, R3, R12, LR, **PC**, xPSR (thêm 18 word FPU
nếu dùng FPU và lazy stacking). `PC` trong frame là địa chỉ lệnh gây lỗi, hoặc lệnh kế tiếp. Giá trị `EXC_RETURN` trong
LR cho biết dùng MSP hay PSP. Handler cần chọn đúng stack.

**Imprecise BusFault:** do write buffer, lỗi ghi được báo **muộn**, nên PC chỉ tới lệnh sau. Đặt `DISDEFWBUF` trong
`ACTLR` để biến nó thành precise (chỉ khi debug, vì chậm).

## 3. Các cách giải

### 3.1 Cấu hình clock

| Cách | Ưu | Nhược | Khi nào |
|---|---|---|---|
| A. CubeMX Clock Configuration | Kiểm lỗi tự động, nhanh | Không hiểu vì sao | Dự án |
| B. Tự ghi thanh ghi RCC/PWR/FLASH | Hiểu thứ tự, bootloader nhỏ gọn | Dễ sai | Lab L3.2, bootloader |
| C. Đổi clock lúc chạy (DVFS) | Tiết kiệm năng lượng | Mọi ngoại vi phụ thuộc clock phải cấu hình lại | Ch.14 |

### 3.2 Kênh debug / log

| Cách | Nguyên lý | Tốn thời gian CPU | Ưu | Nhược | Khi nào |
|---|---|---|---|---|---|
| A. UART `printf` chặn | Gửi từng byte, chờ TXE | Rất lớn (115200 baud: ~87 µs/byte) | Đơn giản | Phá thời gian thực | Bring-up |
| B. UART + ring buffer + DMA | `printf` ghi vào ring, DMA gửi nền | Nhỏ (chỉ format chuỗi) | Thực tế nhất | Mất log nếu crash trước khi gửi | **Dự án** |
| C. SWO/ITM | Lõi gửi qua chân SWO, ST-Link nhận | Rất nhỏ | Không tốn UART | Cần chân PB3; ST-Link V2 clone thường không có SWO | Nếu có chân |
| D. SEGGER RTT | Ring buffer trong RAM, debugger đọc qua SWD | Gần 0 | Nhanh nhất, không cần chân | Cần debugger đang gắn; OpenOCD/pyOCD hỗ trợ | Đo timing nhạy |
| E. Semihosting | Lệnh `BKPT` → debugger thực thi I/O | Cực lớn (ms) | Đọc/ghi file trên PC | Treo nếu không có debugger | [DỰ ÁN KHÁC] test trên host |
| F. GPIO + logic analyzer | Toggle chân ở điểm cần đo | ~1 chu kỳ | Chính xác nhất cho thời gian | Không mang thông tin | **Đo timing** |
| G. USB CDC | Như B qua USB | Nhỏ | Không cần adapter | Mất khi USB reset | Sau Ch.12 |
| H. Log nhị phân (tokenized, kiểu "defmt") | Gửi ID chuỗi + tham số, PC dịch lại | Rất nhỏ | Log dày đặc mà không chậm | Phải có công cụ PC | [Nâng cao] |

**Chọn:** B cho log thường, F cho đo thời gian, D khi cần log dày mà không làm lệch timing.

## 4. Lab

### L3.1 – Clock tay và đo bằng MCO (lõi)
1. Tính tay cấu hình 480 MHz (bảng §2.2).
2. **Vấn đề:** logic analyzer 24 MS/s chỉ đo tin cậy tín hiệu ≤ 4–6 MHz (Ch.00). Bộ chia MCO tối đa chia 15,
   nên 480 MHz / 15 = 32 MHz vẫn quá nhanh. Không thể nhìn trực tiếp SYSCLK.
3. **Cách đo gián tiếp (đúng nguyên lý):** cho một timer chạy từ SYSCLK tạo xung vuông **1 kHz** (tính PSC/ARR từ tần
   số bạn *tin là* SYSCLK). Đo xung đó bằng logic analyzer. Analyzer có thạch anh riêng nên là "thước đo độc lập".
   Nếu đo được đúng 1.000 kHz thì SYSCLK đúng như bạn tính. Lệch 1% nghĩa là clock lệch 1%.
4. Xuất **HSE/10** (2.5 MHz) ra MCO1 và đo trực tiếp để chắc thạch anh chạy.
5. Lặp bước 3 khi SYSCLK lấy từ **HSI** thay vì HSE. So hai sai số: RC nội lệch khoảng 1%, thạch anh lệch vài chục ppm.
   Ghi lại vì sao điều này quan trọng với UART tốc độ cao và USB.

**Đạt:** bảng giá trị tính tay = CubeMX = đo được (sai số ghi rõ).

### L3.2 – Clock bằng thanh ghi, cố tình sai thứ tự
1. Viết `clock_init()` không HAL: bật HSE, cấu hình PLL1, đổi VOS, flash latency, switch SYSCLK.
2. Đảo thứ tự: chuyển lên 480 MHz **trước** khi tăng VOS/latency. Quan sát (có thể chạy được ở nhiệt độ phòng!).
   Thảo luận vì sao "chạy được" không có nghĩa là đúng (margin, nhiệt độ, từng con chip).

### L3.3 – Fault handler đầy đủ (lõi)
1. Viết `HardFault_Handler` bằng assembly ngắn: chọn MSP/PSP theo bit 2 của LR, gọi hàm C nhận con trỏ stack frame.
2. Hàm C in: R0–R3, R12, LR, PC, xPSR, CFSR, HFSR, MMFAR, BFAR. Lưu thêm vào **backup SRAM** để đọc sau reset (Ch.15).
3. Gây lần lượt: đọc địa chỉ 0xA000 0000 (không tồn tại), chia 0 (bật trap), nhảy tới hàm có bit Thumb = 0,
   ghi vào vùng MPU cấm, unaligned `LDRD`.
4. Với mỗi lỗi: dùng `arm-none-eabi-addr2line -e fw.elf <PC>` chỉ ra dòng code.

**Đạt:** bảng 5 lỗi → giá trị CFSR → dòng code. Giải thích một trường hợp imprecise.

### L3.4 – So sánh 6 kênh log
Cùng một vòng lặp gửi 100 dòng log 40 ký tự trong khi một timer ngắt 10 kHz đo jitter (DWT ghi thời điểm vào ISR).
Chạy với A, B, C (nếu có), D, F, G (sau Ch.12).
**Bảng:** thời gian CPU mỗi dòng log, jitter tối đa của ISR, log có mất không.

### L3.5 – [Nâng cao] Log tokenized
Macro `LOG(id, a, b)` chỉ gửi 1 byte id + 2 tham số. Script Python giữ bảng id → chuỗi (sinh lúc build). So sánh với B.

### L3.6 – Đồng hồ thời gian thực (RTC), cần cho EXIF và tên file (lõi)
**Nguyên lý ngắn:** RTC là bộ đếm giờ/ngày nằm trong *backup domain*. Domain này được nuôi bằng chân **VBAT**
(pin cúc áo) khi mất nguồn chính, và chạy bằng thạch anh **LSE 32.768 kHz** (2¹⁵ Hz, chia 15 lần cho 2 là đúng
1 Hz). Board dev có chân BAT, nên có thể gắn pin để giữ giờ.

| Cách giữ thời gian | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Đếm tick SysTick từ lúc bật | Biến đếm ms | Không cần phần cứng | Mất khi reset, trôi theo clock | Đo thời gian tương đối |
| B. **RTC + LSE + VBAT** | Lịch phần cứng (giờ, ngày, tháng, năm) | Giữ giờ khi tắt máy, tiêu thụ µA | Cần thạch anh + pin; phải đặt giờ lần đầu | **Dự án** |
| C. RTC + LSI | Như B nhưng dùng RC nội | Không cần thạch anh | Trôi rất nhanh (vài %/ngày) | Chỉ khi không có LSE |
| D. Đặt giờ từ PC qua USB CDC | Lệnh `time set` hoặc tự đồng bộ khi cắm USB | Không cần nút chỉnh giờ | Cần PC | **Kết hợp với B** |

Các bước:
1. Bật LSE, chọn LSE làm clock RTC, cấu hình prescaler cho 1 Hz. Lưu ý: muốn ghi vào backup domain phải mở khoá
   bằng bit `DBP` trong `PWR_CR1`.
2. Lần khởi động đầu tiên (đánh dấu bằng một thanh ghi backup) thì đặt giờ. Các lần sau **không** khởi tạo lại.
3. Đo độ trôi: so với giờ PC sau 24 h. Tính ra ppm.
4. Rút nguồn chính (giữ pin VBAT) rồi cắm lại: giờ còn đúng không?

**Đạt:** độ trôi < 20 ppm (khoảng 1.7 s/ngày) [ASSUME, tuỳ thạch anh]; giờ còn sau khi mất nguồn chính.

## 5. Nâng cao
- **Clock security system (CSS)**: HSE hỏng → tự chuyển HSI + ngắt NMI. Thử rút/chạm vào thạch anh (cẩn thận).
- **Spread spectrum PLL** (giảm EMI): dùng phần phân số FRACN của PLL để điều biến tần số (RM0433 phần PLL). Liên quan Phase 2 EMC.
- **Jitter của PLL** và ảnh hưởng tới XCLK camera (Ch.05).
- **Core dump**: lưu cả stack vào flash/SD khi crash, phân tích bằng GDB trên PC.

## 6. Tự kiểm tra
1. Bạn đổi SYSCLK từ 480 xuống 240 MHz để tiết kiệm pin. UART log ra ký tự rác. Vì sao, và ngoại vi nào khác bị theo?
   Ngoại vi nào **không** bị, nhờ kernel clock riêng?
2. Vì sao USB không chạy được ổn định với HSI48 khi chưa bật CRS?
3. Một BusFault báo `BFARVALID = 0` và `IMPRECISERR = 1`. PC trong stack frame có tin được không? Làm gì tiếp?
4. Fault xảy ra trong ISR đang dùng MSP còn main dùng PSP (RTOS). Handler đọc nhầm stack thì in ra gì?

## 7. Tài liệu
- RM0433: RCC, PWR (VOS), FLASH (latency), DBGMCU, mục Exceptions trong PM0253.
- DS STM32H750: bảng clock limits, operating conditions.
- AN2867: thiết kế mạch thạch anh (dùng ở Phase 2).
- Video: `STM32H7 OLT RCC`, `STM32 PLL clock configuration explained`, Samek bài về exceptions/interrupts,
  `Memfault Cortex-M fault debugging` (giải thích, không phải chứng cứ).

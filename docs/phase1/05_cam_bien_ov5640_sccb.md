# Ch.05 – Cảm biến ảnh OV5640: nguyên lý, nguồn, XCLK, SCCB, cấu hình thanh ghi

> **Vì sao cần cho máy ảnh:** Trước khi lấy được ảnh, phải bật nguồn cảm biến đúng trình tự, cấp clock và "nói chuyện" được với nó.
>
> **Cần học trước:** Ch.03, Ch.04 (timer). · **Thời gian ước tính:** lõi 8 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** Driver OV5640: đọc chip ID, cấu hình QVGA RGB565, bật test pattern sọc màu.

## 1. Mục tiêu

- Hiểu chuỗi tạo ảnh trong cảm biến CMOS: ánh sáng → điện tích → số → ISP → RGB/YUV/JPEG.
- Bật nguồn đúng trình tự, cấp XCLK, nói chuyện được với cảm biến qua SCCB bằng **5 cách**.
- Hiểu nguồn gốc "bảng thanh ghi khởi tạo" và tự kiểm chứng từng nhóm thanh ghi, thay vì copy mù.
- Xuất được **test pattern** (sọc màu) để kiểm tra đường dữ liệu mà không phụ thuộc ống kính/ánh sáng.

## 2. Nguyên lý

### 2.1 Cảm biến CMOS và rolling shutter
- Mỗi pixel là một photodiode. Thời gian tích luỹ điện tích = **thời gian phơi sáng (exposure)**.
- Trước mỗi pixel có một **lọc màu Bayer** (RGGB): mỗi pixel chỉ đo một màu. Màu đầy đủ được **nội suy (demosaic)**.
- **Rolling shutter**: các dòng được reset và đọc lần lượt, nên vật chuyển động nhanh bị nghiêng ("jello"), và đèn huỳnh
  quang 50 Hz gây sọc ngang (**banding**). OV5640 có bộ chống banding 50/60 Hz.
- Giá trị số = (điện tích × **analog gain**) → ADC 10 bit → **digital gain**.

### 2.2 ISP bên trong OV5640
![Chuỗi ISP bên trong OV5640](../img/p1-isp-ov5640.drawio.png)
Phase 3 bạn sẽ **tắt** AEC/AWB tự động và tự viết vòng điều khiển. Phase 1 dùng chế độ tự động của cảm biến.

### 2.3 Giao tiếp DVP (chi tiết ở Ch.06)
D[7:0] (dùng 8 trong 10 bit), **PCLK** (clock dữ liệu), **HREF** (dòng hợp lệ), **VSYNC** (đầu frame), **XCLK** (clock
vào cảm biến), **SIO_C/SIO_D** (SCCB), **PWDN**, **RESETB**.

### 2.4 Nguồn và trình tự bật (thời gian chính xác: datasheet OV5640, mục power up sequence)
- Ba rail: **AVDD 2.8 V** (analog), **DOVDD 1.8 V hoặc 2.8 V** (I/O, quyết định mức logic DVP!), **DVDD 1.5 V**
  (lõi số, có thể dùng regulator nội).
- Module mua sẵn thường có LDO trên module hoặc cần board chủ cấp. **Kiểm ở Ch.00 (câu hỏi shop).**
- **Mức logic:** nếu DOVDD = 2.8 V thì chân DVP ra mức cao 2.8 V. STM32 ở 3.3 V đọc 2.8 V là mức cao (ngưỡng VIH
  khoảng 0.7×VDD = 2.31 V, đối chiếu bảng I/O của datasheet H750) → tạm ổn nhưng **biên độ hẹp**. Tính biên trong nhật ký. Nếu DOVDD = 1.8 V
  thì **không đọc được** nếu thiếu dịch mức. Đây là quyết định cho Phase 2.
- Trình tự điển hình: cấp DOVDD → AVDD → DVDD, giữ PWDN cao/RESETB thấp, chờ, nhả PWDN, chờ, nhả RESETB, chờ ≥ 20 ms
  rồi mới SCCB. Đúng thời gian phải lấy từ datasheet.

### 2.5 XCLK
OV5640 nhận XCLK khoảng 6–27 MHz (thường 24 MHz). PLL trong cảm biến nhân lên thành clock hệ thống
và PCLK. **PCLK ra không bằng XCLK**: nó do cấu hình PLL + định dạng + độ phân giải quyết định.

### 2.6 SCCB
- Gần giống I2C: 2 dây, địa chỉ 7 bit **0x3C** (ghi 0x78 / đọc 0x79), **thanh ghi 16 bit**, dữ liệu 8 bit.
- Ghi: `START, 0x78, REG_H, REG_L, DATA, STOP`.
- Đọc: `START, 0x78, REG_H, REG_L, STOP, START, 0x79, DATA, NACK, STOP`. SCCB gốc không có ACK theo nghĩa I2C
  ("don't care" bit) và có thể cần **STOP thay vì repeated-start** giữa pha ghi địa chỉ và pha đọc. Thử cả hai (L5.2).
- Chip ID: thanh ghi **0x300A = 0x56, 0x300B = 0x40**.
- Tốc độ: thường ≤ 400 kHz.

### 2.7 Bảng thanh ghi khởi tạo: từ đâu ra?
Có hàng trăm thanh ghi. Nguồn hợp lệ theo thứ tự tin cậy:
1. **OmniVision**: datasheet + *OV5640 Software Application Note* + *Auto Focus Camera Module Application Note*.
   Đây là tài liệu của hãng, dù thường lưu truyền không chính thức.
2. **Driver Linux mainline** `drivers/media/i2c/ov5640.c`: đã qua review công khai, dùng trên SoC thương mại. Dùng để
   *đối chiếu*, không phải chứng cứ cuối.
3. Driver Espressif `esp32-camera` (nhà sản xuất chip, có test trên board của họ): đối chiếu thêm.
4. Code trên mạng / code mẫu shop: **chỉ dùng làm bài tập tìm lỗi.**

**Firmware AF**: OV5640 bản AF có một MCU nhỏ bên trong. Phải **nạp firmware AF** (khoảng 4 KB, do OmniVision cấp)
vào RAM cảm biến qua SCCB mỗi lần bật, rồi điều khiển bằng lệnh ở thanh ghi lệnh 0x3022 (app note AF). Lưu ý **bản quyền**
blob firmware khi public repo: không commit blob nếu giấy phép không cho, mà ghi hướng dẫn lấy.

## 3. Các cách giải

### 3.1 Tạo XCLK

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. MCO1/MCO2 | Xuất nguồn clock (HSE/PLL) qua bộ chia ra chân | Không tốn timer, jitter thấp nếu từ HSE | Chân MCO cố định; chia số nguyên, nên 24 MHz từ HSE 25 MHz không ra chẵn | Board đã đi dây XCLK tới chân MCO |
| B. Timer PWM 50% | TIM ở tần số cao, ARR = 1 | Chân linh hoạt | Tần số = f_tim/k, ít lựa chọn; jitter theo PLL | Chân XCLK là kênh timer |
| C. Thạch anh/oscillator riêng 24 MHz trên module | Module tự có | Không phụ thuộc MCU | Tốn linh kiện, không tắt được để tiết kiệm | Một số module có sẵn |
| D. PLL riêng (PLL2/PLL3) → MCO | Dành một PLL để có đúng 24 MHz | Đúng tần số | Tốn một PLL | Khi cần tần số chính xác |

**Chọn:** theo chân board đã đi dây (Ch.00). Trên PCB chọn A hoặc D.

### 3.2 Giao tiếp SCCB

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. HAL I2C blocking `HAL_I2C_Mem_Write/Read` (địa chỉ thanh ghi 16 bit) | HAL làm hết | Nhanh có kết quả | Chặn CPU; repeated-start có thể không hợp SCCB | **Bring-up** |
| B. HAL I2C IT | Ngắt từng byte | Không chặn | Ngắt dày | Khi ghi trong lúc làm việc khác |
| C. I2C + DMA cho bảng dài | DMA đẩy dữ liệu | CPU rảnh | Mỗi thanh ghi là một giao dịch riêng nên DMA ít lợi | Học, nạp firmware AF (ghi liên tiếp nhiều byte) |
| D. LL/thanh ghi I2C tự viết | Tự điều khiển START/STOP/NBYTES/RELOAD | Hiểu I2C v2 của STM32 (TIMINGR, AUTOEND) | Công sức | Hiểu sâu, sửa lỗi SCCB |
| E. Bit-bang GPIO | Tự tạo SCL/SDA bằng GPIO open-drain | Kiểm soát tuyệt đối (STOP thay repeated-start, clock stretching) | Chậm, tốn CPU | Cứu nguy khi I2C phần cứng không hợp; [DỰ ÁN KHÁC] chip lạ |

**Chọn:** A khi bring-up → D cho driver cuối (hiểu và kiểm soát) → E làm lab so sánh.

### 3.3 Cách đưa bảng thanh ghi vào firmware

| Cách | Ưu | Nhược |
|---|---|---|
| Mảng `{reg, val}` trong flash, ghi tuần tự | Đơn giản | Khó biết nhóm nào làm gì |
| Bảng có nhóm + chú thích nguồn (datasheet trang, app note mục) | Kiểm chứng được | Mất công |
| Hàm cấu hình theo tham số (`set_resolution()`, `set_format()`) tính ra giá trị thanh ghi | Linh hoạt, như driver Linux | Phải hiểu sâu từng thanh ghi |

**Chọn:** bắt đầu bằng bảng có chú thích, dần chuyển sang hàm tham số cho phần độ phân giải/định dạng/PLL.

## 4. Lab

### L5.1 – Nguồn và trình tự bật (lõi)
1. Đo các rail của module bằng đồng hồ (nếu có điểm đo).
2. Viết `ov5640_power_on()`: PWDN/RESET theo datasheet. Logic analyzer ghi PWDN, RESETB, XCLK.
3. So thời gian đo với yêu cầu datasheet, ghi bảng "yêu cầu vs đo".

### L5.2 – Đọc chip ID bằng 5 cách SCCB (lõi: A, D; rộng: B, C, E)
1. Cấu hình I2C 100 kHz. Tính TIMINGR tay (hoặc dùng CubeMX rồi giải thích từng trường).
2. Đọc 0x300A/0x300B bằng A. Logic analyzer + bộ giải mã I2C, chụp lại giao dịch.
3. Cách D tự viết; thử **repeated-start** vs **STOP + START** khi đọc.
4. Cách E bit-bang: tạo hàm `sccb_write16/read16`. So thời gian một lần đọc với A.
5. Cách C: ghi 256 byte liên tiếp (vùng firmware AF nếu có bản AF) bằng DMA.

**Đạt:** cả 5 cách đọc ra 0x5640; ảnh giao dịch từ analyzer; bảng thời gian.

### L5.3 – Phục hồi bus I2C
1. Mô phỏng kẹt bus: ngắt giữa lúc đọc (reset MCU khi cảm biến đang kéo SDA thấp).
2. Viết `i2c_bus_recover()`: chuyển SCL sang GPIO, phát tối đa 9 xung clock cho tới khi SDA nhả, tạo STOP, cấu hình lại I2C.

**Đạt:** sau 20 lần reset ngẫu nhiên, lần nào cũng đọc lại được chip ID.

### L5.4 – Ghi bảng khởi tạo và kiểm chứng (lõi)
1. Lấy bảng khởi tạo cho **QVGA RGB565** từ app note OmniVision; đối chiếu driver Linux.
2. Ghi rồi **đọc lại toàn bộ** để so (một số thanh ghi tự xoá/đổi, nên ghi chú ngoại lệ).
3. Đo bằng timer input capture: **PCLK** (nếu quá cao thì đo VSYNC → tính fps, và HREF → số dòng).
4. Tính: fps lý thuyết từ cấu hình PLL so với fps đo.

**Đạt:** fps đo khớp tính toán ±5%.

### L5.5 – Test pattern (lõi)
Bật thanh ghi test pattern (color bar, thanh ghi 0x503D). Ở Ch.06 bạn chụp frame này và **kiểm bằng checksum/so mẫu**:
mỗi cột sọc có giá trị RGB biết trước. Đây là cách kiểm đường dữ liệu không phụ thuộc ống kính/ánh sáng.

### L5.6 – Khám phá ISP
Đổi lần lượt và quan sát (sau khi có preview Ch.07): AEC on/off + exposure tay, AWB on/off + gain R/G/B tay,
gamma, độ bão hoà, mirror/flip, chống banding 50 Hz dưới đèn huỳnh quang. Ghi ảnh trước/sau.

### L5.7 – Nạp firmware AF (nếu module có AF)
Nạp blob qua SCCB (cách C), kiểm tra trạng thái firmware, gửi lệnh single-AF, đo thời gian lấy nét.

## 5. Nâng cao
- Đọc **MIPI CSI-2** (giao tiếp khác của chính OV5640): chuẩn bị cho STM32N6 ở v2.
- Hiểu **PLL của cảm biến** và tự tính PCLK cho từng chế độ; giảm PCLK để giảm overrun (Ch.06).
- **Windowing/cropping và binning/skipping**: lấy vùng giữa cảm biến (zoom số không mất chất lượng), hoặc gộp pixel để tăng fps.
- **Đọc RAW Bayer** (RAW8) để tự làm demosaic ở Phase 3.

## 6. Tự kiểm tra
1. SCCB đọc được chip ID nhưng không có PCLK. Liệt kê 4 nguyên nhân theo thứ tự kiểm tra, và cách loại trừ từng cái.
2. DOVDD = 2.8 V, STM32 ở 3.3 V. Tính biên nhiễu mức cao theo VOH min của cảm biến và VIH min của STM32 (tra cả hai datasheet).
3. Vì sao đổi độ phân giải từ QVGA lên 5 MP làm fps tối đa giảm, dù XCLK không đổi?
4. Ảnh dưới đèn LED rẻ tiền có sọc ngang chạy chậm. Cơ chế vật lý là gì? Thanh ghi nhóm nào xử lý?

## 7. Tài liệu
- OV5640 datasheet (OmniVision): Power, SCCB, Register tables, Test pattern.
- OV5640 Software Application Note, Auto Focus Camera Module Application Note (OmniVision).
- Linux `drivers/media/i2c/ov5640.c`, Espressif `esp32-camera` (đối chiếu).
- RM0433: I2C (TIMINGR), RCC (MCO).
- NXP UM10204 *I2C-bus specification* (chuẩn I2C gốc).
- Video: `how image sensor works rolling shutter`, `Bayer filter demosaicing explained`, `I2C protocol explained`.

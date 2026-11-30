# Ch.07 – Hiển thị: LCD 8080 qua FMC, SPI, chuyển màu, scale, đồ hoạ

> **Vì sao cần cho máy ảnh:** Người dùng nhìn qua màn hình để ngắm. Màn hình còn tranh băng thông bus với camera, nên làm sai sẽ gây mất frame.
>
> **Cần học trước:** Ch.02, Ch.06. · **Thời gian ước tính:** lõi 8 h · rộng thêm 15 h
>
> **Kết quả bàn giao:** Viewfinder chạy ≥ 20 fps có chữ hiển thị trạng thái, bảng so sánh các cách đẩy pixel.

## 1. Mục tiêu

- Hiểu LCD có controller (GRAM) khác LCD RGB (không GRAM) thế nào, và vì sao dự án chọn 8080.
- Cấu hình FMC giả SRAM để nói chuyện với ILI9341: tự **tính timing** từ datasheet.
- Đẩy pixel ra màn hình bằng **6 cách vận chuyển**, chuyển YUV→RGB bằng **6 cách**, scale bằng **4 cách**. Đo hết.
- Làm giao diện máy ảnh: viewfinder + overlay (chế độ, pin, số ảnh) không rách hình.

## 2. Nguyên lý

### 2.1 Các kiểu giao tiếp LCD
| Kiểu | Dây | Framebuffer ở đâu | Ví dụ |
|---|---|---|---|
| SPI | 4–5 | Trong LCD (GRAM) | ST7789 1.54" của shop |
| **8080 song song (MCU interface)** | 8/16 data + CS, RS(D/C), WR, RD | Trong LCD (GRAM) | **ILI9341** |
| RGB song song (DPI) | 16–24 data + HSYNC, VSYNC, DE, PCLK | **Trong MCU** (LTDC quét liên tục) | Panel 4.3" 480×272 |
| MIPI DSI | Cặp vi sai | Tuỳ | Màn điện thoại; [v2 N6] |

### 2.2 Bus 8080
Ghi một byte: kéo **CS** thấp, đặt **RS** (0 = lệnh, 1 = dữ liệu), đặt D[7:0], tạo xung **WR** thấp→cao (dữ liệu chốt
ở cạnh lên). Theo bảng 8080 write timing của datasheet ILI9341: chu kỳ ghi tối thiểu `twc` = 66 ns, `twrl` = 15 ns, `twrh` = 15 ns.
→ Tối đa khoảng **15 MB/s** với bus 8 bit → QVGA RGB565 (153.6 KB) ≈ **10 ms/frame** lý thuyết.

Lệnh quan trọng: `0x2A` CASET (cột), `0x2B` PASET (dòng), `0x2C` RAMWR (ghi GRAM), `0x36` MADCTL (xoay/đảo/BGR),
`0x3A` COLMOD (16/18 bit), `0x35` bật **TE** (tearing effect).

### 2.3 FMC giả SRAM điều khiển 8080
FMC bank 1 ở chế độ SRAM/NOR, bus 8 bit: **NE1→CS, NOE→RD, NWE→WR, D[7:0]→D[7:0], một chân địa chỉ Ax→RS**.
- **Mẹo dùng chân địa chỉ làm RS:** LCD không có "địa chỉ", nó chỉ cần biết byte đang gửi là *lệnh* hay *dữ liệu*.
  Ta nối chân RS của LCD vào một chân địa chỉ FMC, gọi là `FMC_Ax`. Khi CPU ghi vào một địa chỉ có bit tương ứng
  bằng 0, chân Ax ra mức thấp, LCD hiểu là **lệnh**. Bit đó bằng 1 thì chân Ax ra mức cao, LCD hiểu là **dữ liệu**.
- **Ví dụ tính, bus 8 bit, RS nối vào A16:**
  - Địa chỉ lệnh = `0x6000 0000` (bit 16 = 0).
  - Địa chỉ dữ liệu = `0x6000 0000 + (1 << 16)` = `0x6001 0000` (bit 16 = 1).
- **Bus 16 bit thì khác:** FMC coi mỗi ô nhớ rộng 2 byte, nên chân A0 của FMC ứng với **bit 1** của địa chỉ CPU
  (bit 0 của CPU chọn byte cao/thấp trong ô). Chân A16 khi đó ứng với bit 17, nên địa chỉ dữ liệu là
  `0x6000 0000 + (1 << 17)` = `0x6002 0000`. Đây là lỗi rất hay gặp khi đổi bus 8 → 16 bit. Kiểm lại quy tắc này trong
  RM0468 phần FMC (address mapping).
- Trong code: định nghĩa hai con trỏ `volatile uint8_t *LCD_CMD` và `*LCD_DATA` trỏ vào hai địa chỉ trên. Câu hỏi
  cho bạn: vì sao bắt buộc phải có `volatile` ở đây (gợi ý: Ch.01b, compiler có thể gộp hai lần ghi liên tiếp)?
- Timing: `ADDSET` (thời gian thiết lập địa chỉ), `DATAST` (độ rộng xung WR), tính theo chu kỳ HCLK của FMC.
  **Tự tính**: với f_FMC = 137.5 MHz (7.3 ns/chu kỳ) [ASSUME], DATAST ≥ ceil(15 ns / 7.3) … và tổng ≥ twc.
- MPU: vùng FMC phải là **Device** (Ch.02 §2.4).

### 2.4 Tearing
LCD tự quét GRAM ra màn ở khoảng 60–70 Hz. Nếu bạn ghi GRAM đúng lúc nó đang quét qua vùng đó, nửa trên là frame mới,
nửa dưới là frame cũ: **rách hình**. Giải pháp: dùng chân **TE** báo LCD bắt đầu quét → bắt đầu ghi ngay sau đó, và
ghi nhanh hơn tốc độ quét.

### 2.5 Không gian màu
- **RGB565**: 5 bit R, 6 bit G, 5 bit B. Mắt nhạy với xanh lá nhất nên G nhiều bit hơn.
- **YUV422 (YUYV)**: 2 pixel dùng chung U, V: `Y0 U Y1 V`. Chuyển đổi (BT.601 dải đầy đủ, đúng loại JPEG/JFIF dùng):
  `R = Y + 1.402 V'`, `G = Y − 0.344 U' − 0.714 V'`, `B = Y + 1.772 U'`, với U' = U − 128, V' = V − 128.
- Vì sao cảm biến cho YUV: JPEG làm việc trên YUV; mắt nhạy độ sáng hơn màu nên giảm mẫu màu.

## 3. Các cách giải

### 3.1 Vận chuyển pixel tới LCD

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Bit-bang 8080 bằng GPIO (BSRR) | CPU tự tạo CS/RS/WR | Hiểu bus 8080 tận gốc | Chậm, chân data phải nằm cùng port để ghi 1 lần | Lab |
| B. FMC, CPU ghi từng pixel | `*LCD_DATA = px` | Nhanh, code đơn giản | CPU bận suốt thời gian truyền | Vẽ overlay nhỏ |
| C. FMC + DMA/MDMA mem→FMC | DMA nguồn tăng, đích cố định | CPU rảnh | Cache: clean nguồn trước khi DMA | **Viewfinder có xử lý** |
| D. FMC + DMA2D | DMA2D copy + **đổi định dạng pixel** (PFC) + blend overlay | Một lần truyền làm cả chuyển màu + vẽ chữ | DMA2D luôn **tăng** địa chỉ đích, không ghi lặp vào một địa chỉ. Mẹo: nối RS vào chân địa chỉ **cao** (ví dụ A18), khi đó cả cửa sổ 256 KB có bit 18 = 1 đều là "dữ liệu", đủ chứa một frame 153.6 KB | Phải chọn chân RS ngay từ Ch.00; đáng thử |
| E. DCMI-DMA → FMC trực tiếp | Ch.06 cách F | Zero-copy | Không xử lý ảnh | Viewfinder đơn giản |
| F. SPI LCD (ST7789 của shop): polling / IT / DMA | Bus nối tiếp khoảng 50–60 MHz (bảng SPI timing của datasheet ST7789) | Ít chân | Chậm hơn 8080 ~2–4 lần | [DỰ ÁN KHÁC] thiết bị ít chân |
| G. [DỰ ÁN KHÁC] LTDC + panel RGB | MCU giữ framebuffer, LTDC quét | Màn lớn, mượt, nhiều lớp | Tốn RAM (SDRAM), ~20 chân | Thiết bị có màn > 3.5" |

### 3.2 Chuyển YUV422 → RGB565

| Cách | Nguyên lý | Chu kỳ/pixel (bạn đo ở L7.5) |
|---|---|---|
| A. Float | Công thức §2.5 trực tiếp | ? |
| B. Fixed-point số nguyên | Hệ số × 2^8, dịch phải | ? |
| C. Bảng tra (LUT) | Tính trước `1.402·V'` cho 256 giá trị V (4 bảng) | ? |
| D. SIMD DSP của M7 | `__SMLAD`, `__USAT`, `__UQADD8` xử lý 2 pixel/lệnh | ? |
| E. DMA2D PFC với đầu vào YCbCr (kiểm trong RM0468 phần DMA2D) | Phần cứng | ? |
| F. **Không chuyển**: cảm biến xuất thẳng RGB565 | Đẩy việc sang ISP cảm biến | 0 |

**Chọn:** F cho viewfinder (rẻ nhất). A–E là bài học về tối ưu hoá; dùng lại ở Phase 3 (xử lý ảnh từ YUV).

### 3.3 Scale ảnh cho vừa màn 320×240

| Cách | Nguyên lý | Chất lượng | Tốc độ |
|---|---|---|---|
| A. Scaler ISP của cảm biến | Cảm biến xuất đúng 320×240 | Tốt (có lọc) | Miễn phí |
| B. DCMI byte/line select | Bỏ 1/2 pixel, 1/2 dòng | Răng cưa (aliasing) | Miễn phí |
| C. Nearest neighbor bằng CPU | Lấy pixel gần nhất | Răng cưa | Nhanh |
| D. Bilinear / box filter bằng CPU | Trung bình có trọng số | Mịn | Chậm hơn |

DMA2D không có chức năng co giãn ảnh, nên không có trong bảng này.

### 3.4 Thư viện giao diện

| Cách | Ưu | Nhược |
|---|---|---|
| A. Tự viết: vẽ chữ bitmap font, hình chữ nhật, icon | Hiểu mọi thứ, nhẹ | Ít tính năng |
| B. LVGL | Widget đầy đủ, phổ biến | Học API; cần buffer |
| C. TouchGFX (ST) | Công cụ thiết kế đồ hoạ, tối ưu cho STM32 + DMA2D | Nặng, gắn với hệ ST |

**Chọn:** A cho overlay máy ảnh (đơn giản: chữ + icon); B làm lab [DỰ ÁN KHÁC] để biết khi nào cần.

## 4. Lab

### L7.1 – Bit-bang 8080 rồi FMC (lõi: FMC)
1. Nối ILI9341 8080 theo pin map Ch.00. Đầu tiên bit-bang (cách A): reset, đọc ID (lệnh 0xD3), init, tô màu.
2. Chuyển sang FMC: tính ADDSET/DATAST tay, ghi lý do. Tô màu toàn màn, đo thời gian bằng DWT.
3. Giảm dần DATAST tới khi lỗi xuất hiện. Ghi biên.

**Bảng:** cách | thời gian tô 320×240 | MB/s | biên timing.

### L7.2 – Cache/MPU với FMC (lõi, cùng L2.4)
FMC vùng Normal vs Device. Ghi lại hiện tượng (nếu có).

### L7.3 – DMA ra LCD + chống rách (lõi)
1. Cách C: buffer QVGA → MDMA/DMA → FMC. Đo thời gian, CPU load.
2. Nối chân TE (nếu module có) vào EXTI. Bắt đầu DMA ở cạnh TE. So sánh video quay màn hình (điện thoại slow-motion) có/không TE.
3. Thử cách D (DMA2D → FMC) và ghi kết luận.

### L7.4 – Viewfinder hoàn chỉnh (lõi)
Kết hợp Ch.06: cảm biến QVGA RGB565 → (cách E zero-copy) hoặc (DCMI → buffer → DMA → LCD). Đo fps viewfinder, độ trễ
"vẫy tay → màn hình" (quay điện thoại 240 fps, đếm frame).

### L7.5 – 6 cách chuyển màu
Cảm biến YUV422 QVGA. Cài A–F §3.2, cùng một frame, so kết quả pixel (sai số tối đa so với float) + chu kỳ/pixel.
**Đạt:** bảng đủ 6 cách + giải thích bằng assembly vì sao cách nhanh nhất lại nhanh.

### L7.6 – 4 cách scale
Cảm biến VGA → màn QVGA bằng A–D. Chụp màn hình bằng điện thoại một ảnh có nhiều sọc mảnh (bàn phím, vải) để thấy aliasing.

### L7.7 – Overlay và font
Vẽ chữ "REC 00:12", "★ 123", icon pin lên viewfinder mà không rách. Gợi ý: vẽ overlay vào buffer trước khi DMA, hoặc chỉ cập nhật vùng nhỏ (dirty rectangle).

### L7.8 – [DỰ ÁN KHÁC] SPI LCD
Dùng LCD 1.54" của shop: polling vs IT vs DMA, SPI clock tối đa ổn định. So với FMC.

### L7.9 – [DỰ ÁN KHÁC] LVGL
Port LVGL lên LCD 8080, làm menu cài đặt. Đo RAM/flash dùng.

## 5. Nâng cao
- **Gamma và hiệu chỉnh màu LCD**: lệnh gamma của ILI9341, màn TN vs IPS (góc nhìn).
- **Đèn nền PWM**: tần số PWM ảnh hưởng tới camera quay màn (flicker) và mắt người.
- **Partial update + dirty rect** cho UI tiết kiệm năng lượng.
- Đọc datasheet ILI9341 phần **power-on sequence** và chế độ ngủ: dùng ở Ch.14.

## 6. Tự kiểm tra
1. Bạn nối RS vào A16, bus 8 bit. Địa chỉ ghi dữ liệu là gì? Nếu đổi FMC sang bus 16 bit mà không đổi địa chỉ, chuyện gì xảy ra?
2. Viewfinder bị "đảo màu xanh–đỏ". Hai nguyên nhân phần mềm khả dĩ (ở LCD và ở cảm biến)?
3. Vì sao DMA ra LCD gây overrun DCMI (Ch.06) dù hai việc dùng hai stream khác nhau?
4. LCD quét 70 Hz, cảm biến 30 fps. Có cần đồng bộ hoàn hảo không? Rách hình xảy ra ở điều kiện nào?

## 7. Tài liệu
- ILI9341 datasheet (Ilitek): 8080 timing, command list, TE.
- RM0468: FMC (SRAM/NOR), DMA2D, LTDC.
- AN về FMC/LCD của ST (ví dụ AN2790 cho FSMC dòng F1, nguyên lý tương tự) [tìm AN mới cho H7].
- ITU-R BT.601 (chuyển YUV↔RGB).
- Video: `ILI9341 8080 parallel FMC STM32`, `STM32 DMA2D Chrom-ART OLT`, `YUV color space explained`.

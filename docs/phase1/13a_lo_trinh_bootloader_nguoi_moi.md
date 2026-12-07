# Lộ trình học bootloader cho người mới bắt đầu

> **Mục tiêu cuối:** nạp firmware cho board FK STM32H750VBT6 qua **USB** hoặc **UART**, không cần cắm dây ST-Link mỗi lần.
> Về sau, tự viết được bootloader của riêng mình (Ch.13).
>
> **Bạn tự làm mọi bước** (cài, đọc, nối dây, gõ lệnh, viết code). Tài liệu này chỉ chỉ đường: xem gì, đọc gì,
> làm gì, đúng thì thấy gì. Xong mỗi chặng thì gửi kết quả để kiểm tra rồi mới sang chặng sau.

## Bản đồ

| Chặng | Học gì | Cần viết code? | Thời gian ước tính |
|---|---|---|---|
| 0 | Chuẩn bị: công cụ + tài liệu | Không | 1–2 h |
| 1 | Kiến thức nền: chương trình nằm ở đâu, chip khởi động thế nào | Không | 2–3 h |
| 2 | **Cách đọc tài liệu kỹ thuật cho bài bản**, áp dụng vào bootloader | Không | 3–4 h |
| 3 | Thực hành cấp 1: dùng bootloader ROM của ST (nạp qua USB và UART) | Không | 2–3 h |
| 4 | Thực hành cấp 2: app tự nhảy vào bootloader, khỏi bấm nút | Có, ít | 3–5 h (cần xong Ch.01 L1.1 trước) |
| 5 | Cấp 3: bootloader tự viết | Có | Theo Ch.13 |

---

## Chặng 0 – Chuẩn bị (bạn tự làm)

### 0.1 Công cụ
Người mới nên dùng **một công cụ có giao diện** trước, hiểu rồi mới chuyển sang dòng lệnh.

| Thứ tự | Công cụ | Vì sao | Kiểm tra |
|---|---|---|---|
| 1 | **STM32CubeProgrammer** (st.com, cần tài khoản ST) | Một chương trình làm được cả 3 đường: ST-Link, UART, USB. Có giao diện, dễ thấy đang làm gì | Mở được; trong ô kết nối có các lựa chọn ST-LINK, UART, USB |
| 2 | Luật udev cho ST-Link và cho STM32 ở chế độ DFU | Linux mới cho người dùng thường mở thiết bị USB | Kết nối được mà không cần `sudo` |
| 3 | `stm32flash`, `dfu-util` (dòng lệnh, chặng 3 phần sau) | Hiểu công cụ giao diện làm gì bên dưới | `stm32flash -h`, `dfu-util -V` (dfu-util đã có sẵn) |

Gợi ý khi cài CubeProgrammer trên Linux: file tải về là trình cài Java hoặc `.zip` có file cài. Đọc `README` hoặc
hướng dẫn cài trong user manual **UM2237** (tài liệu của chính CubeProgrammer). Bản cài thường kèm sẵn file luật udev:
tìm thư mục `Drivers/rules` trong thư mục đã cài.

### 0.2 Tài liệu cần tải (st.com, bằng trình duyệt), lưu vào `datasheets/`

| Ưu tiên | Tài liệu | Loại | Dùng cho chặng |
|---|---|---|---|
| 1 | **AN2606**: STM32 microcontroller system memory boot mode | Application note | 2, 3 |
| 1 | **RM0433**: reference manual STM32H750/733… | Reference manual | 1, 2 |
| 1 | **Datasheet STM32H750VB** | Datasheet | 2 |
| 1 | **Schematic board FK STM32H750VBT6** (xin shop) | Schematic | 2, 3 |
| 2 | **AN3155**: USART protocol used in the STM32 bootloader | Application note | 2, 3 |
| 2 | **AN3156**: USB DFU protocol used in the STM32 bootloader | Application note | 2, 3 |
| 2 | **UM2237**: STM32CubeProgrammer user manual | User manual | 0, 3 |
| 3 | **PM0253**: Cortex-M7 programming manual | Programming manual | 1, 4 |

Ghi tên file, phiên bản (Rev), ngày tải vào `datasheets/README.md`. **Phiên bản quan trọng:** khi hỏi lại hoặc ghi chú,
luôn nói "RM0433 Rev X, trang Y".

### 0.3 Bài tập nhỏ đầu tiên: máy đang thấy gì?
Máy bạn đang có `/dev/ttyACM0`. Tìm xem nó là gì:
1. Rút board ra, chạy `ls /dev/ttyACM*`. Cắm lại, chạy lại. Cái nào xuất hiện thêm?
2. Chạy `lsusb` trước và sau khi cắm: dòng nào mới xuất hiện? Ghi lại VID:PID.
3. Chạy `sudo dmesg | tail -20` ngay sau khi cắm: kernel gọi nó là thiết bị gì?

**Câu hỏi:** board mới mua đã có sẵn chương trình mẫu của shop chưa? Vì sao một thiết bị USB lại hiện thành
`/dev/ttyACM0` (gợi ý: class USB CDC-ACM, sẽ học ở Ch.12)?

**Xong chặng 0 khi:** CubeProgrammer mở được, có đủ tài liệu ưu tiên 1, trả lời được câu hỏi 0.3.

---

## Chặng 1 – Kiến thức nền (xem video trước, đọc sau)

### 1.1 Bạn cần hiểu 5 ý
1. **Firmware là gì, nằm ở đâu:** một dãy byte được ghi vào bộ nhớ **flash** bên trong chip, ở địa chỉ `0x0800 0000`.
2. **Bản đồ bộ nhớ:** mọi thứ trong chip (flash, RAM, thanh ghi ngoại vi, ROM của ST) đều có **địa chỉ** riêng.
3. **Bảng vector:** khi reset, CPU đọc 2 số đầu tiên ở địa chỉ khởi động: số thứ nhất là con trỏ stack, số thứ hai là
   địa chỉ hàm đầu tiên phải chạy.
4. **Chân BOOT0:** quyết định "địa chỉ khởi động" là flash (chạy chương trình của bạn) hay **system memory**
   (chạy bootloader ST ghi sẵn trong ROM lúc sản xuất).
5. **Bootloader:** một chương trình nhỏ chạy trước, có nhiệm vụ nhận firmware mới (qua UART/USB…) và ghi vào flash.

### 1.2 Video (tìm trên YouTube theo từ khoá)
| Thứ tự | Kênh / từ khoá | Để ý điều gì |
|---|---|---|
| 1 | **Quantum Leaps – Miro Samek**, từ khoá `Modern Embedded Systems Programming startup code` và `vector table` | CPU làm gì từ lúc reset tới `main()` |
| 2 | Kênh **STMicroelectronics**, từ khoá `STM32 boot modes`, `STM32 system memory bootloader` | Chân BOOT0, system memory, các cổng bootloader hỗ trợ |
| 3 | Từ khoá `STM32 memory map explained` | Flash ở đâu, RAM ở đâu, ROM bootloader ở đâu |
| 4 | Kênh **STMicroelectronics**, từ khoá `STM32CubeProgrammer tutorial` | Giao diện của công cụ bạn sẽ dùng ở chặng 3 |

Xem xong, **tự viết 5 ý ở 1.1 bằng lời của bạn** vào `phase1_module/nhat_ky/ch13.md`, mỗi ý 2–3 câu.

### 1.3 Đọc (ngắn, để khớp video với tài liệu thật)
- **RM0433**, chương *Memory and bus architecture*: chỉ xem **hình bản đồ bộ nhớ** (memory map). Tìm địa chỉ flash,
  AXI SRAM, và vùng "System memory".
- **RM0433**, mục *Boot configuration* (dùng tìm kiếm `Boot configuration` hoặc `BOOT0` trong PDF). Đọc trọn mục này.

**Xong chặng 1 khi:** trả lời được câu hỏi tự kiểm tra cuối tài liệu (câu 1, 2).

---

## Chặng 2 – Đọc tài liệu kỹ thuật cho bài bản

### 2.1 Mỗi loại tài liệu trả lời câu hỏi gì
| Loại | Ví dụ | Trả lời câu hỏi | Không có gì |
|---|---|---|---|
| **Datasheet (DS)** | STM32H750 datasheet | Chip **có** gì: chân nào làm được gì, điện áp, dòng, tần số tối đa, gói | Cách lập trình ngoại vi |
| **Reference manual (RM)** | RM0433 | Ngoại vi **hoạt động thế nào**, từng thanh ghi, từng bit | Thông số điện |
| **Programming manual (PM)** | PM0253 | Lõi CPU (Cortex-M7): lệnh, ngắt, cache, MPU | Ngoại vi của ST |
| **Application note (AN)** | AN2606, AN3155 | **Làm một việc cụ thể** thế nào, có ví dụ, bảng tổng hợp | Mô tả đầy đủ thanh ghi |
| **User manual (UM)** | UM2237 | Dùng một **công cụ** hay **board** thế nào | Lý thuyết chip |
| **Errata (ES)** | Errata H74x/75x | Lỗi silicon đã biết và cách tránh | — |
| **Schematic board** | FK STM32H750VBT6 | Chân nào của chip **thật sự nối** tới đâu trên board | — |

Quy tắc: **AN để hiểu nhanh, RM/DS để kiểm chính xác, schematic để biết board của mình nối gì.**

### 2.2 Phương pháp 3 lượt (áp dụng cho mọi tài liệu)
1. **Lượt lướt (10–15 phút):** đọc mục lục, phần giới thiệu, nhìn hết hình và bảng. Chưa cố hiểu chi tiết.
   Mục tiêu: biết tài liệu có những phần nào, phần nào liên quan tới câu hỏi của mình.
2. **Lượt tìm (có câu hỏi trước):** viết sẵn danh sách câu hỏi (mục 2.4), dùng Ctrl+F tìm từ khoá, nhảy tới đúng mục.
3. **Lượt sâu:** đọc kỹ chỉ những mục đã tìm thấy, đọc cả chú thích bảng (footnote), vì điều kiện quan trọng hay nằm ở đó.

### 2.3 Cách ghi chú (bắt buộc, dùng lại cho báo cáo)
Trong `phase1_module/nhat_ky/ch13.md`, mỗi câu hỏi một dòng theo mẫu:

```
| Câu hỏi | Trả lời (lời của bạn) | Nguồn: tài liệu Rev, mục, bảng/hình, trang |
```

Không có nguồn thì chưa tính là trả lời được. Chỗ nào hai tài liệu nói khác nhau: ghi cả hai, đánh dấu ⚠ để hỏi lại.

### 2.4 Danh sách đọc cho bootloader (theo thứ tự) và câu hỏi phải trả lời

**Bước A. AN2606, phần chung (đầu tài liệu)**
- Lướt mục lục: tài liệu chia thành phần chung và **mỗi dòng chip một chương riêng**.
- Câu hỏi:
  1. "Bootloader activation pattern" là gì? H750 dùng pattern nào?
  2. Bootloader nghe trên nhiều cổng cùng lúc: nó chọn cổng nào bằng cách nào?
  3. Thoát khỏi bootloader để chạy chương trình của mình bằng cách nào?

**Bước B. AN2606, chương 63 STM32H74xxx/75xxx** (trang 342–347: Bảng 145, Hình 80, Bảng 146)
- Câu hỏi:
  4. Bảng cấu hình bootloader: liệt kê **mọi cổng** (USART nào, USB, I2C, SPI, FDCAN) và **chân** của từng cổng.
  5. USART1 dùng chân nào? Có khớp header TX/RX trên board không (đối chiếu schematic ở bước E)?
  6. USB DFU có **bắt buộc thạch anh HSE** không? Nếu có thì tần số nào? Board của bạn dùng thạch anh bao nhiêu?
  7. Bootloader cấu hình clock hệ thống thế nào khi chạy (bảng bootloader clock / settings)?
  8. Địa chỉ system memory và **phiên bản bootloader** (bootloader ID) của dòng này là gì?

**Bước C. RM0433, mục Boot configuration** (đã đọc ở chặng 1)
  9. BOOT0 = 0 và BOOT0 = 1 thì chip khởi động từ đâu? Giá trị mặc định của `BOOT_ADD0`, `BOOT_ADD1`?
  10. Option bytes là gì, nằm ở đâu, có bị xoá khi xoá flash không?

**Bước D. AN3155 (UART)**
  11. Định dạng khung truyền: bao nhiêu bit, **parity** gì, baud tối đa?
  12. PC gửi byte gì đầu tiên để bootloader tự dò baud? Bootloader trả lời gì nếu đồng ý (ACK) và không đồng ý (NACK)?
  13. Lệnh **Get** và **Get ID** trả về những gì?

**Bước E. Schematic board FK STM32H750VBT6**
  14. BOOT0 nối thế nào: có nút? có điện trở kéo xuống? giá trị bao nhiêu?
  15. Header 4 chân TX/RX nối chân nào của chip?
  16. Cổng USB-C nối vào PA11/PA12 của chip, hay qua một IC USB-UART?

**Bước F. Datasheet STM32H750**
  17. Tra bảng chân (pinout): PA9, PA10, PA11, PA12 có những chức năng nào? Có chịu được 5 V không (cột I/O structure)?

**Bước G. AN3156 (USB DFU)**: lướt
  18. "Alternate setting" trong DFU là gì, bootloader ST có những alt setting nào?

**Xong chặng 2 khi:** bảng ghi chú có đủ 18 câu, mỗi câu có nguồn. Gửi bảng để kiểm tra trước khi sang chặng 3.

---

## Chặng 3 – Thực hành cấp 1: bootloader ROM của ST

Chưa cần chương trình của riêng bạn: chỉ **kết nối, đọc thông tin, đọc flash, xoá flash**.

### 3.1 Qua ST-Link trước (để có mốc so sánh)
1. CubeProgrammer, chọn **ST-LINK**, nhấn Connect. Ghi lại: device ID, kích thước flash, phiên bản bootloader nếu có.
2. Đọc option bytes (mục OB): ghi giá trị `BOOT_ADD0`, `BOOT_ADD1`, RDP. **Không sửa gì** ở bước này.
3. **Đọc và lưu nội dung flash hiện tại** (firmware mẫu của shop) ra file, để có thể nạp lại khi cần.

### 3.2 Vào bootloader ROM
Từ chặng 2 bạn đã biết cách kéo BOOT0 lên trên board của mình. Trình tự chung: giữ BOOT0 ở mức cao → reset
(nhấn RESET hoặc cắm điện) → nhả BOOT0.

**Câu hỏi:** sau khi đã vào bootloader, nhả BOOT0 có làm chip thoát bootloader không? Vì sao?

### 3.3 Qua USB (DFU)
1. Vào bootloader, cắm USB-C. Chạy `lsusb`: thiết bị mới có VID:PID là gì? So với câu 8, 18 ở chặng 2.
2. CubeProgrammer, chọn **USB**, Connect. Ghi lại thông tin hiện ra.
3. Dòng lệnh: `dfu-util -l`. Đọc từng dòng in ra, đối chiếu với AN3156.

**Đúng khi:** kết nối được bằng cả hai cách, thông tin chip giống lúc dùng ST-Link.

### 3.4 Qua UART
1. Dây USB-UART CH340G: **TX của dây → RX của board, RX của dây → TX của board, GND → GND**. Không nối 5 V khi board đã
   có nguồn từ USB. Trước khi nối, dùng đồng hồ đo mức điện áp chân TX của dây (câu 17: chân có chịu 5 V không?).
2. Vào bootloader. CubeProgrammer, chọn **UART**, chọn cổng `/dev/ttyUSB0`, baud 115200, **parity Even** (câu 11).
   Connect.
3. Bật logic analyzer trên chân TX và RX, bắt lại lúc nhấn Connect. Giải mã UART trong PulseView với đúng parity.
   Tìm byte bắt tay đầu tiên và byte trả lời (câu 12).

**Đúng khi:** kết nối được; ảnh logic analyzer cho thấy đúng byte bắt tay theo AN3155.

### 3.5 Dòng lệnh (sau khi đã làm được bằng giao diện)
- `stm32flash /dev/ttyUSB0` (đọc thông tin qua UART).
- Đọc `stm32flash -h` và `dfu-util --help`: tìm tuỳ chọn để **ghi** file, **kiểm tra lại** sau khi ghi, và **chạy**
  chương trình ngay sau khi ghi. Chưa ghi gì cho tới khi có file `.bin` của bài blink (Ch.01 L1.1).

### 3.6 Khi đã có blink.bin (sau Ch.01 L1.1)
Nạp blink bằng cả 3 đường (ST-Link, USB, UART). Bảng ghi: đường nạp | thời gian nạp | các bước bạn phải làm bằng tay.
Câu hỏi: đường nào tiện nhất cho việc sửa code liên tục? Đường nào cứu được chip khi chương trình bị lỗi nặng?

---

## Chặng 4 – Cấp 2: khỏi phải bấm nút BOOT0

Chỉ làm sau khi xong Ch.01 L1.1 (đã có project build được). Hai hướng, làm cả hai để so sánh:

**(a) Dùng phần cứng:** chân DTR và RTS của dây CH340 điều khiển BOOT0 và NRST. Đọc `stm32flash -h` phần tuỳ chọn `-i`
(chuỗi GPIO). Trước khi nối, trả lời: vì sao không nối thẳng DTR vào NRST? (Gợi ý: chân NRST có điện trở kéo lên bên
trong và có tụ; mức điện áp của CH340.)

**(b) Dùng phần mềm:** chương trình của bạn nhận một lệnh qua UART, ghi một "cờ" vào vùng nhớ **không bị xoá khi
reset**, rồi tự reset. Ngay đầu chương trình, nếu thấy cờ thì nhảy vào bootloader ROM. Cần đọc trước:
- PM0253: phần reset (`AIRCR`, `SYSRESETREQ`) và cách đặt stack pointer.
- RM0433: phần backup domain (backup SRAM, thanh ghi backup của RTC) và quyền ghi vào đó.
- AN2606: địa chỉ system memory của H74x/75x (câu 8).
- Tài liệu dự án: Ch.13 §2.3 (vì sao phải trả hệ thống về trạng thái sạch trước khi nhảy).

---

## Chặng 5 – Cấp 3: bootloader tự viết
Theo Ch.13 từ L13.2, sau khi xong chặng 3 và 4.

---

## Câu hỏi tự kiểm tra (trả lời bằng cơ chế, gửi để chấm)
1. Board đang chạy chương trình, bạn giữ BOOT0 nhưng **không** reset. Chip có vào bootloader không? Vì sao?
2. Vì sao bootloader ROM **không thể bị hỏng** khi nạp nhầm firmware, còn bootloader tự viết (cấp 3) thì có thể?
3. `dfu-util -l` thấy thiết bị nhưng `stm32flash` báo không kết nối được. Kể 3 nguyên nhân theo thứ tự nên kiểm tra.
4. Bootloader dùng parity Even. Nếu PulseView giải mã với "no parity" thì bạn sẽ thấy gì trên màn hình?
5. Bạn nạp xong qua USB DFU, chương trình không chạy cho tới khi rút cắm điện. Vì sao? Tuỳ chọn nào của `dfu-util` xử lý việc này?

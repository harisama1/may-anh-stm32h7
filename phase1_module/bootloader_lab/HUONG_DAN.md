# Bootloader lab: vừa đọc vừa code (STM32H750VBT6, board FK STM32H750VBT6 V1.1)

Cách dùng file này: mỗi bước có 4 phần, làm theo thứ tự **Đọc → Code → Chạy → Đạt**. Đọc xong mới code; code chạy
được mới sang bước sau. Câu trả lời và số đo ghi vào `../nhat_ky/` (một file mỗi bước). Code do bạn tự viết; khi kẹt,
gửi lỗi/đoạn code cho Claude để được gợi ý, không xin code hoàn chỉnh.

Số trang ghi theo **số trang in trên PDF** (góc dưới), file trong `datasheets/`.

| Bước | Đọc | Code | Kết quả |
|---|---|---|---|
| B0 | Schematic board | Blink LED + `printf` qua UART | Có project chạy được, nạp bằng ST-Link |
| B1 | RM0433 §2.6 (tr.137–138) + chương FLASH | Đọc option byte BOOT_ADD0/1 rồi in ra | Hiểu boot bằng số thật trên chip của bạn |
| B2 | AN2606 ch.63 (tr.342–345) + AN3155 §2–3 | Script Python tự nói chuyện với ROM bootloader | Nạp qua UART, không ST-Link |
| B3 | AN3156 + AN2606 phần DFU | (không code) dùng `dfu-util` | Nạp qua USB-C |
| B4 | PM0253 (vector table, MSP) + RM (backup register) | App tự nhảy vào ROM bootloader | Nạp không cần bấm BOOT0 |
| B5 | Ch.13 giáo trình | Bootloader riêng (flash trong) + app XIP (QSPI) | Cấp 3 |

---

## B0. Project đầu tiên: blink + UART

**Đọc**
1. Schematic board (xin shop). Tìm và ghi vào nhật ký:
   - LED nối chân nào? Sáng khi chân mức 0 hay 1?
   - Có chip USB-UART trên board không (CH340/CP2102)? Nếu có, nối vào chân nào? Nếu không, bạn dùng module USB-UART
     rời nối vào **PA9 (TX) / PA10 (RX)**. Đây là USART1, cũng là cổng ROM bootloader nghe (AN2606 tr.342) nên dùng
     luôn cho B2.
   - Nút BOOT0 / jumper BOOT0 ở đâu, mặc định kéo xuống GND hay lên 3V3?
   - Thạch anh HSE bao nhiêu MHz?
2. Không có schematic: dò bằng mắt và đồng hồ vạch (thông mạch từ LED về chân chip), ghi lại cách dò.

**Video (tìm trên YouTube):** kênh *Controllers Tech*, từ khoá `STM32 UART printf`; kênh *Phil's Lab* hoặc
*Low Byte Productions*, từ khoá `STM32 bare metal blink`.

**Code: chọn 1 trong 2 cách (cách kia làm sau, để so sánh)**

| Cách | Cần gì | Học được |
|---|---|---|
| A. CubeMX sinh code + CMake + VS Code | Cài STM32CubeMX (cần tài khoản ST) | Quy trình công nghiệp, HAL |
| B. Bare-metal: CMSIS header + startup + linker script tự viết | Repo `STMicroelectronics/cmsis-device-h7` trên GitHub | Hiểu reset → `main()` từng dòng, cần cho B4–B5 |

Yêu cầu chương trình:
1. Clock để mặc định (HSI 64 MHz). Chưa cấu hình PLL ở bước này.
2. Bật clock GPIO, cấu hình chân LED là output, nháy 2 Hz.
3. USART1 115200 8N1 trên PA9/PA10 (alternate function nào? tra bảng *Alternate function* trong datasheet DS12556,
   tự tìm trang). In `Hello H750` mỗi giây.

**Chạy:** build ra `.elf`/`.bin`, nạp bằng OpenOCD + ST-Link:
`openocd -f interface/stlink.cfg -f target/stm32h7x.cfg -c "program build/blink.elf verify reset exit"`

**Đạt:** LED nháy đúng 2 Hz (đo bằng PulseView hoặc đếm 10 s), terminal (`picocom -b 115200 /dev/ttyUSB0`) nhận chữ
đúng, không rác.

**Câu hỏi ghi nhật ký:** chữ rác khi sai baud trông thế nào? Vì sao HSI cho UART lệch baud nhiều hơn HSE?

---

## B1. Boot đọc từ đâu: đọc option byte bằng code

**Đọc**
1. RM0433 **§2.6 Boot configuration, tr.137–138, Table 9**. Trả lời:
   - BOOT=0 và BOOT=1 lấy địa chỉ từ đâu? Giá trị ST nạp sẵn là gì?
   - Chân BOOT được chốt lúc nào (cạnh SYSCLK thứ mấy sau reset)? Hệ quả: có thể đổi BOOT0 lúc chip đang chạy không?
   - Option byte 16 bit biểu diễn địa chỉ 32 bit thế nào? (Gợi ý: 0x0800 → ?)
   - Nếu BOOT_ADD trỏ vào vùng không hợp lệ thì chip boot từ đâu?
2. Cùng trang 137: đoạn **ECC** của SRAM ("incomplete word… reset"). Ghi lại, bạn sẽ cần ở B4.
3. RM0433 chương **Embedded flash memory (FLASH)**: tìm thanh ghi chứa `BOOT_ADD0` (tìm chữ `BOOT_ADD0` trong PDF,
   xuất hiện quanh tr.177 và 181). Ghi: tên thanh ghi, địa chỉ offset, vị trí bit. Có 2 thanh ghi (giá trị **hiện
   hành** và giá trị **đang chuẩn bị ghi**): phân biệt hai cái.

**Code:** thêm vào project B0 một hàm in hai giá trị BOOT_ADD0, BOOT_ADD1 dạng hex, và địa chỉ 32 bit tương ứng.
Đọc thanh ghi bằng con trỏ `volatile` hoặc struct `FLASH->...` trong CMSIS. **Chỉ đọc, không ghi option byte.**

**Đạt:** in ra khớp với Table 9 (0x0800 0000 và 0x1FF0 0000). Nếu không khớp: có ai đã đổi option byte trên board
(shop bán board đã nạp sẵn chương trình). Ghi lại.

**Kiểm chéo không cần code:** `openocd ... -c "init; mdw <địa chỉ thanh ghi>; exit"` phải ra cùng số.

---

## B2. Nói chuyện với ROM bootloader qua UART

**Đọc**
1. AN2606 **§4.1, tr.35** (bootloader là gì, chạy ở đâu) và **chương 63, tr.342–345**: Table 145. Trả lời:
   - Bootloader nằm ở địa chỉ nào, dài bao nhiêu, điểm bắt đầu ở đâu? (tr.342)
   - Dùng clock gì, chiếm RAM nào? (Nên app của bạn không được giả định RAM đó còn nguyên sau khi bootloader chạy.)
   - USART nào, chân nào, cấu hình pull-up thế nào? (tr.342–343)
2. AN3155 **§1–3.3, tr.5–14**: khung truyền 8E1 (**chẵn lẻ Even**, không phải 8N1), byte `0x7F` để tự dò baud,
   `ACK = 0x79`, `NACK = 0x1F`, mỗi lệnh gửi kèm byte bù (XOR) của nó. Vẽ tay sơ đồ trình tự của lệnh **Get (0x00)**
   và **Get ID (0x02)**.

**Video:** kênh *Controllers Tech*, từ khoá `STM32 system bootloader UART`; kênh *EEVblog* hoặc *Digi-Key*, từ khoá
`UART parity explained`.

**Chạy trước bằng tool có sẵn (để biết "đáp án")**
1. Nối USB-UART vào PA9/PA10 (TX↔RX chéo, chung GND). Giữ BOOT0 = 1, bấm reset.
2. `stm32flash /dev/ttyUSB0` → ghi lại Device ID (H74x/75x phải là `0x450`) và bootloader version.
3. Nạp file `.bin` của B0: `stm32flash -w build/blink.bin -v -g 0x08000000 /dev/ttyUSB0`. Trả BOOT0 = 0, reset, LED
   phải nháy.

**Code (Python, chạy trên PC, dùng `pyserial`):** viết `bl_uart.py` tự làm phần đầu của `stm32flash`:
1. Mở cổng 115200, **parity Even**.
2. Gửi `0x7F`, chờ `0x79`.
3. Gửi Get (`0x00 0xFF`), in danh sách lệnh bootloader hỗ trợ.
4. Gửi Get ID (`0x02 0xFD`), in PID.
5. (Mở rộng) Read Memory (`0x11`) đọc 16 byte ở `0x1FF00000`: đọc phần đầu bộ nhớ ROM bootloader.

**Đạt:** script in đúng PID `0x450` và danh sách lệnh trùng với `stm32flash`. Thử cố ý để parity None: chuyện gì
xảy ra? Ghi lại.

**Bắt gói bằng logic analyzer (khuyến khích):** kẹp PulseView vào TX/RX, decoder UART 8E1, chụp màn hình trình tự
`7F → 79 → 00 FF → 79 ...` đưa vào nhật ký.

---

## B3. Nạp qua USB-C (DFU)

**Đọc:** AN2606 ch.63 phần DFU (tr.345): chân PA11/PA12, clock HSI48 + CRS, ghi chú về nguồn 1,8 V. AN3156
§1–3 (cấu trúc lệnh DFU). Đối chiếu schematic: cổng USB-C trên board có nối PA11/PA12 không?

**Chạy (không code):** BOOT0 = 1, reset, `dfu-util -l` phải thấy thiết bị `0483:df11`. Nạp:
`dfu-util -a 0 -s 0x08000000:leave -D build/blink.bin`.

**Đạt:** LED nháy sau khi nạp. So thời gian nạp UART vs USB cho cùng file (ghi số giây).

---

## B4. App tự nhảy vào ROM bootloader (không bấm BOOT0)

**Đọc**
1. PM0253 (Cortex-M7 programming manual, cần tải): phần **vector table** và **reset sequence**. Trả lời: 2 word đầu
   của vector table là gì? CPU làm gì với chúng khi reset?
2. AN2606 tr.342: điểm bắt đầu của bootloader `0x1FF09800`. Áp câu trả lời ý 1 vào địa chỉ này.
3. RM0433: chương **RTC**, các thanh ghi **backup register** (`RTC_BKPxR`) và chương **PWR** (bit cho phép ghi vùng
   backup). Vì sao cờ lưu ở đây sống qua reset mềm? So sánh với lưu cờ trong SRAM thường + đoạn ECC ở B1.

**Video:** từ khoá `STM32 jump to system memory bootloader from application`.

**Code:** thiết kế theo 2 nửa, tự viết:
1. Trong app: nhận ký tự `B` qua UART → ghi số "magic" vào backup register → reset mềm (`NVIC_SystemReset`).
2. **Rất sớm** sau reset (trước khi khởi tạo clock/ngoại vi): đọc magic. Nếu có, xoá magic, rồi:
   - nạp MSP từ word đầu của địa chỉ bootloader,
   - nhảy tới địa chỉ trong word thứ hai.
   Tự trả lời: vì sao phải làm trước khi bật PLL/ngoại vi? Ngắt (interrupt) đang bật thì sao?

**Đạt:** gõ `B` trong terminal, đóng terminal, chạy `stm32flash /dev/ttyUSB0` nhận được PID `0x450` mà không chạm
nút BOOT0. Nạp file mới thành công.

**Cách khác để so sánh (phần cứng):** dùng chân DTR/RTS của USB-UART điều khiển NRST và BOOT0 qua transistor
(`stm32flash -i` hỗ trợ trình tự này). Ghi ưu/nhược so với cách phần mềm.

---

## B5. Bootloader riêng

Sang **Ch.13** giáo trình Phase 1 (bootloader trong flash trong 128 KB, app chạy XIP từ QSPI ở `0x9000 0000`).
Trước khi bắt đầu cần: datasheet chip flash QSPI trên board (tên chip đọc trên board/schematic).

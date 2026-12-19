# S2. Từ file C tới chương trình trong chip

Tự dựng chương trình từ thư mục trống, hiểu từng byte nằm ở đâu. Bootloader sau này dùng đúng kiến thức này.

## S2.1 `volatile` và tối ưu của trình biên dịch

**Thời gian:** khoảng 1 giờ | **Cần:** Máy tính | **Bài làm để ở:** `phase1_module/tu_hoc/S2/1-volatile/`

**1. Đọc trước (khoảng 20 phút).** Nigel Jones, *How to Use C's Volatile Keyword* (barrgroup.com/blog/how-use-cs-volatile-keyword). Chuẩn C, bản nháp N1570 (open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf): §5.1.2.3, từ trang PDF 32; §6.7.3, từ trang PDF 139

**Nghĩ trong lúc đọc:** Trình biên dịch nhìn vào đâu để kết luận một biến không thể thay đổi?

**2. Bài thực hành (khoảng 15 phút).** Viết một file C có hai vòng chờ: một chờ biến thường, một chờ biến `volatile`. Dùng `arm-none-eabi-gcc` với `-mcpu=cortex-m7 -mthumb -S` ở `-O0` và `-O2`.

**3. Bài cơ chế (khoảng 25 phút).** Dự đoán ở `-O2` mỗi vòng chờ có mấy lệnh đọc RAM nằm **trong** vòng lặp. Rồi mở file hợp ngữ kiểm tra.

**Xong khi.** Chỉ ra được đúng dòng hợp ngữ khác nhau giữa hai vòng và giải thích vì sao chuẩn C cho phép.

## S2.2 Các phần .text, .data, .bss

**Thời gian:** khoảng 1 giờ | **Cần:** Máy tính | **Bài làm để ở:** `phase1_module/tu_hoc/S2/2-cac-section/`

**1. Đọc trước (khoảng 20 phút).** GNU ld, *Basic Script Concepts* (https://sourceware.org/binutils/docs/ld/Basic-Script-Concepts.html). GNU binutils, *objdump* (sourceware.org/binutils/docs/binutils/objdump.html), tuỳ chọn `-h`, `-d`, `-t`

**Nghĩ trong lúc đọc:** Biến có giá trị ban đầu phải nằm ở đâu khi chip mất điện?

**2. Bài thực hành (khoảng 15 phút).** Biên dịch (không liên kết) một file có: hàm, hằng số, biến toàn cục có và không có giá trị đầu, biến `static`. Xem bằng `objdump -h` và `nm`.

**3. Bài cơ chế (khoảng 25 phút).** So `int a[1000];` với `int a[1000] = {1};`. Dự đoán `.text`, `.data`, `.bss` đổi bao nhiêu byte, rồi đo bằng `size`.

**Xong khi.** Bảng: mỗi ký hiệu nằm ở phần nào, và giải thích chênh lệch kích thước.

## S2.3 Linker script

**Thời gian:** khoảng 1 giờ | **Cần:** Máy tính | **Bài làm để ở:** `phase1_module/tu_hoc/S2/3-linker-script/`

**1. Đọc trước (khoảng 20 phút).** GNU ld: *Simple Example* (https://sourceware.org/binutils/docs/ld/Simple-Example.html), *MEMORY* (https://sourceware.org/binutils/docs/ld/MEMORY.html), *Output Section LMA* (https://sourceware.org/binutils/docs/ld/Output-Section-LMA.html)

**Nghĩ trong lúc đọc:** Địa chỉ lúc nạp và địa chỉ lúc chạy khác nhau với phần nào, và vì sao?

**2. Bài thực hành (khoảng 15 phút).** Viết linker script của bạn: flash 128 KB tại 0x08000000, DTCM 128 KB tại 0x20000000, ba phần `.text`, `.data`, `.bss`. Liên kết với `-nostdlib`.

**3. Bài cơ chế (khoảng 25 phút).** Bỏ phần khai báo địa chỉ nạp (LMA) trong flash của `.data`, rồi tạo file `.bin` bằng `objcopy`. Dự đoán kích thước file. (File có thể tới vài trăm MB, xoá sau khi xem.)

**Xong khi.** Giải thích được kích thước `.bin` trong cả hai trường hợp bằng phép trừ hai địa chỉ.

## S2.4 Bảng vector và mã khởi động

**Thời gian:** khoảng 1 giờ | **Cần:** Máy tính | **Bài làm để ở:** `phase1_module/tu_hoc/S2/4-khoi-dong/`

**1. Đọc trước (khoảng 20 phút).** CMSIS-Core, *Startup File* (arm-software.github.io/CMSIS_6/latest/Core/startup_c_pg.html). GNU ld, *Source Code Reference* (https://sourceware.org/binutils/docs/ld/Source-Code-Reference.html). RM0433 Bảng 147, tr. 753 (chỉ vài dòng đầu)

**Nghĩ trong lúc đọc:** Vì sao `Reset_Handler` viết được bằng C ngay từ lệnh đầu tiên?

**2. Bài thực hành (khoảng 15 phút).** Viết bảng vector tối thiểu và `Reset_Handler`: chép `.data`, xoá `.bss`, gọi `main`. Lấy địa chỉ từ ký hiệu trong linker script.

**3. Bài cơ chế (khoảng 25 phút).** Dự đoán hai từ 32 bit đầu tiên của file `.bin`, rồi xem bằng `xxd`. Chú ý bit thấp nhất của từ thứ hai và tìm hiểu vì sao nó như vậy.

**Xong khi.** Hai từ đầu khớp với `nm`, và bạn giải thích được bit thấp nhất.

## S2.5 Nạp và gỡ lỗi bằng GDB

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link | **Bài làm để ở:** `phase1_module/tu_hoc/S2/5-gdb-tren-chip/`

**1. Đọc trước (khoảng 20 phút).** OpenOCD, *GDB and OpenOCD* (https://openocd.org/doc/html/GDB-and-OpenOCD.html), phần kết nối. Sách GDB (linux-code-learning/refs/gdb.pdf) §20.1, trang PDF 323–325, và §10.6, trang PDF 166

**Nghĩ trong lúc đọc:** GDB, OpenOCD và ST-Link: mỗi thứ lo việc gì?

**2. Bài thực hành (khoảng 15 phút).** Nạp chương trình ở S2.4. Đặt điểm dừng ở `Reset_Handler` và `main`, chạy từng lệnh, xem thanh ghi và RAM.

**3. Bài cơ chế (khoảng 25 phút).** Bỏ đoạn chép `.data` trong mã khởi động. Rút điện cắm lại. Dự đoán giá trị của một biến `int x = 5;` khi vào `main`, rồi xem bằng GDB.

**Xong khi.** Có kết quả GDB trước và sau khi bỏ đoạn chép, kèm giải thích.

## S2.6 Tổng kết: chương trình từ thư mục trống

**Thời gian:** khoảng 1 giờ | **Cần:** như các mục trước trong phần này | **Bài làm để ở:** `phase1_module/tu_hoc/S2/6-tong-ket/`

**Đề bài.** Từ thư mục trống, tự viết mã C, mã khởi động, linker script và Makefile (hoặc CMake). Chương trình tăng một biến đếm có giá trị đầu là 100.

**Xong khi.** Sau khi rút điện cắm lại, GDB cho thấy biến đếm bắt đầu từ 100 và đang tăng. `.map` cho biết địa chỉ của `Reset_Handler` và hàm lớn nhất. Build không có cảnh báo với `-Wall -Wextra`.

Trước khi làm, viết thiết kế ngắn vào `notes.md`.

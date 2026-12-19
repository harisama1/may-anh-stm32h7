# S4. UART

Nửa sau của B0: chip nói chuyện được với máy tính. Cũng là đường dây dùng để nạp code ở S5.

## S4.1 Khung truyền UART

**Thời gian:** khoảng 1 giờ | **Cần:** Module USB-UART, logic analyzer (chưa cần board) | **Bài làm để ở:** `phase1_module/tu_hoc/S4/1-khung-truyen/`

**1. Đọc trước (khoảng 20 phút).** SparkFun, *Serial Communication* (learn.sparkfun.com/tutorials/serial-communication). RM0433 §48.5.3, tr. 2021–2022

**Nghĩ trong lúc đọc:** Không có dây clock chung, bên nhận biết lúc nào bắt đầu đọc bit bằng cách nào?

**2. Bài thực hành (khoảng 15 phút).** Nối TX với RX của chính module USB-UART (mức 3,3 V), gõ chữ trong `picocom` và thấy chữ quay về.

**3. Bài cơ chế (khoảng 25 phút).** Vẽ tay dạng sóng của chữ `A` và chữ `U` ở 115200 8N1. Rồi đo bằng logic analyzer và so từng bit.

**Xong khi.** Hình vẽ tay và ảnh đo của hai chữ, đánh dấu bit start, 8 bit dữ liệu, bit stop.

## S4.2 Gửi một ký tự

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link, module USB-UART | **Bài làm để ở:** `phase1_module/tu_hoc/S4/2-gui-mot-ky-tu/`

**1. Đọc trước (khoảng 20 phút).** DS12556 Bảng 8 *Alternate functions*, tr. 79 (hàng PA9, PA10). RM0433 §48.5.7, tr. 2034–2035 (công thức baud). RM0433 tr. 417 (nguồn clock của USART1)

**Nghĩ trong lúc đọc:** Giá trị nào trong công thức baud là thứ bạn phải tự tìm, không phải tự chọn?

**2. Bài thực hành (khoảng 15 phút).** Cấu hình PA9, PA10 và USART1 ở 115200 8N1, gửi chữ `U` lặp lại. Bit bật clock của USART1 ở RM0433 tr. 468–470; các thanh ghi USART ở tr. 2067 và 2082.

**3. Bài cơ chế (khoảng 25 phút).** Tính BRR và sai số baud. Sau đó ghi BRR lớn gấp đôi, dự đoán tốc độ thật, rồi đo độ rộng một bit.

**Xong khi.** `picocom` hiện đúng chữ `U`. Độ rộng bit đo được khớp với hai phép tính.

## S4.3 Cờ TXE và gửi chuỗi

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link, module USB-UART | **Bài làm để ở:** `phase1_module/tu_hoc/S4/3-co-txe/`

**1. Đọc trước (khoảng 20 phút).** RM0433 §48.5.5, tr. 2023–2026. Thanh ghi USART_ISR khi tắt FIFO, §48.8.10, tr. 2091–2095 (bit TXE và TC)

**Nghĩ trong lúc đọc:** TXE và TC khác nhau ở thời điểm nào?

**2. Bài thực hành (khoảng 15 phút).** Viết hàm gửi ký tự và gửi chuỗi, có chờ cờ.

**3. Bài cơ chế (khoảng 25 phút).** Bỏ vòng chờ TXE rồi gửi chuỗi 10 ký tự. Dự đoán máy tính nhận được những ký tự nào.

**Xong khi.** Kết quả có chờ và không chờ, giải thích ký tự nào bị mất và vì sao.

## S4.4 `printf` ra UART

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link, module USB-UART | **Bài làm để ở:** `phase1_module/tu_hoc/S4/4-printf/`

**1. Đọc trước (khoảng 20 phút).** Tài liệu newlib, chương *System Calls* (sourceware.org/newlib/libc.html), phần `_write`, `_sbrk`, `_isatty`

**Nghĩ trong lúc đọc:** `printf` giữ dữ liệu ở đâu trước khi gọi `_write`?

**2. Bài thực hành (khoảng 15 phút).** Viết `_write` gửi ra UART, liên kết với `nano.specs`. Dùng `size` so flash trước và sau khi thêm `printf`.

**3. Bài cơ chế (khoảng 25 phút).** Gọi `printf("abc")` không có xuống dòng. Dự đoán khi nào chữ hiện ra. Tìm cách làm nó hiện ngay.

**Xong khi.** Giải thích được hành vi quan sát thấy, và biết `printf` tốn bao nhiêu byte flash.

## S4.5 Tổng kết: B0

**Thời gian:** khoảng 1 giờ | **Cần:** như các mục trước trong phần này | **Bài làm để ở:** `phase1_module/tu_hoc/S4/5-tong-ket/`

**Đề bài.** LED nháy 2 Hz và in `Hello H750` mỗi giây. Gõ `0` thì LED ngừng nháy, gõ `1` thì nháy lại, phím khác thì báo lỗi. Phần nhận: RM0433 §48.5.6, từ tr. 2027.

**Xong khi.** Chạy đúng sau khi cấp điện, không cần ST-Link. LED không khựng khi in chữ hoặc nhận phím.

Trước khi làm, viết thiết kế ngắn vào `notes.md`.

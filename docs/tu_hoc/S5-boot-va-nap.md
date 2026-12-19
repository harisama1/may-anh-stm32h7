# S5. Khởi động và nạp code không cần ST-Link

Mục tiêu ban đầu của bạn: nạp qua UART và USB.

## S5.1 Chip khởi động từ đâu

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link, module USB-UART | **Bài làm để ở:** `phase1_module/tu_hoc/S5/1-boot-tu-dau/`

**1. Đọc trước (khoảng 20 phút).** RM0433 §2.6 và Bảng 9, tr. 137–138. §4.4.1, tr. 173. §4.9.17 FLASH_BOOT_CURR, tr. 221

**Nghĩ trong lúc đọc:** Một trường 16 bit biểu diễn địa chỉ 32 bit bằng cách nào?

**2. Bài thực hành (khoảng 15 phút).** Thêm vào chương trình B0 lệnh in BOOT_ADD0, BOOT_ADD1 và hai địa chỉ đầy đủ. **Chỉ đọc, không ghi option byte.**

**3. Bài cơ chế (khoảng 25 phút).** Giữ nút BOOT0 trong lúc chương trình **đang chạy**. Dự đoán chuyện gì xảy ra ngay lúc đó, và sau khi bấm reset. Rồi thử.

**Xong khi.** Hai địa chỉ khớp Bảng 9, hoặc giải thích được vì sao không khớp. Kết quả BOOT0 được giải thích bằng thời điểm chốt chân.

## S5.2 Nạp qua UART bằng `stm32flash`

**Thời gian:** khoảng 1 giờ | **Cần:** Board, module USB-UART | **Bài làm để ở:** `phase1_module/tu_hoc/S5/2-nap-uart/`

**1. Đọc trước (khoảng 20 phút).** AN2606 §4.1, tr. 35. Chương 63, Bảng 145, tr. 342–343. AN3155 §1–2, tr. 5–6

**Nghĩ trong lúc đọc:** Chương trình nạp này nằm ở đâu, và vì sao bạn không thể lỡ tay xoá nó?

**2. Bài thực hành (khoảng 15 phút).** Vào chế độ nạp bằng BOOT0, dùng `stm32flash` đọc thông tin chip rồi nạp chương trình B0.

**3. Bài cơ chế (khoảng 25 phút).** Bảng 9 của RM0433 ghi 0x1FF00000, còn AN2606 tr. 342 ghi bootloader bắt đầu ở 0x1FF09800. Dự đoán nội dung hai địa chỉ khi xem như bảng vector, rồi đọc bằng ST-Link.

**Xong khi.** B0 chạy sau khi nạp mà không gắn ST-Link. Có nội dung hai địa chỉ và nhận xét.

## S5.3 Tự bắt tay với bootloader

**Thời gian:** khoảng 1 giờ | **Cần:** Board, module USB-UART | **Bài làm để ở:** `phase1_module/tu_hoc/S5/3-bat-tay/`

**1. Đọc trước (khoảng 20 phút).** AN3155 §1, tr. 5; *Communication safety*, tr. 8. pySerial, *Short introduction* (pyserial.readthedocs.io/en/latest/shortintro.html)

**Nghĩ trong lúc đọc:** Bootloader đo tốc độ baud từ đâu khi chưa biết bạn dùng tốc độ nào?

**2. Bài thực hành (khoảng 15 phút).** Viết script Python mở cổng 115200 8E1, gửi 0x7F và chờ 0x79. Có thời gian chờ tối đa.

**3. Bài cơ chế (khoảng 25 phút).** Đổi sang không parity. Dự đoán bootloader trả lời gì. Sau đó, với parity đúng, gửi 0x7F lần thứ hai **không** reset và dự đoán tiếp.

**Xong khi.** Script bắt tay được 5 lần liên tiếp (mỗi lần reset chip). Hai thí nghiệm có giải thích.

## S5.4 Lệnh Get và Get ID

**Thời gian:** khoảng 1 giờ | **Cần:** Board, module USB-UART | **Bài làm để ở:** `phase1_module/tu_hoc/S5/4-get-va-get-id/`

**1. Đọc trước (khoảng 20 phút).** AN3155 §3, tr. 7–8. §3.1, tr. 9–11. §3.3, tr. 14–15

**Nghĩ trong lúc đọc:** Vì sao mỗi mã lệnh phải gửi kèm byte bù của nó?

**2. Bài thực hành (khoảng 15 phút).** Thêm vào script hai lệnh Get và Get ID, in danh sách lệnh, phiên bản và mã chip.

**3. Bài cơ chế (khoảng 25 phút).** Cố ý gửi byte bù sai. Dự đoán byte trả về và trạng thái của bootloader sau đó: còn nhận lệnh đúng tiếp theo không?

**Xong khi.** Mã chip và danh sách lệnh trùng với `stm32flash`.

## S5.5 Nạp qua USB (DFU)

**Thời gian:** khoảng 1 giờ | **Cần:** Board, cáp USB có dây dữ liệu | **Bài làm để ở:** `phase1_module/tu_hoc/S5/5-nap-usb/`

**1. Đọc trước (khoảng 20 phút).** AN2606 chương 63, phần DFU, tr. 345. AN3156 §1–2, tr. 5–8. `man dfu-util`, các tuỳ chọn `-l`, `-a`, `-s`, `-D`

**Nghĩ trong lúc đọc:** Máy tính nhận ra chip đang ở chế độ DFU nhờ thông tin gì?

**2. Bài thực hành (khoảng 15 phút).** Kiểm tra cổng USB có nối PA11, PA12 không. Vào chế độ nạp, tìm chip bằng `lsusb` và `dfu-util -l`, rồi nạp B0.

**3. Bài cơ chế (khoảng 25 phút).** Dự đoán UART 115200 hay USB nạp nhanh hơn, và nhanh gấp bao nhiêu với file của bạn. Đo cả hai bằng `time`.

**Xong khi.** B0 chạy sau khi nạp qua USB. Có bảng thời gian và giải thích phần nào chiếm nhiều thời gian nhất.

## S5.6 Tổng kết: ba đường nạp

**Thời gian:** khoảng 1 giờ | **Cần:** như các mục trước trong phần này | **Bài làm để ở:** `phase1_module/tu_hoc/S5/6-tong-ket/`

**Đề bài.** Từ thư mục trống, tự build một chương trình, rồi nạp cùng một file bằng ba cách: ST-Link, UART, USB. Viết một trang so sánh: khi nào dùng cách nào.

**Xong khi.** Chương trình chạy đúng sau cả ba lần nạp. Bản so sánh nêu được cần phần cứng gì, có gỡ lỗi được không, thời gian nạp.

Trước khi làm, viết thiết kế ngắn vào `notes.md`.

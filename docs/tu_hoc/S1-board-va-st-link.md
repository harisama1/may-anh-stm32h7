# S1. Board và ST-Link

Làm chủ đường nối máy tính với chip. Cả phần này chưa cần viết chương trình C nào.

## S1.1 Tìm LED, BOOT0, UART trên board

**Thời gian:** khoảng 1 giờ | **Cần:** Board (rút điện), đồng hồ vạn năng | **Bài làm để ở:** `phase1_module/tu_hoc/S1/1-tim-chan/`

**1. Đọc trước (khoảng 20 phút).** SparkFun, *How to Read a Schematic* (learn.sparkfun.com/tutorials/how-to-read-a-schematic), các phần về ký hiệu và nhãn mạng. DS12556 hình LQFP100, tr. 53 (số chân và tên chân)

**Nghĩ trong lúc đọc:** Hai đầu dây mang cùng một nhãn trên schematic có cần được vẽ nối với nhau không?

**2. Bài thực hành (khoảng 15 phút).** Lập bảng: LED, nút BOOT0, PA9, PA10, SWDIO (PA13), SWCLK (PA14), thạch anh. Mỗi dòng ghi chân chip, số chân, nối ra đâu. Không có schematic thì dò thông mạch, nhớ rút điện.

**3. Bài cơ chế (khoảng 25 phút).** Từ cách LED được nối (về 3V3 hay về GND), dự đoán LED sáng khi chân ở mức 0 hay mức 1. Ghi lại để kiểm ở S1.5.

**Xong khi.** Bảng đủ 7 dòng, mỗi dòng có cách bạn tìm ra (schematic hay dò).

## S1.2 Nối ST-Link và đọc mã chip

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link | **Bài làm để ở:** `phase1_module/tu_hoc/S1/2-doc-ma-chip/`

**1. Đọc trước (khoảng 20 phút).** OpenOCD User's Guide, *Running* (https://openocd.org/doc/html/Running.html) và *General Commands* (https://openocd.org/doc/html/General-Commands.html), phần `halt`, `resume`, `mdw`. RM0433 §60.5.8, tr. 3195 (thanh ghi DBGMCU_IDC). DS12556 tr. 20, chú thích 3

**Nghĩ trong lúc đọc:** OpenOCD cần biết hai thứ nào trước khi nói chuyện được với chip?

**2. Bài thực hành (khoảng 15 phút).** Chạy OpenOCD với file cấu hình ST-Link và file cấu hình STM32H7. Mở cổng telnet 4444, dừng chip, xem thanh ghi lõi, cho chạy tiếp.

**3. Bài cơ chế (khoảng 25 phút).** Đọc DBGMCU_IDC tại 0x5C001000. Tự tách DEV_ID và REV_ID bằng tay, rồi mới so với dòng OpenOCD in ra. Từ revision suy ra chip của bạn có lên được 480 MHz không.

**Xong khi.** Ghi DEV_ID, REV_ID và revision vào bảng môi trường trong PROGRESS.md (đóng luôn phần còn thiếu của ticket #2).

## S1.3 Bản đồ bộ nhớ

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link | **Bài làm để ở:** `phase1_module/tu_hoc/S1/3-ban-do-bo-nho/`

**1. Đọc trước (khoảng 20 phút).** RM0433 §2.3.2, tr. 130–135 (chỉ đọc lướt Bảng 8, tìm GPIOA, RCC, USART1). DS12556 §3.3.3, tr. 24. RM0433 §2.4, đoạn ECC ở tr. 137

**Nghĩ trong lúc đọc:** Làm sao cùng một lệnh đọc lại lấy được dữ liệu từ flash, RAM hoặc ngoại vi?

**2. Bài thực hành (khoảng 15 phút).** Dùng `mdw` đọc vài từ ở flash (0x08000000), DTCM (0x20000000) và AXI SRAM (0x24000000). Dùng `mww` ghi thử vào RAM.

**3. Bài cơ chế (khoảng 25 phút).** Ghi một giá trị dễ nhận ra vào DTCM và AXI SRAM. Dự đoán giá trị còn hay mất sau khi (a) reset, (b) rút điện cắm lại. Rồi thử.

**Xong khi.** Bảng dự đoán và kết quả cho hai vùng RAM, hai trường hợp, có giải thích chỗ đoán sai.

## S1.4 Vì sao phải bật clock cho ngoại vi

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link | **Bài làm để ở:** `phase1_module/tu_hoc/S1/4-bat-clock/`

**1. Đọc trước (khoảng 20 phút).** RM0433 §8.7.43 RCC_AHB4ENR, tr. 458–460. §11.3, tr. 531–535. §11.4.1 GPIOx_MODER, tr. 541

**Nghĩ trong lúc đọc:** Một khối ngoại vi không có clock thì điều gì xảy ra với lệnh ghi vào thanh ghi của nó?

**2. Bài thực hành (khoảng 15 phút).** Tính địa chỉ tuyệt đối của RCC_AHB4ENR và của MODER thuộc cổng chứa LED (địa chỉ gốc ở Bảng 8 cộng offset).

**3. Bài cơ chế (khoảng 25 phút).** Ghi MODER khi **chưa** bật clock, đọc lại. Bật clock, ghi lại, đọc lại. Dự đoán cả hai lần đọc trước khi làm. **Chỉ đổi 2 bit của chân LED; không đụng PA13, PA14**, nếu không ST-Link mất kết nối.

**Xong khi.** Có hai kết quả đọc lại và một câu giải thích nguyên nhân.

## S1.5 Tổng kết: sáng LED không cần code

**Thời gian:** khoảng 1 giờ | **Cần:** như các mục trước trong phần này | **Bài làm để ở:** `phase1_module/tu_hoc/S1/5-tong-ket/`

**Đề bài.** Chỉ dùng lệnh OpenOCD, bật rồi tắt LED từ trạng thái vừa cấp điện. Gom các lệnh vào một file script của bạn.

**Xong khi.** Chạy script ngay sau khi cấp điện thì LED sáng. Trong ghi chú, mỗi lệnh ghi có: tên thanh ghi, địa chỉ, giá trị, số trang. Dự đoán mức 0/1 ở S1.1 được xác nhận hoặc sửa lại.

Trước khi làm, viết thiết kế ngắn vào `notes.md`.

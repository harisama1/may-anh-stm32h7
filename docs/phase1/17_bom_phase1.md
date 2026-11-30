# Phụ lục – BOM Phase 1: những gì cần mua cho phần firmware trên module

> Giá bán lẻ tra trên linhkien.cxtvn.com ngày 2026-11-29 (bằng `tools/cxt.py`), giá board lấy từ trang Shopee bạn gửi.
> Ô giá "—" là món **không có ở CXT và Hshop**: tự tra trên Shopee rồi điền vào `tools/gen_bom_phase1.py`.
> **Phase 1 chỉ dùng module** (cắm dây, không hàn chip dán). Chip trần và mạch tự hàn để dành cho Phase 2.
> Bảng này sinh tự động: sửa trong script rồi chạy lại, không sửa tay ở đây. Bản CSV: `phase1_module/BOM_phase1.csv`.

## 1. Tổng tiền

| Nhóm | Số món | Tổng đã biết giá | Món chưa có giá |
|---|---|---|---|
| Đã có | 2 | 0 đ | — |
| Bắt buộc | 14 | 1.296.467 đ | Camera, Đo dòng |
| Nên có | 5 | 297.200 đ | — |
| Tuỳ chọn | 6 | 290.700 đ | Module thẻ SD SPI, Flash ngoài |

**Đường lõi (nhóm Bắt buộc) đã biết giá: 1.296.467 đ**, cộng thêm OV5640 AF và INA226 mua trên Shopee.
Nếu đã có đồng hồ vạn năng thì trừ 165.000 đ.

## 2. Đã có

| # | Món và quy cách | SL × đơn giá = thành tiền | Mua ở | Dùng ở | Kiểm tra trước khi mua |
|---|---|---|---|---|---|
| 1 | **Thẻ microSD**: Kingston 32 GB (loại bán kèm Raspberry Pi) | đã có | Đã có | Ch.08, 10, 11 | Xem ký hiệu U1/V10 in trên thẻ, ghi vào nhật ký |
| 2 | **Mạch nạp/debug**: ST-Link | đã có | Đã có | Mọi chương | Kiểm board có ra chân SWD (PA13/PA14) không |

## 3. Bắt buộc

| # | Món và quy cách | SL × đơn giá = thành tiền | Mua ở | Dùng ở | Kiểm tra trước khi mua |
|---|---|---|---|---|---|
| 3 | **Board phát triển**: FANKE FK723M1-ZGT6 V1.0, bản "Bảng lõi" (không kèm LCD) | **706.967 đ** | [Shopee (shop JIEJUN)](https://shopee.vn/B%E1%BA%A3ng-M%E1%BA%A1ch-Ph%C3%A1t-Tri%E1%BB%83n-STM32H723ZGT6-STM32-STM32H723-Core-i.972724310.25607767342) | Mọi chương | Hỏi shop: SWD ở đâu, pinout FPC camera, có flash QSPI không, xin schematic |
| 4 | **Camera**: Module OV5640 **bản AF** (có motor lấy nét), FPC 24 chân bước 0.5 mm | 1 × (tự tra giá) | Shopee | Ch.05, 06, 10, 11; Phase 3 AF | Pinout FPC phải khớp đầu nối CAMERA của board (đối chiếu schematic board) |
| 5 | **Màn hình**: LCD 2.4" ILI9341 giao tiếp **song song 8080** (8 hoặc 16 bit) | **155.000 đ** | [CXT](https://linhkien.cxtvn.com/3159-lcd-cam-ung-24-inch.html) | Ch.07, 02 (L2.4) | Trang CXT không ghi giao tiếp: hỏi shop xác nhận là 8080 song song. Nếu là SPI thì mua bản 8080 trên Shopee |
| 6 | **Logic analyzer**: Logic Analyzer 8 kênh 24 MHz (dùng PulseView) | **145.000 đ** | [CXT](https://linhkien.cxtvn.com/1416-logic-analyzer-8ch-24mhz.html) | Ch.00, 03–08, 13 | Đo được tin cậy tín hiệu ≤ 4–6 MHz (Ch.00 L0.4) |
| 7 | **Đo dòng**: Module INA226 (I2C, shunt 0.1 Ω) | 1 × (tự tra giá) | Shopee | Ch.14 (gate G2) | CXT và Hshop không bán. Chưa mua được thì tạm dùng đồng hồ vạn năng thang mA |
| 8 | **USB-UART**: Dây chuyển đổi USB to TTL CH340G (tới 2 Mbaud) | **29.000 đ** | [CXT](https://linhkien.cxtvn.com/9076-day-chuyen-doi-usb-to-ttl-ch340g.html) | Ch.03, 06 (L6.1), 13 | Chọn CH340G thay vì CP2102 thường (CP2102 chỉ tới khoảng 921.6 kbaud) |
| 9 | **Dây cắm**: Dây cắm board test 40 sợi 20 cm, loại **cái–cái** | **20.000 đ** | [CXT](https://linhkien.cxtvn.com/4951-day-cam-boardtest-40p-20cm-nhieu-mau.html) | Ch.04, 07, 14 | CXT có 3 mã cùng tên: chọn đúng loại cái–cái |
| 10 | **Dây cắm**: Dây cắm board test 40 sợi 20 cm, loại **đực–cái** | **20.000 đ** | [CXT](https://linhkien.cxtvn.com/4950-day-cam-boardtest-40p-20cm-nhieu-mau.html) | Ch.04, 07, 14 | Chọn đúng loại đực–cái |
| 11 | **Breadboard**: Breadboard 830 lỗ MB-102 | **22.000 đ** | [CXT](https://linhkien.cxtvn.com/7579-breadboard-830-pin-mb-102-55x165mm.html) | Ch.04, 07, 14 | — |
| 12 | **Nút nhấn**: Nút nhấn 2 chân 6×6×8 mm DIP (gói 20 cái) | **5.800 đ** | [CXT](https://linhkien.cxtvn.com/11860-nut-nhan-2p-6x6x8mm-dip-20c.html) | Ch.04, 16 | Cần 5 nút cho máy ảnh, phần còn lại để đo dội phím |
| 13 | **Điện trở**: Điện trở vạch 1/4 W 1% (gói 50 cái), các giá trị 10 kΩ, 1 kΩ, 330 Ω, 100 Ω | 4 × 3.800 đ = **15.200 đ** | [CXT](https://linhkien.cxtvn.com/3632-dien-tro-vach-14w-1-dong-day-50c.html) | Ch.04 (RC chống dội), 07 (LED nền) | Mỗi giá trị 1 gói |
| 14 | **Điện trở**: Điện trở vạch 1 MΩ 1/4 W 1% (gói 100 cái) | **4.500 đ** | [CXT](https://linhkien.cxtvn.com/11446-dien-tro-vach-1m-14w-1-dong-day-100c.html) | Ch.14 L14.6 (chia áp đo pin) | — |
| 15 | **Tụ**: Tụ gốm chân 2.54 mm, giá trị 100 nF và 1 µF | 2 × 4.000 đ = **8.000 đ** | [CXT](https://linhkien.cxtvn.com/9572-tu-gom-vang-254mm-cac-gia-tri.html) | Ch.04 (RC), 14 (lọc ADC) | Mỗi giá trị 1 gói |
| 16 | **Đồng hồ vạn năng**: BST-9205M (bỏ qua nếu đã có) | **165.000 đ** | [CXT](https://linhkien.cxtvn.com/11147-bst-9205m-dong-ho-van-nang.html) | Ch.00, 12–14 | Đã có đồng hồ thì không cần mua |

## 4. Nên có

| # | Món và quy cách | SL × đơn giá = thành tiền | Mua ở | Dùng ở | Kiểm tra trước khi mua |
|---|---|---|---|---|---|
| 17 | **Pin**: Pin Li-Po 3.7 V 550 mAh có mạch bảo vệ | **27.000 đ** | [CXT](https://linhkien.cxtvn.com/10871-pin-li-polymer-37v-550mah-50x30x35mm-co-mach-bao-ve.html) | Ch.14 | Chỉ để thử đo pin; pin cho PCB chọn ở gate G2 |
| 18 | **Mạch sạc**: Mạch sạc TP4056 1 A có bảo vệ, cổng Type-C | **5.200 đ** | [CXT](https://linhkien.cxtvn.com/3768-mach-sac-pin-lithium-ion-18650-37v-tp4056-1a-co-bao-ve-va-sac-lai-cong-type-c.html) | Ch.14 | — |
| 19 | **Thẻ microSD thứ hai**: Micro SDHC 32 GB | **170.000 đ** | [CXT](https://linhkien.cxtvn.com/1691-the-nho-micro-sdhc-32gb.html) | Ch.08 L8.3 (so độ trễ ghi giữa 2 thẻ) | Trang CXT không ghi class: tốt nhất mua thẻ U3/V30 để so với thẻ Kingston |
| 20 | **Camera dự phòng**: Module OV2640 FPC 24 chân, ống kính 68° | **90.000 đ** | [CXT](https://linhkien.cxtvn.com/11805-ov2640-camera-module-wide-angle-lens-68120-degree-2mp-fpc-24pin.html) | Ch.05–06 (bring-up rẻ, so sánh 2 cảm biến) | Kiểm pinout FPC như OV5640 |
| 21 | **Pin RTC**: Pin CR1220 3 V chân hàn | **5.000 đ** | [CXT](https://linhkien.cxtvn.com/4431-cr1220-pin-3v-chan-han-doc.html) | Ch.03 L3.6 (giữ giờ RTC qua chân BAT) | — |

## 5. Tuỳ chọn

| # | Món và quy cách | SL × đơn giá = thành tiền | Mua ở | Dùng ở | Kiểm tra trước khi mua |
|---|---|---|---|---|---|
| 22 | **IC Schmitt**: SN74HC14N chân DIP-14 (6 cổng Schmitt), cắm thẳng breadboard | **3.700 đ** | [CXT](https://linhkien.cxtvn.com/6109-sn74hc14n-ic-invert-schmitt-6ch-6-in-14dip.html) | Ch.04 L4.3 cách F (chống dội bằng phần cứng) | Phase 1 không hàn chip dán: dùng bản DIP. Cổng đảo, nên logic nút bị đảo, ghi chú trong code |
| 23 | **Module thẻ SD SPI**: Module đọc thẻ microSD giao tiếp SPI | 1 × (tự tra giá) | Shopee | Ch.08 L8.1 (driver SPI tự viết) | Hoặc dùng khe SD trên board ở chế độ GPIO/SPI nếu được |
| 24 | **Flash ngoài**: Module flash W25Q128 (hoặc W25Q64) ra chân 2.54 mm | 1 × (tự tra giá) | Shopee | Ch.02 L2.7 | Chỉ khi board không có sẵn flash. CXT chỉ bán chip SOIC-8, Phase 1 dùng module |
| 25 | **Relay**: Module 1 relay 5 V có opto cách ly | **70.000 đ** | [CXT](https://linhkien.cxtvn.com/13068-module-1-relay-5v-30a-voi-opto-cach-ly-gom-de.html) | Ch.08 L8.6, Ch.13 L13.4 (cắt nguồn tự động) | Có thể rút điện bằng tay thay cho relay |
| 26 | **LCD SPI**: LCD 3.2" ILI9341 giao tiếp SPI | **200.000 đ** | [CXT](https://linhkien.cxtvn.com/6698-man-hinh-lcd-tft-32-inch-ili9341-giao-tiep-spi-khong-cam-ung.html) | Ch.07 L7.8 (so SPI với 8080) | — |
| 27 | **Dây đo**: Dây đo đồng hồ vạn năng đầu kim nhọn | **17.000 đ** | [CXT](https://linhkien.cxtvn.com/11216-day-do-dong-ho-van-nang-10a-1000v-kim-nhon.html) | Ch.00 L0.2 (đo thông mạch chân LQFP 0.5 mm) | — |

## 6. Thứ tự mua đề xuất

1. Hỏi shop board về SWD và pinout FPC camera. Chưa có câu trả lời thì **chưa mua OV5640** (dễ mua sai pinout).
2. Mua board + logic analyzer + USB-UART + dây cắm + breadboard + nút + điện trở/tụ: đủ làm Ch.00–04.
3. Có schematic board rồi mới mua OV5640 AF (đúng pinout) và LCD 8080 (đã xác nhận giao tiếp): cho Ch.05–07.
4. Mua INA226 trước khi tới Ch.14 (gate G2).
5. Nhóm Nên có / Tuỳ chọn mua khi tới đúng lab cần dùng.

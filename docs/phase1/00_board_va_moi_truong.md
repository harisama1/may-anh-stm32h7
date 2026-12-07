# Ch.00 – Hiểu board FK STM32H750VBT6, lập pin map, chuẩn bị môi trường

> **Vì sao cần cho máy ảnh:** Firmware đúng mà chân sai thì camera vẫn "chết". Mọi chương sau đều dựa vào bảng chân (pin map) lập ở đây.
>
> **Cần học trước:** Không có. · **Thời gian ước tính:** lõi 4–6 h · rộng thêm 3 h
>
> **Kết quả bàn giao:** `mau/pin_map.csv` đã kiểm, nạp/debug được bằng ST-Link, ảnh chụp giới hạn đo của logic analyzer.

## 1. Mục tiêu

- Biết **chính xác** chân nào của STM32H750 đi tới đâu trên board FK STM32H750VBT6: camera, SD, LCD, USB, UART,
  nút, LED, flash ngoài. Không đoán từ ảnh sản phẩm.
- Có bảng **pin map dự án** (dùng cho cả Phase 1 và Phase 2) và biết vì sao mỗi chân được chọn.
- Có môi trường debug ổn định: ST-Link nối được, đo được tín hiệu bằng logic analyzer, có nhật ký.

## 2. Nguyên lý

### 2.1 Vì sao không được đoán pin map

STM32H7 có **ma trận chức năng thay thế (Alternate Function, AF)**: một ngoại vi như DCMI có thể đưa chân D0 ra
PA9 *hoặc* PC6, tuỳ bạn chọn AF. Nhưng nhà sản xuất board đã **đi dây cứng** camera FPC tới một tập chân cụ thể.
Nếu firmware chọn AF khác với chân đã đi dây, camera sẽ "chết" dù code đúng. Pin map đúng phải lấy từ 3 nguồn
khớp nhau:

1. **Schematic của board** (FANKE): chân MCU nào nối tới chân FPC nào.
2. **Bảng AF trong datasheet STM32H750** (bảng "Alternate function" theo từng port): chân đó có AF nào.
3. **Đo thực tế**: thông mạch bằng đồng hồ vạn năng, hoặc toggle GPIO và đo tại chân FPC.

### 2.2 Chân "đặc biệt" phải biết trước

| Loại | Ví dụ trên H7 | Vì sao quan trọng |
|---|---|---|
| Debug | PA13 (SWDIO), PA14 (SWCLK), PB3 (SWO) | Dùng làm GPIO là mất debug |
| Boot | BOOT0 (chân riêng) | Chọn chạy từ flash hay ROM bootloader (Ch.13) |
| Thạch anh | PH0/PH1 (HSE), PC14/PC15 (LSE) | Không dùng làm GPIO khi có thạch anh |
| USB | PA11/PA12 (OTG FS) | Cố định, không đổi được |
| Chân analog "kép" | PA0_C, PA1_C, PC2_C, PC3_C | Trên H7 có chân có công tắc analog nội, cách dùng đặc biệt. Đọc RM0433 phần SYSCFG |
| Chân dùng chung trên board | Chân DCMI vừa ra FPC vừa ra header | Nối thêm thiết bị vào header sẽ phá tín hiệu camera |

### 2.3 Dụng cụ đo: hiểu giới hạn

- **Logic analyzer 24 MHz, 8 kênh** (loại clone Saleae, dùng PulseView/sigrok). Theo Nyquist cần lấy mẫu ít nhất 2 lần
  tần số tín hiệu. Thực tế muốn thấy rõ cạnh xung thì cần khoảng 4–10 lần. Vì vậy 24 MS/s chỉ đo tin cậy tín hiệu khoảng
  ≤ 4–6 MHz. **Không đo được PCLK 24 MHz của camera.** Bạn sẽ đo VSYNC/HREF (chậm), hoặc hạ PCLK khi debug.
  Đây là bài học về giới hạn công cụ. Ghi vào nhật ký.
- **Đồng hồ vạn năng**: thông mạch, điện áp rail.
- **INA226**: Ch.14.

## 3. Các cách xác định pin map

| Cách | Nguyên lý | Ưu | Nhược | Khi nào dùng |
|---|---|---|---|---|
| A. Schematic của nhà sản xuất | Đọc bản vẽ | Nhanh, đầy đủ | Có thể sai phiên bản (V1.0 vs V1.1) | Luôn làm đầu tiên |
| B. Code mẫu của nhà sản xuất | Đọc `MX_GPIO_Init`, `.ioc` | Biết chính xác AF đã chạy được | Code mẫu hay chất lượng thấp | Khi không có schematic |
| C. Đo thông mạch | Đồng hồ từ chân MCU (LQFP chân 0.5 mm, dùng kim nhọn) tới chân FPC | Chắc chắn 100% | Chậm, dễ chạm chập | Kiểm tra lại chân quan trọng |
| D. Toggle GPIO dò | Firmware lần lượt toggle từng chân, đo tại FPC | Nhanh hơn C với nhiều chân | Phải chắc chân đó không nối vào nguồn | Khi không có schematic |
| E. Suy ra từ ràng buộc AF | Với mỗi tín hiệu DCMI, chỉ có vài chân mang AF13 (DCMI dùng AF13) | Học bảng AF rất kỹ | Không chắc board chọn chân nào | Bài tập hiểu AF, và để thiết kế PCB ở Phase 2 |

**Chọn:** A + kiểm tra C cho các chân camera, SD, SWD. Làm thêm E như bài tập, vì Phase 2 bạn sẽ phải tự chọn chân.

## 4. Lab

### L0.1 – Thu thập tài liệu board
1. Xin shop schematic FANKE FK STM32H750VBT6 + code mẫu. Lưu vào `datasheets/fk723m1/`.
2. Tải DS STM32H750, RM0433, errata STM32H74x/75x.
3. Ghi vào `datasheets/README.md`: tên file, phiên bản, ngày tải, nguồn.

**Đạt:** có đủ 3 tài liệu ST + schematic (hoặc ghi rõ "shop không có schematic", chuyển sang cách D).

### L0.2 – Lập bảng pin map
Copy mẫu `mau/pin_map.csv` thành `phase1_module/pin_map.csv` rồi điền. Các cột:
`tín hiệu, chân MCU, AF, nối tới (FPC pin / header), nguồn tin (schematic trang / đo), ghi chú xung đột`.

Các nhóm cần có: SWD, UART log, DCMI (D0–D7, PIXCLK, HSYNC, VSYNC), SCCB (SCL, SDA), camera PWDN/RESET/XCLK,
SDMMC (CK, CMD, D0–D3, card detect nếu có), FMC cho LCD 8080 (D0–D7, NE1, NOE, NWE, A-chân làm RS), USB, nút, LED,
flash ngoài (QUADSPI).

Gợi ý:
- Với LCD 8080 bạn nối dây ngoài vào header. Hãy **chọn chân FMC không trùng** chân DCMI/SDMMC mà board đã dùng.
- Kiểm tra chân A-nào dùng làm RS (D/CX): nó quyết định địa chỉ "data" của LCD ở Ch.07.

**Câu hỏi:** Có tín hiệu nào chỉ có thể đặt ở một chân mà chân đó đã bị board dùng không? Nếu có, bạn xử lý sao?

**Đạt:** mọi tín hiệu có nguồn tin; không có hai tín hiệu trùng chân; CubeMX mở `.ioc` với pin map này không báo xung đột.

### L0.3 – Kiểm tra SWD và nguồn
1. Đo 3V3 trên board khi cắm USB. Ghi số.
2. Nối ST-Link (SWDIO, SWCLK, GND, và 3V3 **chỉ để tham chiếu**, không cấp nguồn từ ST-Link nếu board đã cấp từ USB).
3. Đọc ID chip bằng STM32CubeProgrammer (GUI rồi CLI `STM32_Programmer_CLI -c port=SWD`).
4. Nếu board không ra chân SWD: nạp qua ROM bootloader UART/USB (giữ BOOT0). Ghi rõ "không có debug". Xem Ch.13 §4A/4B.

**Câu hỏi:** Vì sao nối 3V3 của ST-Link vào board đang cấp nguồn từ USB có thể gây dòng ngược? ST-Link V2 dùng chân đó làm gì?

**Đạt:** đọc được device ID, ghi vào nhật ký.

### L0.4 – Logic analyzer
1. Cài PulseView. Đo xung UART từ một chương trình mẫu (hoặc chính LED nhấp nháy).
2. Bật bộ giải mã UART trong PulseView.
3. Thử đo một xung 1 MHz, 4 MHz, 8 MHz (dùng MCO hoặc timer ở Ch.03). Chụp màn hình, nhận xét lúc nào dạng xung méo.

**Đạt:** có ảnh chứng minh giới hạn đo của analyzer, ghi giới hạn đó vào nhật ký.

## 5. Nâng cao
- Đọc phần "Pinouts and pin description" trong datasheet: hiểu cột "I/O structure" (FT, FTa, TT…), chân nào chịu 5 V,
  chân nào không. [DỰ ÁN KHÁC]: rất quan trọng khi nối cảm biến 5 V.
- So sánh pin map của board với **board tham chiếu của ST** dùng DCMI (ví dụ các board Discovery/Eval H7 có camera).
  Tìm lý do vì sao hãng chọn chân như vậy.

## 6. Tự kiểm tra
1. Chân PC6 có AF cho DCMI_D0 và cũng có AF cho SDMMC1_D6. Nếu firmware cấu hình cả hai ngoại vi trên
   chân này, cái gì sẽ thắng, và triệu chứng là gì?
2. Bạn cấu hình đúng AF nhưng quên bật clock cho port GPIO đó. Đọc thanh ghi MODER sẽ thấy gì? Ngoại vi có chạy không?
3. Vì sao logic analyzer 24 MS/s có thể "giải mã" UART 1 Mbaud nhưng không xem được PCLK 24 MHz?

## 7. Tài liệu
- DS STM32H750: bảng pinout + bảng alternate function.
- RM0433: chương GPIO, SYSCFG.
- Video: `STM32 alternate function explained`, `PulseView sigrok tutorial`.

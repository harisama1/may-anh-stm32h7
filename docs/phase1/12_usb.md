# Ch.12 – USB: từ gói tin đến class (CDC, MSC, DFU, UVC, composite)

> **Vì sao cần cho máy ảnh:** USB-C là cổng duy nhất để lấy ảnh ra, nạp firmware và debug khi máy đã đóng hộp.
>
> **Cần học trước:** Ch.08, Ch.09. · **Thời gian ước tính:** lõi 8 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** USB MSC (thẻ SD hiện như ổ đĩa) + CDC shell lệnh; bảng tốc độ truyền.

## 1. Mục tiêu

- Hiểu USB tới mức đọc được gói tin trong Wireshark và giải thích từng bước enumeration.
- Tự viết descriptor, cài 4 class (CDC, MSC, DFU, UVC) và composite, trên **2 stack** (ST USB Device Library, TinyUSB).
- Đo throughput thật của USB Full-Speed và hiểu vì sao nó thấp hơn 12 Mbit/s.
- Giải quyết xung đột **USB MSC và FatFs cùng truy cập thẻ SD**.

## 2. Nguyên lý

### 2.1 Mô hình USB
- **Host điều khiển tất cả**: device chỉ trả lời khi được hỏi (poll).
- Phân tầng: **transfer** (control/bulk/interrupt/isochronous) → **transaction** (token + data + handshake) → **packet** (SYNC, PID, dữ liệu, CRC, EOP).
- Full-Speed: 12 Mbit/s, frame 1 ms (SOF). Bulk max packet 64 B. Throughput bulk thực tế khoảng **~1 MB/s** [ASSUME, đo L12.2].
- **Endpoint**: EP0 (control, bắt buộc), các EP IN/OUT khác theo class.
- **Descriptor**: Device → Configuration → Interface (→ IAD cho composite) → Endpoint, cộng String descriptor.
- **Enumeration**: cắm → reset → GET_DESCRIPTOR(device, 8/18 B) → SET_ADDRESS → GET_DESCRIPTOR(config) → SET_CONFIGURATION → class requests.

### 2.2 Phần cứng H750
- H750 có **hai** khối USB: **OTG_HS** (USB1; tốc độ cao cần PHY ULPI gắn ngoài, nếu không thì chạy Full-Speed qua PHY
  nội) và **OTG_FS** (USB2, chân PA11/PA12). Board của bạn nối cổng USB-C vào khối nào: kiểm schematic.
  [CHƯA KIỂM: đối chiếu RM0433 chương USB OTG]
- D+ pull-up 1.5 kΩ có sẵn trong chip. Clock 48 MHz: HSI48 + **CRS** đồng bộ theo SOF, hoặc PLL3Q.
- **VBUS sensing**: phát hiện cắm cáp (cần chia áp nếu chân không chịu 5 V) → dùng để chuyển máy ảnh sang chế độ USB.

### 2.3 Các class dùng trong dự án

| Class | Dùng để | Host driver |
|---|---|---|
| **CDC-ACM** (cổng COM ảo) | Log, shell lệnh, giao thức bootloader tự định nghĩa | Có sẵn trên Win/Linux/macOS |
| **MSC** (Bulk-Only Transport + lệnh SCSI) | PC/điện thoại thấy thẻ SD như ổ đĩa → copy ảnh | Có sẵn, Android OTG cũng đọc |
| **DFU 1.1** | Nạp firmware (Ch.13) | `dfu-util`, STM32CubeProgrammer |
| **UVC** (Video Class) | Máy ảnh làm **webcam** | Có sẵn |
| Composite (IAD) | CDC + MSC cùng lúc | — |

MSC: host gửi **CBW** (Command Block Wrapper, chứa lệnh SCSI: INQUIRY, TEST UNIT READY, READ CAPACITY(10), READ(10),
WRITE(10), REQUEST SENSE…), device trả dữ liệu rồi **CSW** (status).

### 2.4 Xung đột MSC – FatFs
Khi PC mount thẻ qua MSC, **hệ điều hành PC tự quản FAT** và cache lại. Nếu firmware cùng lúc ghi file bằng FatFs, hai bên
có hai bản FAT khác nhau → **hỏng filesystem**. Luật: **một chủ sở hữu tại một thời điểm**. Vào chế độ USB thì camera
dừng, FatFs unmount, chỉ MSC truy cập; rút USB thì mount lại.

## 3. Các cách giải

### 3.1 Stack USB

| Cách | Ưu | Nhược | Khi nào |
|---|---|---|---|
| A. ST USB Device Library (Cube, UM1734) | Tích hợp CubeMX, ví dụ nhiều | Composite khó, code nặng callback | Bắt đầu nhanh |
| B. **TinyUSB** | Composite dễ, nhiều class (UVC, DFU, MSC, CDC), nhiều chip, chất lượng tốt | Port cho H7 phải cấu hình đúng | **Dự án** |
| C. USBX (ThreadX, gói ST) | Tích hợp ThreadX | Gắn với ThreadX | [DỰ ÁN KHÁC] nếu dùng ThreadX |
| D. Tự viết driver thanh ghi OTG + EP0 | Hiểu tận cùng | Rất tốn công, dễ sai | [Nâng cao] chỉ enumeration CDC đơn giản |

### 3.2 Truyền ảnh sang điện thoại/PC

| Cách | Ưu | Nhược |
|---|---|---|
| A. **MSC** | Không cần app, kéo thả | Phải dừng camera; tốc độ FS ~1 MB/s |
| B. MTP (Media Transfer Protocol) | Không cần nhường thẻ ở mức block (device tự quản file) | Phức tạp, ít stack hỗ trợ (kiểm stack bạn dùng có class MTP chưa) |
| C. CDC + giao thức + app PC/điện thoại tự viết | Toàn quyền, vừa chụp vừa truyền | Phải viết app |
| D. UVC (webcam) | Xem trực tiếp | Không truyền file |

**Chọn:** TinyUSB, composite **CDC (log/lệnh) + MSC (ảnh)**, DFU ở bootloader. UVC làm lab học.

## 4. Lab

### L12.1 – CDC: enumeration dưới kính hiển vi (lõi)
1. CDC echo bằng stack A (CubeMX).
2. Linux: `sudo modprobe usbmon`, Wireshark bắt trên `usbmonX`. Cắm board, lưu capture.
3. Đánh dấu từng bước enumeration trong capture, đối chiếu từng byte device descriptor với code.
4. `lsusb -v -d VID:PID`.

**Đạt:** bảng "bước enumeration → gói trong capture → field descriptor".

### L12.2 – Throughput CDC/bulk
Gửi 10 MB từ board → PC (script Python `pyserial` đo). Thử buffer 64 B, 512 B, 4 KB phía firmware. So với 12 Mbit/s,
giải thích overhead (bit stuffing, token, handshake, SOF, khoảng trống frame).

### L12.3 – MSC với RAM disk rồi SD (lõi)
1. MSC trỏ vào RAM disk 64 KB (format FAT12 lúc khởi động). PC mount được, ghi file nhỏ.
2. Chuyển sang SD: callback READ/WRITE gọi driver SDMMC (Ch.08). **Không** chạy FatFs song song.
3. Chuyển chế độ: VBUS → sự kiện `USB_CONNECT` → statechart vào `UsbMode` (Ch.09): unmount FatFs, tắt camera, bật MSC.
   Rút ra → ngược lại.
4. Thử Android OTG: điện thoại đọc được ảnh không.

**Đạt:** copy 100 ảnh từ máy ảnh sang PC đúng nguyên vẹn (so SHA-256); đo MB/s.

### L12.4 – Gây hỏng có chủ đích
Cho FatFs ghi file trong khi PC đang mount MSC. Rút ra, `fsck.fat` → ghi nhận lỗi. Giải thích bằng cơ chế §2.4.

### L12.5 – Chuyển sang TinyUSB, composite CDC + MSC
Port TinyUSB, viết descriptor composite với IAD. So kích thước code, độ dễ, throughput với stack A.

### L12.6 – Shell lệnh qua CDC
Giao thức dòng lệnh: `ls`, `rm IMG_0001.JPG`, `set quality 10`, `reg r 0x300A` (đọc thanh ghi cảm biến), `stat`
(nhiệt độ, pin, thẻ). Đây là công cụ debug suốt Phase 2 và 3.

### L12.7 – UVC webcam (rộng)
TinyUSB UVC, gửi frame MJPEG QVGA từ cảm biến. Mở bằng `guvcview`/Camera app. Tính băng thông FS có đủ không, fps đạt được.

### L12.8 – [Nâng cao] Viết lại EP0 từ thanh ghi (cách D)
Chỉ để thấy controller OTG làm gì: xử lý SETUP packet, GET_DESCRIPTOR, SET_ADDRESS (lưu ý địa chỉ chỉ có hiệu lực sau
status stage).

## 5. Nâng cao
- **USB Power Delivery / Type-C CC**: điện trở 5.1 kΩ trên CC1/CC2 để nhận 5 V từ sạc Type-C (Phase 2 bắt buộc).
- **Suspend/resume**: thiết bị bus-powered phải giảm dòng khi suspend (spec USB 2.0).
- **VID/PID**: không được dùng VID của người khác cho sản phẩm thật. Tìm hiểu pid.codes cho dự án open-source.
- **USB HS với PHY ngoài** (USB3300) + ULPI: [DỰ ÁN KHÁC] khi cần 30+ MB/s.
- **WinUSB/MS OS descriptors**: Windows tự cài driver cho thiết bị vendor-class.

## 6. Tự kiểm tra
1. Vì sao device không thể "gửi" dữ liệu cho host khi muốn? CDC báo dữ liệu tới bằng cách nào?
2. SET_ADDRESS: vì sao device phải chờ xong status stage mới đổi địa chỉ? Đổi sớm thì sao?
3. MSC: PC ghi file 10 MB vào thẻ, rút cáp ngay khi thanh tiến trình xong. File có đủ không? Vì sao "Safely remove" tồn tại?
4. Throughput CDC đo được 900 KB/s. Liệt kê các nguồn overhead đã ăn mất phần còn lại của 1.5 MB/s.

## 7. Tài liệu
- **USB 2.0 Specification** (usb.org), chương 5, 8, 9.
- Class specs: **CDC 1.2 + PSTN**, **MSC BOT 1.0** + SCSI (SPC/SBC), **DFU 1.1**, **UVC 1.5**.
- RM0433: OTG_HS, CRS. **UM1734**. Tài liệu TinyUSB.
- *USB in a NutShell* (Beyond Logic): đọc hiểu, không phải chứng cứ.
- Video: **Ben Eater** `How does USB work`, `STM32 USB training` (ST MOOC), `Wireshark usbmon`.

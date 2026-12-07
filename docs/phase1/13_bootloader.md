# Ch.13 – Bootloader: từ boot ROM đến cập nhật an toàn và secure boot

> **Vì sao cần cho máy ảnh:** Người dùng cuối không có ST-Link. Bootloader cho phép cập nhật firmware qua USB/thẻ SD mà không bao giờ làm "chết" máy.
>
> **Cần học trước:** Ch.01, Ch.02, Ch.08, Ch.12. · **Thời gian ước tính:** lõi 12 h · rộng thêm 20 h (bảo mật)
>
> **Kết quả bàn giao:** Bootloader A/B có rollback, cập nhật qua USB DFU và thẻ SD, bảng test mất điện.

## 1. Mục tiêu

- Hiểu chính xác điều gì xảy ra từ khi cấp điện tới khi app chạy, trên STM32H7.
- Dùng được bootloader ROM của ST (UART, USB DFU) mà không viết dòng code nào.
- Tự viết bootloader: nhảy sang app đúng cách, **7 cách nạp** firmware, image header, CRC.
- Thiết kế cập nhật **chịu mất điện**: single-slot + recovery, A/B, trial boot + rollback.
- Đi tiếp lên **bảo mật**: hash → chữ ký → chống hạ phiên bản → mã hoá → khoá debug/RDP/WRP → chain of trust.

## 2. Nguyên lý

### 2.1 Boot trên H7
- Chân **BOOT0** chọn giữa `BOOT_ADD0` (thường flash 0x0800 0000) và `BOOT_ADD1` (thường **system memory**: ROM
  bootloader của ST). Hai địa chỉ này đặt trong option bytes (RM0433, chương Boot).
- ROM bootloader hỗ trợ USART, USB DFU, I2C, SPI, FDCAN… tuỳ chip. Danh sách và chân cho H750 trong **AN2606**, chương 63 (STM32H74xxx/75xxx).

### 2.2 Bố cục bộ nhớ chương trình trên H750 (flash trong 128 KB + flash QSPI ngoài)

![Bố cục trên H750: bootloader chiếm cả flash trong, app và metadata nằm ở flash QSPI](../img/p1-bo-cuc-flash.drawio.png)
- Flash trong của H750 chỉ **128 KB = đúng 1 sector**. Không chia được bootloader + 2 slot app bên trong như các chip
  1 MB. Cách làm thường gặp, cũng là cách các board H750 dùng:
  - **Flash trong**: chỉ chứa **bootloader** (bật clock, bật QUADSPI ở chế độ memory-mapped, kiểm tra image, nhảy sang app).
  - **Flash QSPI ngoài** (map vào `0x9000 0000`): slot A, slot B, metadata, dữ liệu (font, icon). App chạy **thẳng từ
    QSPI (XIP)**, hoặc được chép vào RAM rồi chạy.
- Hệ quả quan trọng:
  - **Cập nhật chính bootloader** nghĩa là xoá sector duy nhất của flash trong. Mất điện giữa chừng là chip không còn
    chương trình nào, chỉ cứu được bằng ROM bootloader (BOOT0). Vì vậy bootloader nên rất ít khi cập nhật.
  - **Không ghi được flash QSPI trong lúc đang chạy code từ chính nó** ở chế độ memory-mapped: phải thoát chế độ đó
    trước khi ghi, nên code ghi phải nằm ở flash trong hoặc RAM.
  - **ROM bootloader của ST chỉ nạp flash trong.** Nạp flash QSPI phải dùng "external loader" của CubeProgrammer
    hoặc bootloader của bạn.
  - Flash QSPI xoá theo sector nhỏ (thường 4 KB) và ghi theo page (thường 256 B), theo datasheet chip flash (ví dụ
    W25Q64 của Winbond). Metadata đặt ở một sector 4 KB riêng.
- Các ý dưới đây áp dụng cho **flash trong** (khi cập nhật bootloader, hoặc nếu bạn lưu dữ liệu vào flash trong):
- Ghi theo **flash-word 32 byte** có ECC: ghi một flash-word hai lần là **không được** (ECC sai). Mọi cấu trúc metadata
  phải tính điều này.
- **Chỉ có một bank flash** → khi đang xoá hoặc ghi, flash **không đọc được**. Nếu CPU cần đọc lệnh tiếp theo từ
  flash (vì code đang chạy từ flash), CPU sẽ **đứng chờ (stall)** cho tới khi xoá/ghi xong. Hệ quả:
  - Xoá một sector 128 KB mất khoảng **khoảng 1–2 giây** (số chính xác: bảng flash characteristics của datasheet; bạn đo lại ở L13.5).
    Trong thời gian đó **không ngắt nào được phục vụ** nếu handler nằm trong flash. **USB sẽ hết thời gian chờ**
    (host hỏi mà device không trả lời) và máy tính báo lỗi thiết bị.
  - **Cách xử lý 1:** chép các hàm cần chạy lúc xoá (hàm ghi flash, ISR USB) vào **RAM/ITCM** (dùng section
    `.ramfunc`, xem Ch.01 nâng cao), đặt bảng vector ngắt trong RAM. CPU chạy từ RAM nên không bị chặn.
  - **Cách xử lý 2 (DFU làm sẵn):** chuẩn DFU có trường `bwPollTimeout`. Device báo trước cho host "chờ tôi N ms rồi
    hãy hỏi lại", nên host không coi là lỗi. Bạn đặt N lớn hơn thời gian xoá sector.
  - **Cách xử lý 3:** xoá trước tất cả sector cần dùng **trước** khi bắt đầu nhận dữ liệu, rồi chỉ ghi (ghi một
    flash-word nhanh hơn xoá rất nhiều).
  - Lab L13.5 yêu cầu bạn gặp lỗi này một lần (xoá sector trong lúc USB đang chạy từ flash) rồi sửa bằng cả 3 cách.

### 2.3 Nhảy từ bootloader sang app
1. Kiểm tra app hợp lệ (magic, CRC/chữ ký, SP đầu tiên nằm trong RAM hợp lệ).
2. **Trả hệ thống về trạng thái sạch**: tắt mọi ngắt (`NVIC->ICER`), xoá pending (`NVIC->ICPR`), tắt SysTick, deinit
   ngoại vi đã dùng (USB, SDMMC, DMA đang chạy!), về clock mặc định (hoặc thoả thuận với app), **clean + tắt D-cache**,
   tắt MPU.
3. `SCB->VTOR = app_base`, `__set_MSP(*(uint32_t*)app_base)`, `__DSB(); __ISB();`, nhảy tới `*(uint32_t*)(app_base + 4)`.
4. Cách thay thế sạch hơn: ghi "cờ nhảy" vào backup RAM/thanh ghi RTC backup → **reset mềm** → bootloader thấy cờ, nhảy
   ngay từ đầu khi chưa khởi tạo gì.

**⚑ Bẫy kinh điển:** DMA vẫn chạy sau khi nhảy → ghi đè RAM của app; ngắt pending của USB nhảy vào handler của app
chưa sẵn sàng; app gọi `SystemInit()` đặt lại VTOR về 0x0800 0000 → ngắt nhảy vào bootloader.

### 2.4 Image header
```
magic | header_version | image_version (semver + build) | image_size | load_addr | entry
| hash (SHA-256) | [chữ ký ECDSA P-256 / Ed25519] | flags
```
Đặt header ở **đầu** image (và chừa chỗ trong linker script của app), hoặc ở **cuối** (trailer).

### 2.5 Chịu mất điện
Mỗi bước cập nhật phải để lại trạng thái **khôi phục được**:
- Single slot: xoá app → ghi app mới. Mất điện giữa chừng → không có app → bootloader **phải** ở lại chế độ cập nhật
  (recovery). Chấp nhận được vì bootloader nguyên vẹn.
- **A/B**: ghi vào slot không chạy, xác minh, đổi cờ "slot active" (một thao tác ghi nguyên tử), reset. App mới chạy ở
  chế độ **thử (trial)**: nếu không gọi `confirm()` trong N giây (watchdog), bootloader **rollback** về slot cũ.
- Metadata ghi theo kiểu **append-only log** trong sector riêng (vì không ghi đè flash-word được), xoá khi đầy.

### 2.6 Bảo mật: các tầng
| Tầng | Chống được | Cơ chế |
|---|---|---|
| CRC32 | Lỗi truyền ngẫu nhiên | Không chống được sửa có chủ đích |
| SHA-256 | Lỗi + sửa đổi **nếu hash được bảo vệ** | Hash đi kèm image thì kẻ tấn công tự tính lại được |
| **Chữ ký số** (ECDSA P-256/Ed25519) | Firmware không phải của bạn | Khoá riêng ở PC, khoá công khai trong bootloader |
| Chống hạ phiên bản (anti-rollback) | Nạp bản cũ có lỗ hổng | Bộ đếm phiên bản đơn điệu trong flash/OTP |
| Mã hoá (AES-CTR/GCM) | Đọc trộm firmware khi cập nhật | Khoá đối xứng trong chip (khó giữ bí mật nếu không có vùng bảo mật) |
| **RDP level 1/2** | Đọc flash qua debugger | Option byte. **⚑ RDP 2 là vĩnh viễn, không quay lại được: KHÔNG làm trên board học** |
| WRP | Ghi đè bootloader | Option byte theo sector |
| Secure access mode / PCROP | Cô lập code bảo mật (kiểm trong RM0433 xem H750 có tính năng nào) | Tính năng chip |

H750 **có** khối CRYP và HASH phần cứng [CHƯA KIỂM: đối chiếu datasheet H750]: HASH tăng tốc SHA-256, nhưng chữ ký
ECDSA vẫn xác minh bằng phần mềm vì H7 không có khối PKA. Thư viện phần mềm
(micro-ecc, mbedTLS, Monocypher). Đo thời gian xác minh là một lab.

## 3. Các cách nạp firmware

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. ROM bootloader qua UART (AN3155) | BOOT0=1, `stm32flash`/CubeProgrammer | Không cần code | Phải chạm BOOT0; không xác minh | Cứu chip "gạch" |
| B. ROM bootloader qua USB DFU (AN3156) | BOOT0=1, `dfu-util`/CubeProgrammer | Không cần code, nhanh | Như A | Cứu chip, nạp lần đầu ở Phase 2 |
| C. Custom UART: XMODEM/YMODEM | Giao thức cổ điển, có sẵn trong terminal (minicom, TeraTerm) | Đơn giản, công cụ có sẵn | CRC16, chậm | Học giao thức |
| D. Custom UART/CDC: giao thức tự thiết kế | Khung COBS/SLIP + seq + CRC32 + ACK/NAK + timeout + tool Python | Hiểu thiết kế giao thức | Phải viết cả 2 phía | **Học + dự án (qua CDC)** |
| E. **Custom USB DFU 1.1** | Class DFU, host `dfu-util` | Chuẩn, không cần tool riêng | DFU có state machine riêng phải tuân theo | **Dự án** |
| F. USB MSC kéo-thả kiểu **UF2** | Board hiện như ổ đĩa, thả file `.uf2` (khối 512 B tự mô tả địa chỉ) | Người dùng cuối dễ nhất | Phải giả lập FAT | [DỰ ÁN KHÁC] board cho người không chuyên; rất đáng học |
| G. **Từ thẻ SD** | Bootloader thấy `FIRMWARE.BIN` hợp lệ → cập nhật → đổi tên file | Không cần PC | Bootloader phải có driver SD + FatFs (to) | **Dự án** |

**Chọn:** E (USB DFU) + G (SD) như yêu cầu F6, thêm D làm lab, A/B làm phương án cứu. Bố cục **A/B + trial/rollback**.
Bảo mật đi theo lộ trình §2.6 sau khi phần chức năng ổn định.

## 4. Lab

### L13.1 – ROM bootloader (lõi)
1. Đọc AN2606 phần H74x/75x: chân USART nào, USB nào được ROM hỗ trợ. Có trùng header UART của board không?
2. Nạp blink qua USART (`stm32flash` hoặc CubeProgrammer) và qua USB DFU (`dfu-util -l`, rồi nạp).
3. Wireshark bắt quá trình DFU (dùng lại Ch.12).

### L13.2 – Bootloader tối thiểu + nhảy sang app (lõi)
1. Hai project CMake: `bootloader` (linker script: toàn bộ flash trong 128 KB), `app` (linker script: flash QSPI
   `0x9000 0000`, chạy XIP). Bootloader phải bật QUADSPI ở chế độ memory-mapped trước khi nhảy.
2. App: chỉnh linker script + `VTOR` (kiểm `SystemInit` của Cube có ghi đè không).
3. Bootloader nháy LED 3 lần rồi nhảy sang app theo §2.3.
4. **Gây bẫy có chủ đích**: không tắt SysTick / không deinit USB / để DMA chạy → ghi triệu chứng.
5. Làm cách "reset mềm + cờ" và so sánh.

**Đạt:** app chạy với ngắt hoạt động đúng; bảng "bẫy → triệu chứng".

### L13.3 – Giao thức UART/CDC tự thiết kế (lõi: phần thiết kế)
1. Viết **đặc tả giao thức** trước code (1 trang): khung, mã hoá COBS, các lệnh (`INFO`, `ERASE`, `WRITE offset len data`,
   `VERIFY crc`, `BOOT`), timeout, retry, xử lý mất gói/trùng gói.
2. Firmware + tool Python. Ghi flash theo flash-word 32 B, kiểm xoá sector.
3. Fault injection: tool cố tình làm hỏng 1% gói, đảo thứ tự, ngắt giữa chừng → firmware phải phục hồi.

**Đạt:** 100 lần nạp liên tục với lỗi chèn vào đều thành công hoặc báo lỗi rõ ràng, không bao giờ chạy app hỏng.

### L13.4 – Image header + A/B + rollback (lõi)
1. Script PC (post-build CMake) thêm header (version, size, SHA-256) vào `.bin`.
2. Bootloader: xác minh SHA-256 (thư viện nhỏ), chọn slot theo metadata.
3. Trial boot: app phải gọi `confirm()` sau khi tự kiểm (camera, SD OK) → nếu không, IWDG reset → bootloader rollback.
4. Rút điện tại **mọi bước** (giữa xoá, giữa ghi, giữa đổi cờ) – mỗi bước 10 lần.

**Bảng:** bước bị ngắt | số lần | kết quả (app cũ/app mới/recovery) | có bao giờ "gạch" không (phải là 0).

### L13.5 – USB DFU tự viết (lõi)
TinyUSB class DFU (hoặc ST DFU class) trong bootloader, ghi vào slot B. Host: `dfu-util -D app_signed.bin`. Tuân thủ
state machine DFU (dfuDNLOAD-SYNC, dfuMANIFEST…).
1. **Cố tình gặp lỗi:** xoá sector ngay khi nhận khối đầu tiên, code USB chạy từ flash → quan sát host báo lỗi/timeout
   (`dmesg` trên Linux).
2. Sửa lần lượt bằng 3 cách ở §2.2 (code chạy từ RAM, `bwPollTimeout`, xoá trước). Đo thời gian nạp 300 KB mỗi cách.

**Đạt:** nạp 20 lần liên tiếp không lỗi; bảng thời gian 3 cách.

### L13.6 – Cập nhật từ SD (lõi)
Bootloader mount FatFs, tìm `FIRMWARE.BIN`, xác minh header, ghi slot B, đổi tên thành `FIRMWARE.OK`. Đo kích thước
bootloader: có vừa 128 KB không? Nếu không: tối ưu `-Os`, FatFs read-only (`FF_FS_READONLY`), bỏ LFN.

### L13.7 – [DỰ ÁN KHÁC] UF2
Giả lập FAT12 ảo chỉ đọc chứa `INFO_UF2.TXT`; nhận khối UF2 qua MSC WRITE, ghi flash theo địa chỉ trong khối.

### L13.8 – [Bảo mật 1] Chữ ký số
1. Sinh cặp khoá ECDSA P-256 (hoặc Ed25519) bằng OpenSSL trên PC. **Khoá riêng không bao giờ vào repo.**
2. Script ký image; bootloader chứa khoá công khai, xác minh bằng micro-ecc/Monocypher.
3. Đo thời gian xác minh ở 480 MHz vs 64 MHz; so SHA-256 bằng phần mềm với khối HASH phần cứng.
4. Thử nạp image sửa 1 byte, image ký bằng khoá khác → phải bị từ chối.

### L13.9 – [Bảo mật 2] Anti-rollback + khoá
1. Bộ đếm phiên bản đơn điệu trong metadata; từ chối image version thấp hơn.
2. Đặt **WRP** cho sector bootloader; thử ghi từ app → lỗi.
3. Đặt **RDP level 1**, thử đọc flash bằng ST-Link → bị chặn; hạ về level 0 → **flash bị xoá toàn bộ** (quan sát).
   **⚑ Tuyệt đối không đặt level 2.**

### L13.10 – [Bảo mật 3] Đọc kiến trúc tham chiếu
Đọc tài liệu **MCUboot** (thiết kế slot, swap, trailer) và **X-CUBE-SBSFU** của ST (Secure Boot & Secure Firmware Update).
So với thiết kế của bạn: thiếu gì? Viết 1 trang "mô hình mối đe doạ" (threat model): ai tấn công, bằng cách nào, bạn chặn
được gì, không chặn được gì (ví dụ: glitch điện áp, đọc trộm qua SWD trước khi bật RDP).

## 5. Nâng cao
- **Chain of trust**: ROM → bootloader bất biến → app; khoá trong OTP. Trên STM32N6/H5/U5 có **secure boot ROM + TrustZone**
  (chuẩn bị cho v2).
- **Delta update** (chỉ gửi phần khác) và **nén image**.
- **Fault injection / glitching**: vì sao kiểm `if (verify_ok)` một lần là chưa đủ (kiểm 2 lần, giá trị bool "khó lật" như 0x5AA5…).
- **Reproducible build + ký trong CI** (khoá trong secret của GitHub Actions hoặc HSM).

## 6. Tự kiểm tra
1. Bootloader nhảy sang app mà quên tắt ngắt USB đang pending. App vừa bật `__enable_irq()` thì treo hoặc chạy sai ngay. Ngắt đó nhảy vào đâu, và vì sao?
2. Metadata lưu "slot active" là 1 byte. Vì sao ghi 1 byte lên flash H7 là không thể như ghi RAM, và bạn thiết kế lại thế nào?
3. Kẻ tấn công có file firmware đã ký **hợp lệ** của bạn phiên bản 1.0 (có lỗi bảo mật). Họ làm gì được nếu không có anti-rollback?
4. Vì sao CRC32 không đủ để chứng minh firmware là của bạn, dù xác suất trùng rất thấp?
5. App mới chạy nhưng treo trước khi gọi `confirm()`. Cái gì đảm bảo máy ảnh tự hồi phục, và nếu IWDG chưa được bật thì sao?

## 7. Tài liệu
- **AN2606** (system memory boot), **AN3155** (USART protocol), **AN3156** (DFU protocol).
- RM0433: Boot, Flash (ECC, option bytes, RDP, WRP), IWDG.
- USB DFU 1.1 class spec; UF2 spec (Microsoft MakeCode).
- MCUboot documentation; ST X-CUBE-SBSFU user manual + AN tích hợp [tìm số UM/AN].
- NIST FIPS 186-5 (ECDSA), RFC 8032 (Ed25519), FIPS 180-4 (SHA-256).
- Video: **Low Byte Productions** loạt bootloader; `STM32 bootloader jump to application`; `MCUboot explained`;
  `secure boot explained embedded`.

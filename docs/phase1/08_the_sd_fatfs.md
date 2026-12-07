# Ch.08 – Thẻ SD: giao thức, SPI vs SDMMC, FatFs, độ trễ ghi

> **Vì sao cần cho máy ảnh:** Ảnh và video phải ghi vào thẻ nhanh và không mất. Số đo độ trễ ghi thẻ ở chương này quyết định cỡ bộ nhớ đệm, và quyết định có cần SDRAM trên PCB.
>
> **Cần học trước:** Ch.02, Ch.03. · **Thời gian ước tính:** lõi 10 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** Driver SD, cấu hình FatFs ghi nhanh, **histogram độ trễ ghi thẻ (giao cho gate G2)**.

## 1. Mục tiêu

- Hiểu thẻ SD từ bên trong: controller + NAND flash + FTL. Hiểu **vì sao thỉnh thoảng thẻ dừng ghi hàng trăm ms**.
- Tự viết driver chế độ SPI từ đầu (CMD0 → đọc/ghi block), rồi dùng SDMMC 4-bit + IDMA.
- Đo **throughput** và **histogram độ trễ** của từng cách ghi. Đây là số cho gate G2 và để tính buffer video (Ch.11).
- Cấu hình FatFs cho ghi tuần tự tốc độ cao; hiểu FAT32 tới mức cluster/FAT/directory entry.
- Kiểm thử mất điện giữa chừng.

## 2. Nguyên lý

### 2.1 Bên trong thẻ
- Controller trong thẻ có **FTL (flash translation layer)**: ánh xạ block logic (512 B) → trang/khối NAND vật lý.
- NAND ghi theo **trang** (vài KB đến 16 KB), xoá theo **khối** (vài MB). Không ghi đè tại chỗ được → phải tìm khối
  trống, có lúc **gom rác (garbage collection)** → **độ trễ ghi đột biến**.
- **Allocation Unit (AU)**: đơn vị quản lý của thẻ (với SDHC thường là 4 MB; đọc giá trị thật của thẻ bạn trong SD Status ở L8.8). Speed Class/UHS Class chỉ đảm
  bảo tốc độ khi ghi **tuần tự, căn theo AU**, với điều kiện cụ thể trong spec.
- SD spec giới hạn thời gian **busy khi ghi**: **250 ms** cho SDHC (Physical Layer Simplified Spec, phần write timeout).
  Firmware phải chịu được trường hợp xấu nhất này mà **không mất frame video**.

### 2.2 Loại thẻ và địa chỉ
- SDSC (≤ 2 GB, địa chỉ byte), **SDHC (4–32 GB, địa chỉ block)** – thẻ 32 GB của bạn, SDXC (> 32 GB, mặc định exFAT).
- Thẻ 32 GB format mặc định **FAT32**, cluster **32 KB** khi format bằng SD Memory Card Formatter của SD Association (kiểm lại ở L8.1).

### 2.3 Hai chế độ bus

| | SPI mode | SD native (SDMMC) |
|---|---|---|
| Dây | CS, SCK, MOSI, MISO | CLK, CMD, D0–D3 |
| Tốc độ | ≤ 25 MHz, 1 bit | Default Speed 25 MHz, **High Speed 50 MHz**, 4 bit → ~25 MB/s lý thuyết |
| CRC | Tuỳ chọn | Bắt buộc (phần cứng SDMMC tính) |
| UHS (1.8 V) | Không | Cần chuyển mức 1.8 V (transceiver ngoài) |

### 2.4 Chuỗi khởi tạo (native)
`CMD0` (idle) → `CMD8` (kiểm tra điện áp, nhận biết thẻ v2) → lặp `ACMD41` (HCS=1) tới khi ready → `CMD2` (CID) →
`CMD3` (RCA) → `CMD9` (CSD: dung lượng) → `CMD7` (chọn thẻ) → `ACMD6` (bus 4 bit) → `CMD6` (High Speed) → tăng clock.
Ghi: `CMD24` (1 block) / `CMD25` (nhiều block) + `CMD12` (dừng). `ACMD23` (pre-erase) báo trước số block sắp ghi
→ có thể giúp thẻ chuẩn bị.

### 2.5 FAT32 tối thiểu cần hiểu
Boot sector (BPB) → bảng **FAT** (chuỗi cluster) → thư mục gốc → dữ liệu. Ghi file mới = tìm cluster trống, ghi dữ
liệu, cập nhật FAT, cập nhật directory entry (kích thước). Mỗi lần cập nhật FAT/directory là **ghi thêm ở vị trí
khác** trên thẻ → phá tính tuần tự → chậm. Đó là vì sao `f_sync` thường xuyên làm hỏng tốc độ.

## 3. Các cách giải

### 3.1 Tầng giao tiếp

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. SPI + polling, driver tự viết | Gửi lệnh, chờ R1, token 0xFE… | Hiểu giao thức tận gốc; chạy trên mọi MCU | Chậm (≤ ~2 MB/s) | Lab; [DỰ ÁN KHÁC] MCU không có SDMMC |
| B. SPI + DMA | DMA cho khối 512 B | Nhanh hơn A | Vẫn 1 bit | [DỰ ÁN KHÁC] |
| C. SDMMC 1-bit, polling | Ngoại vi native, CPU đọc FIFO | Ít chân | Chậm hơn 4-bit 4 lần | Khi thiếu chân |
| D. **SDMMC 4-bit + IDMA**, HS 50 MHz | IDMA của SDMMC tự chuyển dữ liệu | Nhanh nhất có thể với 3.3 V | Ràng buộc vùng nhớ của IDMA (Ch.02 bảng master) | **Dự án** |
| E. SDMMC + IDMA double-buffer (linked list) | IDMA chạy liên tục qua nhiều buffer (chế độ double-buffer/linked list của IDMA: đối chiếu RM0433 phần SDMMC) | Ghi liên tục không ngắt quãng | Phức tạp | Ghi video tốc độ cao |

### 3.2 Tầng lưu trữ

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Ghi block thô, không filesystem | Ghi thẳng block liên tiếp | Nhanh nhất, không overhead | PC không đọc được (trừ dùng `dd`) | Đo **giới hạn trần** của thẻ |
| B. FatFs mặc định, ghi 512 B mỗi lần | — | Đơn giản | Chậm, nhiều lần cập nhật FAT | Baseline |
| C. FatFs + ghi khối lớn căn cluster (32 KB) | Ghi mỗi lần đúng bội cluster, căn theo ranh giới | Nhanh, FatFs truyền thẳng (không qua buffer sector) | Cần buffer RAM | **Dự án** |
| D. C + `f_expand` cấp phát liên tục trước | Cấp sẵn chuỗi cluster liền nhau cho file video | Không cập nhật FAT trong lúc ghi | Phải đoán kích thước file, cắt bớt khi dừng | **Video** |
| E. C + `f_lseek` fast-seek (CLMT) | Bảng cluster trong RAM | Seek nhanh | — | Patch header AVI (Ch.11) |
| F. exFAT (FatFs `FF_FS_EXFAT`) | FS mới, không giới hạn 4 GB/file | File video > 4 GB | Cần format lại; bản quyền exFAT với sản phẩm thương mại [cần tìm hiểu] | [Nâng cao] |
| G. [DỰ ÁN KHÁC] LittleFS trên SD | FS chịu mất điện, wear-leveling | Không hỏng khi mất điện | PC không đọc được | Datalogger, flash SPI |

### 3.3 Đăng ký tầng ghi trong firmware
| Cách | Mô tả |
|---|---|
| Ghi đồng bộ trong vòng lặp chính | Chặn mọi thứ khi thẻ busy 250 ms → mất frame |
| **Task ghi riêng + hàng đợi buffer** | Producer (camera) đẩy buffer, consumer (task SD) ghi. Buffer đủ lớn để chịu độ trễ xấu nhất (Ch.09, Ch.11) |

**Chọn:** D (SDMMC 4-bit + IDMA, HS) + C/D lưu trữ (FatFs ghi 32 KB căn cluster, `f_expand` cho video) + task ghi riêng.

## 4. Lab

### L8.1 – Driver SPI tự viết (rộng, nhưng **rất nên làm**)
1. Nối thẻ qua module SD-SPI rời (hoặc dùng chân SDMMC ở chế độ GPIO/SPI nếu board cho phép).
2. Tự viết: gửi ≥ 74 clock với CS cao, CMD0, CMD8, ACMD41, CMD58 (OCR), đọc block 0 (MBR). In MBR, tìm phân vùng FAT32.
3. Đọc boot sector của phân vùng, giải mã BPB bằng tay: bytes/sector, sectors/cluster, vị trí FAT, root cluster.

**Đạt:** in ra đúng thông số như `fsck.fat -v` trên PC báo.

### L8.2 – SDMMC 4-bit + IDMA (lõi)
1. CubeMX bật SDMMC1 4-bit, kernel clock (Ch.03), IDMA. Buffer ở vùng **IDMA tới được** (bảng Ch.02).
2. Khởi tạo, đọc CID/CSD, in tên nhà sản xuất, dung lượng, speed class (từ SD Status `ACMD13`).
3. Chuyển HS 50 MHz. **⚑ Bẫy:** dây dài trên breadboard + 50 MHz → lỗi CRC. Board có khe SD sẵn thì ổn hơn.

### L8.3 – Đo trần tốc độ bằng ghi block thô (lõi)
**⚑ Cảnh báo:** ghi thô sẽ phá filesystem. Dùng vùng cuối thẻ, hoặc thẻ dự phòng, và format lại sau.
1. Ghi 64 MB liên tục với khối 512 B, 4 KB, 32 KB, 128 KB, 512 KB.
2. Mỗi lần ghi, đo thời gian từ lúc gửi đến lúc thẻ hết busy (DWT). Lưu **từng mẫu** vào RAM, gửi CSV lên PC.
3. Thử có/không `ACMD23`.

**Bảng:** kích thước khối | MB/s trung bình | độ trễ p50 / p99 / **max**. Vẽ histogram độ trễ (Python, trục y log).
**Đạt:** biết được **max latency thật** của thẻ Kingston của bạn. Đây là con số cho G2.

### L8.4 – FatFs: 5 cấu hình (lõi)
Cùng ghi 64 MB vào file:
1. B: `f_write` 512 B.
2. C: 32 KB căn cluster.
3. C + `f_sync` mỗi 1 MB.
4. D: `f_expand` trước 64 MB rồi ghi 32 KB.
5. Như 4 nhưng thẻ đã đầy 80% (nhiều file rác phân mảnh).

**Bảng:** như L8.3. **Câu hỏi:** vì sao cấu hình 3 có p99 tệ hơn hẳn 2?

### L8.5 – Task ghi + buffer chịu độ trễ (lõi; làm **sau** Ch.09 vì cần task/hàng đợi, nhưng số đo L8.3 thì làm ngay)
1. Producer giả lập tạo 4 MB/s (như video 720p) vào ring buffer N × 32 KB.
2. Consumer ghi thẻ. Đếm số lần producer phải **drop** vì buffer đầy.
3. Tăng N tới khi drop = 0 trong 10 phút. So N với công thức `N × 32 KB ≥ rate × max_latency`.

**Đạt:** công thức kiểm chứng bằng đo; ghi rõ biên an toàn.

### L8.6 – Mất điện giữa chừng
1. Đang ghi file thì rút nguồn (dùng relay/MOSFET điều khiển từ MCU khác hoặc tay).
2. Cắm thẻ vào PC: `fsck.fat -n`. File có còn không, dài bao nhiêu, FAT có lỗi không?
3. Đổi chiến lược: `f_sync` định kỳ; ghi file `.tmp` rồi `f_rename` khi xong. So kết quả 20 lần rút điện.

### L8.7 – Phát hiện cắm/rút thẻ
Chân card-detect (nếu khe có) qua EXTI, hoặc thử `CMD13` định kỳ. Rút thẻ khi đang ghi → firmware không treo, báo lỗi, hồi phục khi cắm lại.

### L8.8 – [Nâng cao] Đọc thanh ghi SD Status
Đọc speed class, UHS class, AU size, erase timeout từ `ACMD13`. So AU size với kích thước khối tốt nhất ở L8.3.

## 5. Nâng cao
- **Căn phân vùng theo AU**: SD Formatter căn phân vùng và cluster theo cấu trúc thẻ. Format bằng `mkfs.fat` mặc định
  có thể lệch → chậm hơn. Đo thử hai cách format.
- **Wear và tuổi thọ**: thẻ rẻ ghi liên tục có thể hỏng. Thẻ "High Endurance" khác gì.
- **Pre-erase và CMD32/33/38 (erase)**: xoá trước vùng sẽ ghi.
- **SD 1.8 V UHS-I (SDR50/104)**: cần chuyển mức. Đọc spec để biết vì sao Phase 2 không làm.

## 6. Tự kiểm tra
1. Thẻ đạt 15 MB/s trung bình nhưng max latency 300 ms. Video 4 MB/s cần buffer bao nhiêu? Nếu RAM chỉ còn 200 KB thì phải hy sinh gì?
2. Vì sao ghi 32 KB căn cluster nhanh hơn ghi 32 KB lệch 512 B, dù cùng lượng dữ liệu?
3. FatFs `f_write` trả về `FR_OK` nhưng rút điện xong file dài 0 byte. Dữ liệu ở đâu? Cơ chế nào?
4. Vì sao SPI mode cần ≥ 74 xung clock lúc đầu với CS cao?
5. IDMA của SDMMC1 ghi từ buffer ở SRAM1 (D2). Có chạy không? (tra bảng master của bạn ở Ch.02)

## 7. Tài liệu
- **SD Association: Physical Layer Simplified Specification** (miễn phí): commands, timing, timeouts, speed class.
- SD Association: *SD Memory Card Formatter* (công cụ) + tài liệu về file system specification (simplified).
- RM0433: SDMMC (IDMA).
- UM1721 (FatFs trên STM32Cube); trang FatFs của ChaN (tài liệu API, ví dụ ghi tốc độ cao).
- Microsoft *FAT32 File System Specification* (fatgen103).
- Video: `How SD cards work`, `controllerstech SD card SDMMC FatFs`, `FAT32 file system explained`.

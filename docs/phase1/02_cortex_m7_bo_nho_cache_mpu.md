# Ch.02 – Cortex-M7: bản đồ bộ nhớ, bus matrix, cache, MPU, TCM

> **Vì sao cần cho máy ảnh:** Camera, thẻ SD, màn hình đều chuyển dữ liệu bằng DMA. Đặt buffer sai vùng nhớ hoặc quên xử lý cache là ra ảnh rác, và đây là lỗi số 1 trên STM32H7.
>
> **Cần học trước:** Ch.01, Ch.01b. · **Thời gian ước tính:** lõi 8–10 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** Bảng "bộ DMA nào với tới vùng RAM nào", bảng tốc độ bộ nhớ, linker script có các section cho buffer DMA.

## 1. Mục tiêu

- Vẽ được bản đồ bộ nhớ H750 và bảng "**master nào truy cập được vùng nhớ nào**" (CPU, DMA1/2, MDMA, BDMA, SDMMC1
  IDMA, DMA2D, USB…).
- Giải thích cơ chế D-cache write-back, và vì sao nó phá dữ liệu DMA.
- Dùng thành thạo 5 cách giữ nhất quán cache, chọn đúng cách cho từng buffer.
- Cấu hình MPU cho: buffer DMA, vùng FMC (LCD), stack guard, chống thực thi RAM.

## 2. Nguyên lý

### 2.1 Bản đồ bộ nhớ H750

Bảng dưới là khung tóm tắt. Khi làm L2.1, bạn đối chiếu từng dòng với RM0433 (chương Memory map) và ghi trang vào
nhật ký. Trên H750 các kích thước này cố định (không có tuỳ chọn chia "shared TCM" như dòng H72x/73x).

| Vùng | Địa chỉ bắt đầu | Kích thước | Domain/Bus | Ghi chú |
|---|---|---|---|---|
| ITCM | 0x0000 0000 | 64 KB | Lõi, 0 wait state | Chạy code nhanh nhất |
| Flash trong | 0x0800 0000 | **128 KB (đúng 1 sector)** | AXI (D1) | Có ECC. Chỉ đủ cho bootloader hoặc chương trình nhỏ (Ch.13 §2.2) |
| DTCM | 0x2000 0000 | 128 KB | Lõi, 0 wait | **DMA1/2 KHÔNG truy cập được**; MDMA được |
| AXI SRAM | 0x2400 0000 | 512 KB | D1 | Vùng lớn nhất, nhiều master truy cập: chỗ hợp cho frame buffer |
| SRAM1, SRAM2, SRAM3 | 0x3000 0000 | 128 KB + 128 KB + 32 KB | D2 | Gần DMA1/2 |
| SRAM4 | 0x3800 0000 | 64 KB | D3 | BDMA **chỉ** với tới vùng này (BDMA phục vụ LPUART1, I2C4, SPI6… ở D3). CPU và các DMA khác vẫn truy cập được |
| Backup SRAM | 0x3880 0000 | 4 KB | D3 | Giữ được khi standby nếu có VBAT |
| FMC bank 1 (NOR/SRAM → LCD) | 0x6000 0000 | — | AXI | **⚑ mặc định là Normal memory, CPU có thể đọc suy đoán** |
| QUADSPI | 0x9000 0000 | Tuỳ chip flash trên board | AXI | Flash ngoài. Trên H750 đây thường là **nơi chứa chương trình chính** |
| FMC SDRAM | 0xC000 0000 | — | AXI | Phase 2 |

Tổng RAM của H750 khoảng 1 MB (TCM 192 KB + SRAM người dùng + 4 KB backup). Mọi kích thước ở bảng trên: đối chiếu RM0433
(chương Memory map) và datasheet H750 trước khi dùng, ghi trang vào nhật ký.
Đây là một quyết định kiến trúc: nhiều ITCM cho code nhanh, hay nhiều AXI cho frame buffer?

### 2.2 Bus matrix và domain

H7 chia thành 3 domain:
- **D1** (hiệu năng cao): lõi M7, AXI matrix, flash, AXI SRAM, FMC, QUADSPI, MDMA, DMA2D, JPEG codec, SDMMC1, LTDC.
- **D2**: DMA1, DMA2, ngoại vi APB1/APB2 (SPI, UART, I2C, DCMI), SRAM1/2/3, SDMMC2, USB.
- **D3**: BDMA, SRAM4, ngoại vi tiết kiệm năng lượng.

Một master chỉ tới được các slave mà matrix nối cho nó. **Bài tập bắt buộc:** mở hình "System architecture" trong RM0433
và lập bảng:

| Master \ Slave | ITCM | DTCM | AXI SRAM | SRAM1/2 | SRAM4 | FMC | Flash |
|---|---|---|---|---|---|---|---|
| CPU | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| MDMA | ? | ? | ? | ? | ? | ? | ? |
| DMA1/DMA2 | ? | ✗ (nhớ) | ? | ? | ? | ? | ? |
| BDMA | ? | ? | ? | ? | ✓ | ? | ? |
| SDMMC1 IDMA | ? | ? | ? | ? | ? | ? | ? |
| DMA2D | ? | ? | ? | ? | ? | ? | ? |
| USB OTG DMA | ? | ? | ? | ? | ? | ? | ? |

Bạn tự điền từ RM0433 và ghi trang. Bảng này quyết định **frame buffer camera đặt ở đâu** (DMA từ DCMI phải ghi được),
**buffer SD đặt ở đâu** (SDMMC1 IDMA phải đọc được), **buffer LCD đặt ở đâu**.

### 2.3 Cache L1 hoạt động thế nào

- I-cache và D-cache riêng, mỗi dòng cache (**cache line**) **32 byte**. H750 có 16 KB I-cache và 16 KB D-cache (datasheet, mục mô tả lõi Cortex-M7).
- Mặc định vùng SRAM là **Write-Back, Write-Allocate (WBWA)**: CPU ghi vào cache, **chưa ghi xuống RAM** cho tới khi
  dòng bị đẩy ra (evict) hoặc bị *clean*.
- TCM **không đi qua cache**, vì nó đã nhanh sẵn.

Hai kịch bản phá dữ liệu:

![Hai kịch bản cache làm hỏng dữ liệu DMA và cách sửa](../img/p1-cache-dma.drawio.png)

**⚑ Bẫy nguy hiểm nhất:** invalidate một vùng **không căn 32 byte**. Dòng cache ở mép chứa luôn biến khác nằm cạnh
buffer. Invalidate sẽ **xoá mất giá trị biến đó mà CPU vừa ghi** (chưa kịp xuống RAM). Kết quả là lỗi ngẫu nhiên, rất
khó tìm. Quy tắc: buffer DMA phải **căn 32 byte và kích thước là bội 32**.

### 2.4 MPU

MPU của Cortex-M7 có 16 vùng trên H7. Mỗi vùng: địa chỉ căn theo kích thước, kích thước là lũy thừa
của 2 (≥ 32 B), 8 subregion, quyền truy cập (AP), thực thi (XN), và **thuộc tính bộ nhớ** (TEX, C, B, S):

| Kiểu | TEX C B | Dùng cho |
|---|---|---|
| Strongly-ordered | 000 0 0 | Thanh ghi đặc biệt |
| Device (shared) | 000 0 1 | Thanh ghi ngoại vi, **LCD qua FMC** |
| Normal, Non-cacheable | 001 0 0 | **Buffer DMA** |
| Normal, Write-through | 000 1 0 | Buffer CPU ghi nhiều, DMA đọc |
| Normal, WBWA | 001 1 1 | RAM thường (mặc định) |

**Vì sao LCD qua FMC phải là Device:** vùng 0x6000 0000 mặc định là *Normal*. CPU được phép **đọc suy đoán**
(speculative read) và **gộp/đảo thứ tự ghi**. Với LCD, một lần đọc thừa vào địa chỉ "data" làm bộ đếm GRAM nhảy, còn
ghi bị gộp thì làm sai thứ tự lệnh. Kết quả là màn hình nhiễu. Sửa: đặt MPU vùng FMC là Device, hoặc dùng bit remap
trong `FMC_BCR1` để đổi bank (trường `BMAP`). Xem AN4838 và AN4839.

### 2.5 Thứ tự bộ nhớ và barrier

M7 có write buffer và có thể thực thi lệnh không theo thứ tự với bộ nhớ Normal. Ba lệnh barrier:
- `DMB`: các truy cập bộ nhớ trước nó hoàn tất trước các truy cập sau.
- `DSB`: như DMB, và **chờ** mọi truy cập xong mới chạy lệnh tiếp.
- `ISB`: xả pipeline. Dùng sau khi đổi MPU/VTOR/cấu hình hệ thống.

Ví dụ: ghi buffer → `DSB` → bật DMA. Hàm CMSIS `SCB_CleanDCache_by_Addr` đã có `DSB` bên trong, **nhưng hãy xác minh
bằng cách đọc source CMSIS**.

## 3. Các cách giữ nhất quán cache cho buffer DMA

| Cách | Nguyên lý | Ưu | Nhược | Khi nào dùng |
|---|---|---|---|---|
| A. Tắt D-cache toàn bộ | Không cache, không vấn đề | Dễ, baseline để so | Chậm mọi thứ (đo ở L2.1) | Debug: "lỗi mất khi tắt cache → lỗi do cache" |
| B. Clean/Invalidate theo địa chỉ | Gọi CMSIS trước/sau DMA | Buffer vẫn được cache khi CPU xử lý → nhanh | Phải nhớ gọi đúng chỗ; căn 32 B; tốn thời gian khi buffer lớn | Buffer CPU xử lý nhiều (ảnh preview cần chuyển màu) |
| C. MPU vùng Non-cacheable | Dành một vùng RAM không cache cho mọi buffer DMA | Không cần nhớ gọi gì, an toàn | CPU truy cập vùng này chậm hơn | Buffer chỉ "đi qua" (JPEG từ DCMI → SD) |
| D. MPU Write-Through | Ghi đi thẳng xuống RAM, đọc vẫn cache | Không cần clean (chiều 1) | Vẫn cần invalidate (chiều 2); ghi chậm hơn | Buffer CPU ghi, DMA đọc (LCD) |
| E. Đặt buffer ở DTCM | DTCM không có cache | Nhanh nhất cho CPU, không lo cache | DMA1/2 **không** tới được, chỉ MDMA; DTCM nhỏ | Buffer nhỏ + MDMA (Ch.06 cách D) |
| F. Thuộc tính Shareable | Trên Cortex-M7, vùng Normal đánh dấu S = 1 mặc định **không được D-cache giữ** (AN4839) | Giải thích được các hành vi "cache như không chạy" | Không rõ ràng khi đọc code: tưởng có cache mà thực ra không | Học để hiểu; trong dự án dùng cách C vì tường minh hơn |

**Chọn cho dự án:**
- Buffer JPEG từ DCMI → SD: **C** (non-cacheable), vì CPU gần như không chạm vào nội dung.
- Buffer preview (CPU chuyển màu/scale) → LCD: **B**, vì CPU cần đọc nhanh.
- LCD vùng FMC: MPU **Device**.
- Vùng code: cache bật; hàm ISR nóng đặt ở ITCM nếu đo thấy cần.
Lý do cuối cùng phải dựa vào bảng đo ở L2.1–L2.2.

## 4. Lab

### L2.1 – Benchmark bộ nhớ (lõi)
1. Bật DWT CYCCNT (`CoreDebug->DEMCR |= TRCENA; DWT->CYCCNT = 0; DWT->CTRL |= CYCCNTENA`). Trên Cortex-M7 phải mở khoá
   trước bằng cách ghi `0xC5ACCE55` vào `DWT->LAR`.
2. Viết hàm đo: `memcpy` 32 KB, đọc tuần tự, ghi tuần tự, đọc ngẫu nhiên.
3. Chạy cho từng vùng: DTCM, AXI SRAM, SRAM1, SRAM4 × (D-cache on/off) × (I-cache on/off).
4. Đặt buffer vào từng vùng bằng `__attribute__((section(".axi_sram")))` + section tương ứng trong linker script.

**Bảng:** MB/s cho từng ô. **Câu hỏi:** vì sao đọc ngẫu nhiên ở AXI SRAM với cache tắt chậm hơn hẳn đọc tuần tự?
**Đạt:** bảng đầy đủ + giải thích 3 điểm bất thường nhất.

### L2.2 – Tái hiện lỗi cache rồi sửa bằng 5 cách (lõi)
1. Dùng DMA memory-to-memory (DMA1 hoặc MDMA) copy buffer A (AXI SRAM) → buffer B.
2. Kịch bản (1): CPU ghi mẫu 0xAA vào A → DMA copy → kiểm tra B. Bật cache, không clean → **thấy sai**.
3. Kịch bản (2): CPU đọc B trước (để nó vào cache) → DMA ghi mẫu mới vào B → CPU đọc lại → **thấy cũ**.
4. Sửa lần lượt bằng cách A, B, C, D, E (E dùng MDMA vì DMA1 không tới DTCM). Đo thời gian mỗi cách cho buffer 64 KB.
5. **Bẫy có chủ đích:** đặt một biến `counter` ngay sau buffer B, không căn 32 byte. Ghi `counter`, rồi invalidate B.
   Quan sát `counter` mất giá trị.

**Đạt:** tái hiện được cả hai kịch bản + bẫy căn lề; bảng thời gian 5 cách.

### L2.3 – MPU: stack guard và chống thực thi (lõi)
1. Đặt một vùng MPU 32 B **không truy cập** ở đáy stack.
2. Viết hàm đệ quy vô hạn → phải vào **MemManage fault**, không làm hỏng RAM khác. Bật `SCB->SHCSR` MEMFAULTENA.
3. Đặt XN cho AXI SRAM. Copy một hàm vào RAM rồi nhảy tới → fault. Giải thích vì sao đây là biện pháp bảo mật.

**Đạt:** cả hai fault bắt được, handler in ra `MMFAR` đúng địa chỉ.

### L2.4 – MPU cho FMC
Làm cùng Ch.07: cấu hình LCD với FMC vùng **Normal** (mặc định) → quan sát lỗi (nếu có). Đổi sang **Device** → hết lỗi.
Nếu không tái hiện được lỗi, giải thích vì sao (gợi ý: code có đọc vùng đó không?).

### L2.5 – Code ở ITCM
1. Tạo section `.itcm_text` với LMA ở flash, VMA ở ITCM, startup copy giống `.data`.
2. Đặt một hàm tính nặng (ví dụ chuyển YUV→RGB 1 dòng) vào ITCM vs flash (cache bật) vs flash (cache tắt).

**Đạt:** bảng chu kỳ 3 cấu hình + giải thích vì sao flash có cache gần bằng ITCM với vòng lặp nhỏ.

### L2.6 – [DỰ ÁN KHÁC] Chia shared TCM (chỉ có trên H72x/73x)
H750 **không có** tính năng này. Chỉ đọc để biết: trên H723 có option byte chia 192 KB TCM giữa ITCM/DTCM/AXI
(RM0468). Làm thực hành nếu Phase 2 chọn chip H723.

### L2.7 – Flash ngoài qua QUADSPI (lõi trên H750)
**Nguyên lý ngắn:** chip flash SPI (ví dụ W25Q64) nói chuyện qua 4 dây dữ liệu (Quad-SPI). Ngoại vi QUADSPI của H750 có
3 chế độ:

| Chế độ | Nguyên lý | Ưu | Nhược | Dùng cho |
|---|---|---|---|---|
| A. Indirect (gián tiếp) | Gửi lệnh đọc/ghi/xoá như SPI thường, có thể dùng DMA | Ghi/xoá được | Phải gọi hàm mỗi lần đọc | Lưu cấu hình, ảnh nhỏ |
| B. **Memory-mapped** | Flash hiện ra ở địa chỉ `0x9000 0000`, đọc như RAM | Đọc trực tiếp bằng con trỏ, cache được | **Chỉ đọc**; muốn ghi phải thoát chế độ này | Font, icon, bảng tra cứu lớn |
| C. XIP (execute in place) | Như B nhưng **chạy code** từ flash ngoài | App lớn hơn flash trong | Chậm hơn flash trong; cần bootloader cấu hình trước | **Cách các board H750 làm, kể cả board của bạn** (flash trong chỉ 128 KB) |

Các bước:
1. Kiểm tra trên schematic board: chip flash QSPI là loại gì, dung lượng bao nhiêu, nối chân nào.
2. Đọc JEDEC ID (lệnh 0x9F) bằng chế độ A.
3. Ghi một ảnh icon 32×32 vào flash, bật chế độ B, vẽ icon bằng con trỏ trực tiếp. Đo tốc độ đọc cache on/off.
4. Liên hệ Ch.13 §2.2: trên H750, chương trình chính chạy từ flash QSPI (XIP). Đo tốc độ chạy một vòng lặp tính
   toán khi code nằm ở QSPI so với ITCM (cache bật và tắt).

## 5. Nâng cao
- **AXI QoS và thứ tự ưu tiên master**: khi DCMI-DMA, LCD-DMA và CPU cùng tranh AXI SRAM, ai bị chặn? AN4891 có số liệu.
  Đây chính là lý do gây **DCMI overrun** ở Ch.06.
- **Cache maintenance bằng set/way vs by address**: khi nào clean toàn bộ cache nhanh hơn clean theo địa chỉ (buffer > kích thước cache).
- **ECC RAM**: H7 có ECC trên SRAM. Lỗi 1 bit được sửa, 2 bit gây ngắt. Vì vậy nên ghi (khởi tạo) vùng RAM trước khi đọc, nếu không có thể gặp lỗi ECC.
- **Write buffer và imprecise BusFault**: lỗi ghi vào địa chỉ sai không báo ngay tại lệnh gây lỗi (Ch.03).
- **Branch predictor, dual-issue pipeline của M7**: vì sao cùng một vòng lặp chạy 1 hay 2 lệnh/chu kỳ.

## 6. Tự kiểm tra
1. DCMI-DMA ghi frame vào AXI SRAM. CPU invalidate **trước** khi bật DMA nhưng **không** invalidate sau khi DMA xong.
   Có thể vẫn đọc sai không? (gợi ý: CPU có đọc buffer trong lúc DMA chạy không, và prefetch suy đoán)
2. Bạn cho DMA1 ghi vào buffer nằm ở DTCM. DMA1 báo lỗi qua cờ nào? Vì sao cùng buffer đó MDMA lại ghi được?
3. MPU vùng 300 KB có được không? Nếu không, bạn phủ 300 KB bằng các vùng/subregion thế nào?
4. Bạn dùng `SCB_CleanDCache()` (toàn bộ) mỗi frame 30 lần/giây. Chi phí là bao nhiêu chu kỳ với cache 32 KB đầy dòng bẩn?
   So với clean theo địa chỉ cho buffer 150 KB thì sao?

## 7. Tài liệu
- RM0433: Memory and bus architecture, Memory map, MPU (qua PM0253), RAMECC.
- PM0253: Cache, MPU, barriers.
- **AN4839** (cache), **AN4838** (MPU), **AN4891** (kiến trúc + hiệu năng, có bảng đo của ST).
- Video: `STM32H7 cache coherency DMA`, `STM32H7 OLT MPU`, `STM32H7 OLT system architecture`; Samek các bài về memory.

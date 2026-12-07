# Ch.01 – Toolchain: từ mã nguồn đến chương trình chạy trên chip

> **Vì sao cần cho máy ảnh:** Muốn đặt buffer camera vào đúng vùng RAM, hay viết bootloader, bạn phải hiểu linker script và startup code.
>
> **Cần học trước:** C cơ bản, Ch.00. · **Thời gian ước tính:** lõi 6–8 h · rộng thêm 15 h
>
> **Kết quả bàn giao:** Project CMake build + debug trong VS Code, CI xanh, bảng so sánh HAL/LL/thanh ghi.

## 1. Mục tiêu

- Giải thích được mọi bước từ file `.c` tới byte nằm trong flash: preprocess → compile → assemble → link →
  convert → flash.
- Đọc và **tự viết** được linker script và startup code cho STM32H750.
- Biết khác biệt thật (kích thước, tốc độ, độ dễ đọc) giữa **HAL, LL và thanh ghi trực tiếp**, có số đo.
- Có một project CMake + VS Code build/debug được, và CI build tự động.

## 2. Nguyên lý

### 2.1 Chuỗi biên dịch

![Chuỗi biên dịch từ main.c tới file nạp](../img/p1-chuoi-bien-dich.drawio.png)

- **Section**: `.text` (code), `.rodata` (hằng), `.data` (biến toàn cục có giá trị đầu), `.bss` (biến toàn cục = 0),
  `.isr_vector` (bảng vector ngắt), và các section bạn tự tạo (ví dụ `.dma_buffers`).
- **Symbol và relocation**: `main.o` chưa biết địa chỉ của `HAL_Delay`. Linker gán địa chỉ và vá lại.
- **VMA vs LMA**: `.data` *nằm* trong flash (LMA, Load Memory Address) nhưng *chạy* ở RAM (VMA). Startup code phải
  **copy** từ LMA sang VMA trước `main()`, và **xoá** `.bss` về 0.

### 2.2 Từ reset tới `main`

1. Chip đọc **word đầu** của bảng vector (địa chỉ boot) → nạp vào **MSP** (stack pointer).
2. Đọc **word thứ hai** → nhảy tới `Reset_Handler`.
3. `Reset_Handler`: (tuỳ code) `SystemInit()` (FPU, VTOR) → copy `.data` → xoá `.bss` → `__libc_init_array()`
   (gọi constructor C++/`__attribute__((constructor))`) → `main()`.

Trên H7, địa chỉ boot nằm trong option bytes `BOOT_ADD0`/`BOOT_ADD1` (RM0433, chương Boot), chọn bằng chân BOOT0. Đây là
nền của Ch.13.

### 2.3 Linker script

Hai khối chính:
- `MEMORY { FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 128K  DTCM (rw) : ...  AXI_SRAM (rw) : ... }`
- `SECTIONS { .isr_vector : { KEEP(*(.isr_vector)) } > FLASH ... .data : { ... } > DTCM AT> FLASH ... }`

`KEEP` ngăn `--gc-sections` xoá bảng vector, vì không ai "gọi" nó. `AT>` khai báo LMA. Các ký hiệu như `_sdata`,
`_edata`, `_sidata`, `_sbss`, `_ebss`, `_estack` là cầu nối giữa linker script và startup code.

### 2.4 Các tầng thư viện của ST

| Tầng | Ví dụ | Bản chất |
|---|---|---|
| CMSIS-Core | `core_cm7.h`, `SCB->VTOR`, `__DSB()` | Định nghĩa của Arm cho lõi Cortex-M7 |
| CMSIS-Device | `stm32h723xx.h`: `GPIOA->BSRR`, các macro bit | Struct thanh ghi do ST viết |
| LL (Low-Layer) | `LL_GPIO_SetOutputPin()` | Hàm inline mỏng trên thanh ghi, gần như không tốn thêm |
| HAL | `HAL_GPIO_WritePin()`, `HAL_DCMI_Start_DMA()` | Trừu tượng, có trạng thái, callback, timeout. Dễ dùng, nặng hơn |

### 2.5 Tối ưu hoá

- `-O0`: dễ debug, chậm và to. `-Og`: debug được mà vẫn tối ưu vừa phải. `-O2`/`-O3`: nhanh. `-Os`: nhỏ.
- `-ffunction-sections -fdata-sections` + `-Wl,--gc-sections`: mỗi hàm một section, linker xoá cái không dùng.
- `-flto`: tối ưu xuyên file.
- `--specs=nano.specs`: newlib-nano, `printf` nhỏ hơn rất nhiều. `-u _printf_float` nếu cần in số thực.
- **⚑ Bẫy:** code chạy ở `-O0` nhưng hỏng ở `-O2` thường do **thiếu `volatile`** (biến chia sẻ với ngắt/DMA), hoặc
  do vòng lặp delay rỗng bị xoá. Đây là hiện tượng bạn **phải tự gặp** ở L1.4.

## 3. Các cách xây dựng project

| Cách | Nguyên lý | Ưu | Nhược | Khi nào dùng |
|---|---|---|---|---|
| **A. CubeMX → CMake + VS Code** (extension STM32 chính hãng hoặc Cortex-Debug) | CubeMX sinh code init + CMakeLists, build bằng arm-none-eabi-gcc, debug qua ST-Link GDB server/OpenOCD | Kiểm soát được linker script, CI dễ, editor tốt | Phải hiểu CMake | **Dự án chính** |
| B. STM32CubeIDE | IDE Eclipse của ST, cùng compiler | Tất cả trong một, xem thanh ghi ngoại vi (SFR view) tiện | Nặng, khó CI, project file khó đọc | Đối chiếu khi debug ngoại vi (SFR view rất tốt) |
| C. Makefile tay + startup/linker tự viết + CMSIS, **không HAL** | Bạn viết mọi thứ | Hiểu tận gốc | Mất thời gian | Lab học, bootloader nhỏ |
| D. HAL vs LL vs thanh ghi cho cùng tác vụ | So sánh | Có số đo thật | — | L1.3 |
| E. [DỰ ÁN KHÁC] Zephyr RTOS | Devicetree + Kconfig + west | Trừu tượng phần cứng chuẩn công nghiệp, nhiều board | Học cong dốc, hỗ trợ camera DCMI cho H7 còn hạn chế, phải kiểm theo phiên bản Zephyr | Dự án đa nền tảng |
| F. [DỰ ÁN KHÁC] Rust `embassy-stm32` | Async Rust, HAL an toàn kiểu | An toàn bộ nhớ, async rất hợp DMA | Hệ sinh thái camera/FatFs còn mỏng | Bạn đang học Rust: làm blink + UART để so sánh |
| G. [DỰ ÁN KHÁC] Arduino STM32 core | Tầng Arduino trên HAL | Nhanh có kết quả | Che giấu gần hết, khó tối ưu | Prototype nhanh |

**Chọn cho dự án: A**, vì đó là toolchain đã chốt, bootloader cần linker script tuỳ ý, và CI cần build không giao diện.
Dùng HAL cho ngoại vi phức tạp (USB, SDMMC lúc đầu), **LL hoặc thanh ghi cho đường nóng** (ISR, DCMI/DMA khởi động
lại mỗi frame). Làm cách C ít nhất một lần để hiểu cách A đang làm hộ bạn những gì.

## 4. Lab

### L1.1 – Blink theo cách A, rồi B (lõi)
1. CubeMX: chọn STM32H750VBTx, cấu hình clock tạm HSI, một GPIO LED (theo pin map Ch.00), UART log.
   Project Manager → Toolchain = **CMake**.
2. Build bằng `cmake --preset Debug && cmake --build --preset Debug`. Nạp bằng `STM32_Programmer_CLI`.
3. Debug trong VS Code: đặt breakpoint ở `main`, bước qua từng dòng, xem thanh ghi GPIO.
4. Mở cùng file `.ioc` bằng CubeIDE, build, so kích thước `.elf`.

**Đo:** `arm-none-eabi-size firmware.elf` (text/data/bss) cho A và B.
**Đạt:** LED nháy, breakpoint dừng được; giải thích được nếu kích thước khác nhau (cờ compiler khác).

### L1.2 – Đọc map file (lõi)
1. Thêm `-Wl,-Map=firmware.map`.
2. Trả lời từ map file: `Reset_Handler` ở địa chỉ nào? `.data` LMA/VMA là bao nhiêu? Hàm nào to nhất? `printf` tốn
   bao nhiêu byte?
3. Thêm `-u _printf_float`, so sánh lại.

**Đạt:** có bảng top-10 symbol lớn nhất (dùng `arm-none-eabi-nm --size-sort -S`).

### L1.3 – HAL vs LL vs thanh ghi
Cùng một việc: toggle một chân càng nhanh càng tốt trong vòng lặp vô hạn.
1. `HAL_GPIO_TogglePin`.
2. `LL_GPIO_TogglePin`.
3. Ghi thẳng `GPIOx->BSRR` (set rồi reset).
4. Đo tần số bằng logic analyzer (nếu quá 4 MHz, đếm bằng timer input capture hoặc chia bằng cách toggle mỗi N lần).
5. Lặp lại với `-O0`, `-Og`, `-O2`.

**Bảng kết quả:** 3 cách × 3 mức tối ưu → tần số + kích thước code của hàm.
**Câu hỏi:** Vì sao BSRR "atomic" còn ODR `^=` thì không? Kịch bản ngắt nào làm `ODR ^=` sai?
**Đạt:** bảng đủ 9 ô + giải thích bằng assembly (xem `objdump -d`).

### L1.4 – Gặp lỗi `volatile` có chủ đích
1. Viết một biến cờ được ngắt timer (hoặc EXTI nút) set, vòng lặp main chờ cờ. **Không** khai báo `volatile`.
2. Chạy `-O0` (chạy đúng) rồi `-O2` (treo). Mở `objdump`, chỉ ra lệnh nào bị compiler đưa ra ngoài vòng lặp.
3. Sửa bằng `volatile`. Thảo luận: `volatile` có đủ cho biến 64-bit dùng chung với ngắt không? (gợi ý: atomic, tearing)

**Đạt:** có đoạn assembly trước/sau trong nhật ký.

### L1.5 – Bare-metal từ con số 0 (cách C)
1. Thư mục mới, không CubeMX. Chỉ dùng header CMSIS (`stm32h723xx.h`, `core_cm7.h`).
2. Tự viết: linker script (FLASH, DTCM, AXI SRAM), `startup.c` (bảng vector là mảng con trỏ hàm trong section
   `.isr_vector`, `Reset_Handler` copy `.data`/xoá `.bss`), `main.c` bật clock GPIO bằng RCC rồi blink.
3. Makefile tay: các cờ `-mcpu=cortex-m7 -mthumb -mfpu=fpv5-d16 -mfloat-abi=hard` (FPU của Cortex-M7 trên H7 là loại double precision, tên trong GCC là `fpv5-d16`).
4. Cố tình quên copy `.data`: biến `int x = 5;` trong main đọc được bao nhiêu?

**Đạt:** blink chạy với firmware < 1 KB; giải thích được từng byte đầu tiên của `.bin` (dùng `xxd`).

### L1.6 – CI
GitHub Actions: cài `gcc-arm-none-eabi`, build mọi target, lưu artifact `.elf/.bin/.map`. Thêm `-Wall -Wextra -Werror`.

**Đạt:** badge xanh trên repo.

### L1.7 – [DỰ ÁN KHÁC] Blink + UART bằng Rust embassy
Dùng `embassy-stm32` với feature cho STM32H750VB. So sánh: kích thước binary, thời gian build, cảm giác khi viết code dùng DMA
bằng `async`. Ghi nhận xét ½ trang.

## 5. Nâng cao
- **Đọc chuẩn ABI AAPCS**: thanh ghi nào truyền tham số, cái nào callee phải giữ. Cần cho Ch.03 (phân tích HardFault)
  và Ch.13 (nhảy sang app).
- **Thumb-2 encoding**: vì sao địa chỉ hàm trong bảng vector có bit 0 = 1.
- **Reproducible build**: cùng mã nguồn ra cùng `.bin` (bỏ `__DATE__`, dùng `SOURCE_DATE_EPOCH`). Cần cho ký firmware ở Ch.13.
- **Nhúng version**: `git describe --dirty` vào firmware qua CMake `configure_file`.
- **Linker script nâng cao**: đặt hàm vào ITCM (`.itcm_text` copy lúc khởi động), section `NOLOAD` cho buffer lớn
  (không xoá, khởi động nhanh hơn), `ASSERT()` trong linker script để báo lỗi nếu bootloader vượt 128 KB.

## 6. Tự kiểm tra
1. Bạn khai báo `uint8_t frame[300*1024];` toàn cục. Nó vào `.bss`. Startup xoá nó về 0 mất bao lâu ở 64 MHz HSI?
   Có cách nào bỏ qua không, và khi nào bỏ qua là nguy hiểm?
2. Nếu bảng vector bị `--gc-sections` xoá, chip làm gì sau reset? Ở bước nào trong §2.2 nó hỏng?
3. Vì sao `.data` cần nằm cả ở flash và RAM, còn `.bss` chỉ cần RAM?
4. HAL dùng `HAL_GetTick()` dựa trên SysTick. Nếu bạn gọi `HAL_Delay()` trong một ISR có priority cao hơn SysTick,
   chuyện gì xảy ra? Vì sao?

## 7. Tài liệu
- Arm: *Cortex-M7 Devices Generic User Guide*; GNU `ld` manual (chương Linker Scripts).
- ST: PM0253, RM0433 (chương Boot, RCC), UM "Description of STM32H7 HAL and low-layer drivers" [tìm số UM].
- Video: Samek *Modern Embedded Systems Programming* bài về startup code và linker script; `Jacob Sorber linker script`.

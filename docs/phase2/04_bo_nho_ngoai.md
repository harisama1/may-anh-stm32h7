# Ch.04 – Bộ nhớ ngoài: SDRAM, HyperRAM/PSRAM, flash

> **Vì sao cần cho máy ảnh:** Video 720p và ảnh 5 MP cần bộ đệm lớn hơn RAM trong của H723 (đã tính ở yêu cầu). Đây là
> khối tốc độ cao nhất trên board (~100 MHz), nên quyết định cả số lớp PCB lẫn cách đi dây.
>
> **Cần học trước:** Ch.01 (pin map, băng thông), Phase 1 Ch.02 (MPU/cache), Ch.11 (kích thước buffer) · **Thời gian ước tính:** lõi 8 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Sheet `memory`, bảng ràng buộc layout (chiều dài, nhóm tín hiệu), kế hoạch test bộ nhớ khi bring-up.

## 1. Mục tiêu

- Hiểu SDRAM hoạt động thế nào (hàng/cột/bank, refresh, CAS latency) để cấu hình FMC và đi dây đúng.
- So sánh SDRAM với HyperRAM/PSRAM qua OCTOSPI về số chân, băng thông, khả năng hàn tay.
- Ra được bảng ràng buộc layout cho Ch.10.

## 2. Nguyên lý

### 2.1 SDRAM (Synchronous DRAM)
- Bộ nhớ chia **bank** (4), mỗi bank là ma trận **hàng × cột**. Đọc một ô: mở hàng (**ACTIVE**), đọc cột (**READ**) sau
  `tRCD`, dữ liệu ra sau **CAS latency** (2–3 chu kỳ), đóng hàng (**PRECHARGE**).
- Tụ trong ô nhớ rò điện → phải **refresh** định kỳ (ví dụ 8192 hàng trong 64 ms) [CHƯA KIỂM theo datasheet chip].
- Mọi tín hiệu lấy mẫu theo **SDCLK**, nên tất cả phải đến chân SDRAM trong cửa sổ setup/hold. Vì vậy cần
  **cân chiều dài** và **đường ngắn**.
- Ví dụ chip: **W9825G6KH** (Winbond, 32 MB, 16 bit, TSOP-II 54 chân, 3.3 V) [CHƯA KIỂM hàng VN]. TSOP hàn tay được.

### 2.2 FMC SDRAM trên H723
- Tần số SDCLK = HCLK/2 hoặc /3. Giới hạn tần số SDRAM của FMC trong datasheet [CHƯA KIỂM, thường ~100–133 MHz tuỳ điện áp/tải].
- Thông số timing (TMRD, TXSR, TRAS, TRC, TWR, TRP, TRCD) nhập vào FMC lấy từ datasheet SDRAM, đổi ra chu kỳ SDCLK.
- Chung **bus dữ liệu** với LCD 8080 (khác bank, khác chân chọn chip).

### 2.3 HyperRAM / PSRAM qua OCTOSPI
- **HyperRAM** (HyperBus): 8 dây dữ liệu DDR + CK (+CK#) + CS + RWDS = ~12 chân. Băng thông cao, có thể map vào bộ nhớ
  (memory-mapped) để DMA ghi trực tiếp. Board tham chiếu ST **STM32H735G-DK** dùng HyperRAM [CHƯA KIỂM].
- **PSRAM octal/quad** (ví dụ APS6408L octal, APS6404L quad SOP-8): tương tự, quad thì chậm hơn nhiều.
- Hầu hết HyperRAM/octal PSRAM là **BGA 24 bi** → khó hàn tay (cần hot-air/reflow + kiểm tra khó).

## 3. Các cách giải

| Cách | Chân | Băng thông lý thuyết | Gói | Hàn tay | Board tham chiếu | Khi nào |
|---|---|---|---|---|---|---|
| A. **SDRAM 16 bit (FMC)** | ~39 | 16 bit × ~100 MHz ≈ 200 MB/s (thực tế ~50–70%) | TSOP-II 54 | ✓ | Nhiều board Disco/Eval H7 | **Dự án (đã chốt)** |
| B. SDRAM 32 bit | ~55 | Gấp đôi | TSOP / BGA | ✓/✗ | Board Eval | Không đủ chân LQFP144 |
| C. HyperRAM (OCTOSPI) | ~12 | DDR 8 bit × ~100–200 MHz [CHƯA KIỂM] | BGA-24 | ✗ (khó) | STM32H735G-DK | **Phương án dự phòng** nếu pin map O6 không đủ chân |
| D. Octal PSRAM | ~11 | Tương tự C | BGA-24 | ✗ | — | Như C |
| E. Quad PSRAM SOP-8 | 6 | ~66 MB/s [CHƯA KIỂM] | SOP-8 | ✓ | — | [DỰ ÁN KHÁC] buffer nhỏ, chậm |
| F. Không RAM ngoài | 0 | — | — | — | — | Không đạt F2 (720p) |

**Chọn A**, giữ quyết định ở yêu cầu. Lý do: hàn tay được, nhiều tài liệu, băng thông dư. **Nhưng** nếu bài toán pin
map ở Ch.01 không giải được với LQFP144, thì C là lối thoát. Khi đó cần đổi cách lắp ráp (PCBA cho riêng chip BGA, Ch.11).

### Flash ngoài (tuỳ chọn)
| Cách | Ví dụ | Dùng cho |
|---|---|---|
| Không có | — | Firmware trong 1 MB flash trong |
| **W25Q128JV (SOIC-8, 16 MB) qua OCTOSPI quad** | Winbond | Slot B bootloader, font/icon, log lỗi |
| Octal flash | MX25LM | [DỰ ÁN KHÁC] XIP tốc độ cao |

## 4. Lab

### L4.1 – Đọc datasheet SDRAM (lõi)
Lập bảng timing (tRCD, tRP, tRAS, tRC, tWR, tXSR, tMRD, refresh) → đổi ra chu kỳ ở SDCLK 100 MHz, 110 MHz, 137.5 MHz.
Kiểm tần số nào FMC + chip cho phép.

### L4.2 – Vẽ sheet `memory` (lõi)
SDRAM: mọi chân theo pin map Ch.01, tụ decoupling theo datasheet SDRAM (mỗi cặp VDD/VDDQ một 100 nF + bulk), điện trở nối
tiếp 22–33 Ω trên SDCLK gần MCU (tuỳ chọn, để 0 Ω nếu không chắc, chỉnh sau khi đo) [ASSUME, kiểm lại bằng board tham chiếu].
Flash: CS kéo lên 10 kΩ (chip không bị chọn khi MCU reset).

### L4.3 – Bảng ràng buộc layout (lõi, giao cho Ch.10)
| Nhóm | Tín hiệu | Ràng buộc đề xuất | Nguồn |
|---|---|---|---|
| Clock | SDCLK | Ngắn nhất, có đường hồi liền | App note / board tham chiếu |
| Dữ liệu | D0–D15, DQM0–1 | Chênh chiều dài so với SDCLK ≤ ? mm | Tính từ setup/hold |
| Địa chỉ/lệnh | A0–A12, BA, RAS, CAS, WE, CS, CKE | Chênh ≤ ? mm | |
| Toàn bộ | | Dài tối đa ≤ ? mm, cùng lớp tham chiếu GND | |

**Tính ? từ timing:** thời gian lan truyền trên FR4 ≈ 6–7 ps/mm [ASSUME, theo εr hiệu dụng]. So với setup/hold (ns) để
thấy biên rất rộng ở 100 MHz. Kết luận: cân ± vài mm là thừa đủ. Đây là bài học **"tính trước, đừng cân chiều dài theo cảm tính"**.

### L4.4 – Kế hoạch test bộ nhớ (cho Ch.12)
Viết trước đặc tả test: kiểm dây dữ liệu (walking 1), kiểm dây địa chỉ (ghi tại địa chỉ lũy thừa 2), kiểm toàn bộ ô
(March C−), kiểm ở nhiệt độ cao. Mỗi test phát hiện loại lỗi gì (chập, hở, dính).

### L4.5 – [Rộng] Phương án HyperRAM
Giải lại pin map với HyperRAM thay SDRAM: tiết kiệm bao nhiêu chân? Đọc schematic STM32H735G-DK phần HyperRAM. Viết ½ trang
so sánh để dùng cho Phase 4 (STM32N6 cũng dùng bộ nhớ xSPI).

## 5. Nâng cao
- **Signal integrity**: phản xạ trên đường dài, khi nào cần điện trở nối tiếp (đường dài > λ/10 của thời gian sườn).
- **Mô phỏng IBIS**: dùng mô hình IBIS của STM32 và SDRAM để xem dạng sóng (công cụ free: một số mô phỏng SI mã nguồn mở).
- **Bảo vệ khi lỗi**: ECC phần mềm? MPU vùng SDRAM; xử lý lỗi bus khi SDRAM chưa khởi tạo.

## 6. Tự kiểm tra
1. Quên refresh (cấu hình sai bộ đếm refresh). Dữ liệu mất sau bao lâu? Test ngắn ngay sau khi ghi có phát hiện không?
2. Một dây dữ liệu D5 hở mạch. Test walking-1 cho kết quả thế nào? March C− thì sao?
3. Vì sao cùng 16 bit, SDRAM tốn 39 chân còn HyperRAM chỉ 12?

## 7. Tài liệu
- Datasheet W9825G6KH (Winbond) hoặc chip bạn chọn; datasheet HyperRAM (Infineon/ISSI) để so sánh.
- RM0468 (FMC SDRAM controller, OCTOSPI), AN4891 (hiệu năng), schematic board Disco/Eval có SDRAM.
- Micron technical notes về SDRAM (nguyên lý) [tìm số TN].
- Video: `how SDRAM works rows columns banks`, `STM32 FMC SDRAM CubeMX`, **Phil's Lab** `SDRAM length matching`.

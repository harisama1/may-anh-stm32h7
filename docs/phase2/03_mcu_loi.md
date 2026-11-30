# Ch.03 – Khối MCU: nguồn, decoupling, thạch anh, reset, boot, debug

> **Vì sao cần cho máy ảnh:** MCU là trung tâm, nhưng mạch quanh nó (tụ, thạch anh, chân VCAP, BOOT0) là chỗ hay sai nhất
> ở board đầu tiên. Một lỗi ở đây thì không nạp được firmware và mọi khối khác đều không test được.
>
> **Cần học trước:** Ch.01 (pin map), Phase 1 Ch.03 (clock) · **Thời gian ước tính:** lõi 8 h · rộng thêm 6 h
>
> **Kết quả bàn giao:** Sheet `mcu` với decoupling theo AN, thạch anh đã tính tải, mạch reset/boot/debug.

## 1. Mục tiêu

- Đọc phần "power supply scheme" của datasheet H723 và vẽ đúng từng chân nguồn.
- Tính tụ tải thạch anh theo AN2867 và kiểm biên khởi động (gain margin).
- Thiết kế reset, BOOT0, đầu debug sao cho **không bao giờ khoá chết board**.

## 2. Nguyên lý

### 2.1 Các chân nguồn của H723 [CHƯA KIỂM toàn bộ, đối chiếu DS mục Power supply scheme]

| Chân | Chức năng | Gợi ý tụ (kiểm lại DS/AN) |
|---|---|---|
| VDD (nhiều chân) | Nguồn I/O + LDO nội | 100 nF mỗi chân + 4.7 µF chung |
| VDDA | Analog (ADC) | 1 µF + 100 nF, lọc bằng ferrite từ 3V3 |
| VREF+ | Điện áp chuẩn ADC | Nối VDDA qua lọc hoặc tham chiếu riêng |
| VDD33USB | Transceiver USB | 100 nF + 1 µF |
| VBAT | Miền backup (RTC) | 100 nF; nối pin cúc áo / VDD qua diode |
| **VCAP** | Đầu ra LDO lõi bên trong | **Tụ ceramic theo DS (ví dụ 2 × 2.2 µF)**. Thiếu thì chip không chạy |
| VSS | GND | Nối thẳng mặt GND bằng via ngắn |

### 2.2 ⚑ Cấu hình cấp nguồn lõi H7 phải khớp phần cứng
H7 có nhiều chế độ cấp nguồn cho lõi (LDO, bypass, và SMPS ở một số mã chip). Firmware phải gọi đúng
`HAL_PWREx_ConfigSupply(PWR_LDO_SUPPLY)` (hoặc chế độ tương ứng) **khớp với mạch**. Sai cấu hình có thể khiến chip
**không kết nối debug được nữa**, phải cứu bằng BOOT0. H723 có/không có SMPS? [CHƯA KIỂM, đọc DS]. Ghi rõ trên schematic
một dòng chú thích: "Supply config = LDO".

### 2.3 Decoupling: vì sao và bao nhiêu
IC hút dòng theo xung clock. Đường dây từ nguồn có cảm kháng, nên dòng tức thời phải đến từ **tụ đặt sát chân**. Tụ
nhỏ (100 nF) cho tần số cao, tụ lớn (µF) cho tần số thấp hơn. Khoảng cách và **vòng diện tích nhỏ** (chân → tụ → via
GND) quan trọng hơn giá trị chính xác. Tham khảo ADI MT-101, TI SLOA089 trong `references_index.md`.

### 2.4 Thạch anh HSE (AN2867)
`C_L = (C1 × C2)/(C1 + C2) + C_stray`. Với C1 = C2: `C1 = 2 × (C_L − C_stray)`. C_stray thường 2–5 pF [ASSUME].
Kiểm **gain margin = gm_crit_max (của chip) / gm_crit (của thạch anh)** ≥ 5 theo AN2867. gm_crit phụ thuộc ESR, C0, C_L, tần số.
**LSE 32.768 kHz**: rất nhạy (drive yếu), đặt sát chip, không cho đường tín hiệu đi dưới.

### 2.5 Reset và BOOT0
- NRST có pull-up nội; thêm **tụ 100 nF** xuống GND + nút reset.
- **BOOT0**: điện trở kéo xuống (chạy flash) + nút/jumper kéo lên (vào ROM bootloader). Đây là **lối thoát cứu chip**
  (Phase 1 Ch.13). Bắt buộc phải có, kể cả khi đã có bootloader riêng.

### 2.6 Debug

| Cách | Đầu nối | Ưu | Nhược |
|---|---|---|---|
| A. Header 2.54 mm 4–5 chân (SWDIO, SWCLK, GND, 3V3, NRST) | Rẻ, dây Dupont | Tốn chỗ | Prototype |
| B. **Cortex Debug 10 chân 1.27 mm** | Chuẩn Arm, có SWO, NRST | Cần cáp chuyển | **Dự án** (+ UART trên 1 header khác) |
| C. Tag-Connect TC2030 | Pad trên PCB, không cần hàn đầu nối | Gần như không tốn chỗ | Cáp đắt | Sản phẩm thật |
| D. Chỉ USB DFU, không SWD | Không chân | Mất debug | Không bao giờ cho board đầu tiên |

## 3. Các cách giải (decoupling)

| Cách | Nguyên lý | Khi nào |
|---|---|---|
| A. **Theo AN/board tham chiếu ST** (100 nF mỗi VDD + bulk) | Đã được hãng kiểm | **Dự án** |
| B. Mạng tụ tối ưu theo trở kháng mục tiêu (PDN target impedance) | Tính Z_target = ΔV/ΔI, chọn tụ phủ dải tần | [Nâng cao]; FPGA/SoC lớn (Phase 4) |
| C. Ít tụ (chỉ bulk) | Tiết kiệm | Không bao giờ |

## 4. Lab

### L3.1 – Vẽ sheet `mcu` (lõi)
Theo datasheet + schematic NUCLEO-H723ZG. Mỗi chân nguồn có tụ riêng. Ghi chú supply config. Chân không dùng: để
trống hay nối GND? (đọc AN về chân không dùng của ST, ví dụ AN4899 về GPIO [CHƯA KIỂM]).

### L3.2 – Tính thạch anh (lõi)
Chọn thạch anh 25 MHz (gói HC-49SMD hoặc 3225 có hàng VN). Từ datasheet thạch anh lấy C_L, ESR, C0. Tính C1/C2 và gain
margin. Ghi vào `power_calc.py` hoặc `xtal_calc.py`.

### L3.3 – Bảng so sánh debug + chọn
Chọn B hoặc C, kèm header UART. Thêm test point cho NRST, BOOT0, SWO.

### L3.4 – [Rộng] Đọc errata về nguồn/clock
Đọc errata H72x/73x, liệt kê lỗi silicon liên quan nguồn, clock, FMC, DCMI, SDMMC, USB. Lỗi nào ảnh hưởng thiết kế?

## 5. Nâng cao
- **PDN analysis**: đo trở kháng mạng nguồn (cần VNA), mô phỏng bằng công cụ hãng tụ (Murata SimSurfing).
- **Brown-out**: chọn mức BOR trong option byte theo đường cong xả pin + sụt áp khi tải xung (Ch.02 L2.3).
- **Bảo vệ ESD trên chân debug** khi lộ ra ngoài vỏ.

## 6. Tự kiểm tra
1. Quên tụ VCAP. Triệu chứng khi cấp điện là gì? Có hỏng chip không?
2. C_L thạch anh = 10 pF, C_stray = 4 pF. C1 = C2 = ? Nếu lắp nhầm 22 pF, tần số lệch lên hay xuống? Có khởi động không?
3. Vì sao BOOT0 phải có điện trở kéo xuống chứ không để hở?

## 7. Tài liệu
- DS STM32H723 (Power supply scheme, Electrical characteristics), RM0468 (PWR), errata.
- **AN2867** (thạch anh), AN về hardware development cho H72x/73x [CHƯA KIỂM: có thể là AN5307], schematic NUCLEO-H723ZG.
- ADI MT-101, TI SLOA089 (decoupling).
- Video: **Phil's Lab** `STM32 hardware design decoupling crystal`, **Robert Feranec** `decoupling capacitors placement`.

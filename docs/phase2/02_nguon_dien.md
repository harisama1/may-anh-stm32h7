# Ch.02 – Nguồn điện: USB-C, bảo vệ, sạc pin, power-path, buck-boost, LDO, bật/tắt mềm, đo pin

> **Vì sao cần cho máy ảnh:** Nguồn là khối gây hỏng board nhiều nhất: sụt áp khi thẻ SD ghi làm MCU reset, nhiễu nguồn
> xung làm ảnh có sọc, sạc sai thì cháy pin. Yêu cầu NF1 (≥ 2 h quay) cũng được quyết định ở đây.
>
> **Cần học trước:** Ch.01 (ngân sách dòng), Phase 1 Ch.14 · **Thời gian ước tính:** lõi 16 h · rộng thêm 15 h
>
> **Kết quả bàn giao:** Schematic sheet `power` có tính toán, mô phỏng, và trích nguồn datasheet cho từng linh kiện.

## 1. Mục tiêu

- Hiểu từng khối của chuỗi nguồn máy ảnh chạy pin, và so sánh mọi kiến trúc hợp lý cho mỗi khối.
- Tự tính: dòng, công suất tiêu tán, nhiệt, cuộn cảm, tụ, ripple, hiệu suất, thời gian chạy pin.
- Mô phỏng ít nhất 3 mạch con trước khi vẽ layout.

## 2. Nguyên lý theo từng khối

### 2.1 Đầu vào USB-C (không có PD)
- Thiết bị nhận nguồn (sink) đặt **điện trở 5.1 kΩ xuống GND trên CC1 và CC2, mỗi chân một điện trở riêng**. Sạc
  Type-C thấy Rd nên mới cấp 5 V. Thiếu Rd thì sạc C-to-C **không cấp điện** (lỗi kinh điển).
- Không đàm phán PD nên chỉ có 5 V, tối đa 3 A theo mức Rp của nguồn [CHƯA KIỂM: USB Type-C spec §4.5]. Đọc điện áp
  CC bằng ADC để biết nguồn cho 0.5/1.5/3 A là **bài nâng cao**.
- Bảo vệ VBUS: TVS (chống xung), quá áp (sạc rởm có thể đưa 9–20 V), ngược cực (với USB-C ít gặp), cầu chì/eFuse (quá dòng).

### 2.2 Sạc LiPo 1S
Quá trình **CC/CV**: dòng hằng (CC) tới 4.2 V, rồi áp hằng (CV) cho tới khi dòng giảm còn ~C/10. Có **tiền sạc** khi
pin < 3.0 V. Phải theo dõi **nhiệt độ pin (NTC)**: không sạc khi < 0 °C hoặc > 45 °C (theo datasheet pin).
**Power-path**: khi cắm USB, hệ thống chạy thẳng từ USB và pin chỉ nhận phần dòng dư. Không có power-path thì pin
vừa sạc vừa xả, bộ sạc **đo sai thời điểm kết thúc** và máy có thể không khởi động khi pin cạn mà vẫn cắm USB.

### 2.3 Tạo 3V3 từ pin 3.0–4.2 V
Pin có thể cao hơn (4.2) hoặc thấp hơn (3.0) 3.3 V. **LDO** chỉ hạ áp: dưới khoảng 3.4 V là mất ổn áp, nên bỏ phí
khoảng 25% dung lượng pin [ASSUME, đọc đường cong xả của pin]. **Buck-boost** vừa hạ vừa nâng, giữ 3V3 tới tận 3.0 V
hoặc thấp hơn.

### 2.4 Rail camera
AVDD 2.8 V cần **ít nhiễu, PSRR cao** (nhiễu nguồn hiện thành nhiễu ảnh). Nên dùng **LDO sau nguồn xung**: LDO lọc
nhiễu tần số chuyển mạch (PSRR ở 1–2 MHz quan trọng, không chỉ ở 1 kHz). DVDD 1.5 V: LDO nhỏ, hoặc regulator nội của
cảm biến.

### 2.5 Ngắt nguồn từng khối (load switch)
Để tắt camera/LCD/thẻ SD khi không dùng (tiết kiệm pin) và để **reset cứng** thẻ SD bị treo. Load switch có
**giới hạn tốc độ tăng áp (slew)**, tránh dòng xung nạp tụ làm sụt rail chính.

### 2.6 Bật/tắt máy
Máy ảnh thật dùng **nút nhấn mềm**: nhấn giữ → bật, MCU giữ nguồn; nhấn giữ khi đang chạy → MCU đóng file, tắt nguồn.

### 2.7 Đo pin
- Đo áp bằng ADC: đơn giản nhưng sai khi có tải (sụt áp trên điện trở trong của pin).
- **Fuel gauge ModelGauge** (đo áp + mô hình pin) hoặc **đếm coulomb** (đo dòng qua điện trở shunt).

## 3. Các cách giải

### 3.1 Bảo vệ đầu vào

| Cách | Linh kiện ví dụ (kiểm hàng VN) | Chống được | Nhược |
|---|---|---|---|
| A. Chỉ TVS | SMF5.0A, TPD1E10B06 | Xung ESD/surge | Không chống quá áp kéo dài |
| B. **TVS + IC chống quá áp (OVP)** | TPD1S514 (TI) [CHƯA KIỂM] | Sạc rởm 9–20 V | Thêm IC |
| C. eFuse | TPS2595 (TI) | Quá áp + quá dòng + khởi động mềm | Đắt hơn |
| D. Cầu chì PTC | Polyfuse 0805 | Ngắn mạch | Chậm, sụt áp |

### 3.2 Bộ sạc

| Cách | Ví dụ | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Sạc tuyến tính đơn giản, không power-path | MCP73831 (Microchip), TP4056 | Rẻ, ít linh kiện | Nóng: P = (5 − V_pin) × I; không power-path | [DỰ ÁN KHÁC] thiết bị ít dòng |
| B. **Tuyến tính có power-path** | BQ24072/BQ24074 (TI) [CHƯA KIỂM hàng VN] | Hệ thống chạy từ USB, quản lý dòng vào, có NTC | Vẫn tỏa nhiệt khi sạc dòng lớn | **Dự án** nếu sạc ≤ 1 A |
| C. Sạc xung có power-path + I2C | BQ25601 / BQ25895 (TI) | Mát, sạc nhanh, đo áp/dòng qua I2C | Có cuộn cảm, layout nguồn xung, phức tạp | Pin lớn / sạc nhanh |
| D. PMIC tích hợp | AXP2101 (X-Powers, đã dùng ở đồng hồ) | Sạc + nhiều rail + fuel gauge trong 1 IC | Phụ thuộc 1 hãng; tài liệu tiếng Anh hạn chế | Thiết bị nhỏ gọn |

**Tính nhiệt cho cách B:** sạc 1 A, pin 3.6 V, vào 5 V → P ≈ (5 − 3.6) × 1 = **1.4 W** trên một IC nhỏ. Tra R_θJA →
nhiệt độ tăng bao nhiêu? Có vượt giới hạn không? Từ đó chọn dòng sạc.

### 3.3 Nguồn 3V3

| Cách | Ví dụ | Hiệu suất | Nhiễu | Pin dùng được tới | Khi nào |
|---|---|---|---|---|---|
| A. LDO | TLV75533, AP2112 | V_out/V_in ≈ 79% ở 4.2 V, 92% ở 3.6 V | Rất thấp | ~3.45 V | [DỰ ÁN KHÁC] tải nhỏ |
| B. Buck | TPS62xxx | 90%+ | Trung bình | ~3.45 V (100% duty) | Pin 2S hoặc nguồn ≥ 4.5 V |
| C. **Buck-boost** | TPS63020, TPS63802 (TI) | 85–95% | Trung bình, đổi chế độ ở ~3.3 V | **~2.5 V** | **Dự án** |
| D. Boost lên 5 V rồi LDO | — | Thấp | Thấp | Thấp | Khi cần cả 5 V |

**Chọn:** C, theo datasheet và **thiết kế layout tham chiếu của TI** (EVM). Tính: cuộn cảm theo công thức trong
datasheet, tụ vào/ra, ripple, dòng đỉnh cuộn cảm ≤ dòng bão hoà.

### 3.4 Rail camera

| Cách | Ví dụ | PSRR @ 1 MHz | Ghi chú |
|---|---|---|---|
| A. LDO thường | AMS1117, AP2112 | Thấp | Rẻ, nhưng nhiễu nguồn xung lọt qua |
| B. **LDO nhiễu thấp, PSRR cao** | TLV755xx, TPS7A20 (TI) | Cao hơn nhiều [CHƯA KIỂM số] | **Dự án** |
| C. Lọc LC/ferrite trước LDO | BLM18 ferrite + tụ | Thêm suy giảm ở MHz | Kết hợp B |
| D. Regulator nội của OV5640 cho DVDD | — | — | Ít linh kiện, tỏa nhiệt trong cảm biến |

### 3.5 Bật/tắt

| Cách | Nguyên lý | Ưu | Nhược |
|---|---|---|---|
| A. Công tắc gạt trên dây pin | Cắt cứng | Dòng tắt = 0 | Không đóng file được trước khi tắt → hỏng video |
| B. **Nút + MOSFET tự giữ (latch) do MCU giữ** | Nút cấp EN, MCU kéo chân HOLD | Đóng file trước khi tắt | Mạch tự thiết kế, phải tính dòng rò |
| C. IC điều khiển nút nguồn | LTC2954 (ADI), MAX16150 | Có debounce, ngắt cưỡng bức khi MCU treo | Thêm IC, kiểm hàng VN |
| D. Không tắt, chỉ ngủ sâu | Standby H7 | Đơn giản | Pin vẫn tụt (µA–mA), cần công tắc vận chuyển |

### 3.6 Đo pin

| Cách | Ví dụ | Sai số | Ghi chú |
|---|---|---|---|
| A. ADC + chia áp | (Phase 1 L14.6) | Lớn khi có tải | Rẻ, kết hợp làm dự phòng |
| B. **ModelGauge** | MAX17048 (ADI) | Tốt, không cần shunt | **Dự án** |
| C. Coulomb counter | BQ27441 (TI) | Tốt nhất | Cần shunt, phải "học" pin |
| D. Đọc từ bộ sạc qua I2C | BQ25895 có ADC | Trung bình | Chỉ khi chọn sạc C |

## 4. Lab

### L2.1 – Chọn IC và kiểm hàng (lõi)
Với mỗi khối, chọn 2 ứng viên, kiểm hàng CXT/VN, tải datasheet + EVM user guide. Bảng so sánh: thông số, giá, gói, có
hàng không, có layout tham chiếu không. Chọn 1, ghi lý do.

### L2.2 – Tính toán (lõi)
Viết `power_calc.py` (input: ngân sách Ch.01 + thông số IC) tính:
1. Buck-boost: cuộn cảm (L, dòng đỉnh, bão hoà), tụ ra (ripple), hiệu suất ở 3.0/3.7/4.2 V (đọc đồ thị datasheet).
2. Sạc: nhiệt độ tăng ở dòng sạc đã chọn; thời gian sạc đầy.
3. LDO camera: công suất tiêu tán, dropout.
4. Thời gian chạy pin ở chế độ quay (NF1) với biên 20%.

**Đạt:** mọi con số có công thức + trang datasheet.

### L2.3 – Mô phỏng (lõi)
1. **Buck-boost**: dùng mô hình chính hãng (TI PSpice-for-TI / WEBENCH). Mô phỏng khởi động, bước tải 50 → 500 mA, đổi
   chế độ buck ↔ boost. Đo sụt áp, thời gian hồi phục.
2. **KiCad ngspice**: mạch latch nút nguồn (B), bộ lọc ferrite + tụ trước LDO camera (đáp ứng tần số), chia áp đo pin.
3. So kết quả mô phỏng với yêu cầu: sụt áp khi thẻ SD ghi có xuống dưới ngưỡng BOR của MCU không?

### L2.4 – Vẽ schematic sheet `power` (lõi)
Theo mạch ứng dụng điển hình trong datasheet. Mỗi linh kiện có trường `Why` + `Source`. Điểm đo (test point) trên mọi
rail. Đặt **điện trở 0 Ω / jumper** để cắt từng rail khi bring-up (đo dòng riêng, cô lập lỗi).

### L2.5 – [Rộng] Thử trên breadboard trước
Mua module/EVM của IC sạc và buck-boost đã chọn (hoặc module giá rẻ dùng cùng IC). Cấp tải điện trở, đo hiệu suất,
nhiệt, ripple (nếu có scope). So với datasheet.

### L2.6 – [Rộng] Đọc CC để biết công suất nguồn
Chia áp CC → ADC: phân biệt nguồn Default/1.5 A/3 A. Ứng dụng: giới hạn dòng sạc theo nguồn.

## 5. Nâng cao
- **Ổn định vòng điều khiển** của nguồn xung: phase margin, bù tần số (liên hệ `Control_learning`).
- **PD sink** (đàm phán 9 V) bằng IC như STUSB4500 (ST): [DỰ ÁN KHÁC].
- **An toàn pin**: pin có mạch bảo vệ (PCM) không? Mạch bảo vệ thứ hai trên board? Chuẩn an toàn pin (IEC 62133) ở mức hiểu biết.
- **Đường hồi dòng lớn** của nguồn xung: vòng dòng "nóng" (hot loop) phải nhỏ (Ch.09).

## 6. Tự kiểm tra
1. Thiếu điện trở 5.1 kΩ trên một trong hai chân CC. Sạc A-to-C chạy, sạc C-to-C có chạy không? Cắm ngược đầu thì sao?
2. Không có power-path, pin cạn hoàn toàn, cắm USB. Máy có bật ngay được không? Vì sao?
3. Vì sao LDO 2.8 V có PSRR 70 dB ở 1 kHz vẫn có thể để lọt nhiễu 1.5 MHz của buck-boost?
4. Thẻ SD hút xung 200 mA trong 1 ms, tụ ra buck-boost 22 µF, vòng điều khiển phản ứng sau 50 µs. Ước lượng sụt áp.

## 7. Tài liệu
- USB Type-C Cable and Connector Specification (USB-IF), phần CC/Rd.
- Datasheet + EVM user guide của IC đã chọn (TI/ADI/Microchip).
- TI SNVA021 (layout nguồn xung, đã có trong `PCB_design_learning/references/`), ADI AN136.
- Datasheet pin LiPo (đường cong xả, dòng xả tối đa, NTC).
- Video: **Phil's Lab** `buck converter design`, `battery charger PCB`; `TI Precision Labs power`; `USB-C sink CC resistors`.

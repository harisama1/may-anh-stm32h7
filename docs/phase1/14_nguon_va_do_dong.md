# Ch.14 – Năng lượng: đo dòng, chế độ tiết kiệm, ước lượng pin (gate G2)

> **Vì sao cần cho máy ảnh:** Yêu cầu quay ≥ 2 giờ bằng pin. Phải đo dòng thật để chọn pin và mạch nguồn cho PCB.
>
> **Cần học trước:** Ch.03, Ch.05–08. · **Thời gian ước tính:** lõi 6 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** **Bảng dòng theo chế độ + ước lượng dung lượng pin (giao cho gate G2)**, đo điện áp pin bằng ADC.

## 1. Mục tiêu

- Đo dòng tiêu thụ của từng khối và từng chế độ máy ảnh **có phương pháp**, ra số cho gate G2.
- Hiểu chế độ năng lượng của H7 (Run/Sleep/Stop/Standby, domain D1/D2/D3, VOS) và tự đo hiệu quả của từng kỹ thuật tiết kiệm.
- Ước lượng thời lượng pin cho yêu cầu NF1 (≥ 2 h quay) và chọn dung lượng pin cho Phase 2.

## 2. Nguyên lý

### 2.1 Công suất trong CMOS
`P_dyn ≈ α·C·V²·f` (chuyển mạch) + `P_static` (rò). → Giảm **f** (DVFS) giảm tuyến tính; giảm **V** (VOS) giảm bình
phương; **tắt clock** ngoại vi không dùng (clock gating) bỏ phần α của nó.

### 2.2 Chế độ năng lượng của H7 (chi tiết: RM0433 chương PWR)
| Chế độ | CPU | Clock | RAM | Thức dậy | Ghi chú |
|---|---|---|---|---|---|
| Run | Chạy | Đủ | Giữ | — | VOS0…VOS3 |
| Sleep | Dừng (WFI) | Ngoại vi chạy | Giữ | Ngắt bất kỳ | Rẻ, dùng trong idle RTOS |
| Stop | Dừng | PLL/HSE tắt | Giữ | EXTI, RTC | Phải cấu hình lại clock khi thức |
| Standby | Tắt | Tắt | **Mất** (trừ backup) | Chân WKUP, RTC | Giống tắt máy, khởi động lại từ reset |

### 2.3 Đo dòng bằng shunt
`I = V_shunt / R_shunt`. INA226: ADC 16 bit đo điện áp shunt (LSB 2.5 µV) + điện áp bus, có averaging và
thời gian chuyển đổi chỉnh được.
- Shunt lớn → độ phân giải tốt nhưng **sụt áp** (burden voltage) làm thiết bị chạy sai khi dòng đỉnh cao.
- Dòng của máy ảnh **dao động nhanh** (đỉnh khi thẻ SD ghi, khi LCD/WiFi…): INA226 lấy mẫu chậm (ms) → thấy trung bình,
  **không thấy đỉnh**. Đỉnh quan trọng cho thiết kế nguồn Phase 2 → đo đỉnh bằng shunt + **oscilloscope** (nếu có) hoặc
  ước lượng từ datasheet thẻ SD/LCD.

### 2.4 Ước lượng pin
`t = C_eff / I_avg`, với `C_eff = C_danh_định × hệ số (nhiệt độ, tuổi, điện áp cắt, hiệu suất bộ chuyển đổi)`.
Phía pin: `I_pin = P_tải / (V_pin × η_buck-boost)`. Một pin 1S cung cấp 3.0–4.2 V, nên dùng **năng lượng (Wh)** chứ
không chỉ mAh.

## 3. Các cách tiết kiệm năng lượng (thử hết, đo hết)

| Cách | Áp dụng cho máy ảnh | Kỳ vọng |
|---|---|---|
| A. Clock gating ngoại vi không dùng | Tắt clock USB khi không cắm, DMA2D khi không vẽ | Nhỏ nhưng miễn phí |
| B. WFI trong idle (FreeRTOS idle hook / tickless) | Mọi lúc CPU rảnh | Trung bình |
| C. DVFS: 480 → 240 → 120 MHz | Preview không cần 480 MHz | Lớn ở lõi |
| D. VOS thấp hơn (đi kèm C) | Như C | Thêm |
| E. Tắt cảm biến (PWDN) khi không preview | Menu, playback, USB | Lớn (cảm biến ~100+ mA [ASSUME]) |
| F. Đèn nền LCD PWM / tắt LCD | Khi quay lâu, tự tắt màn sau N s | Rất lớn (đèn nền thường là tải lớn nhất) |
| G. Stop mode khi chờ, thức bằng nút | "Tắt máy mềm" | Gần như hết |
| H. Standby + nút WKUP | Tắt máy thật | µA |
| I. Gom ghi SD theo khối lớn | Ít chu kỳ busy hơn | Nhỏ–trung bình |

## 4. Lab

### L14.1 – Dựng hệ đo (lõi)
1. INA226 nối tiếp trên đường 5 V USB **hoặc** 3V3 cấp cho board (tuỳ board có điểm cắt không). Ghi rõ đo ở đâu: đo ở
   5 V gồm cả hao phí LDO của board.
2. Chọn shunt: tính dải dòng (tới ~500 mA [ASSUME]) và burden voltage tối đa chấp nhận được (< 50 mV).
3. Đọc INA226 bằng **một MCU/board khác** hoặc bằng chính board (lưu ý: đo chính mình làm thay đổi dòng). Log CSV kèm
   thời gian + tên chế độ (gửi sự kiện đổi chế độ qua UART để căn thời gian).
4. Hiệu chuẩn: tải điện trở biết trước (ví dụ 33 Ω trên 3.3 V = 100 mA), so với đồng hồ vạn năng.

**Đạt:** sai số < 2% trên tải chuẩn.

### L14.2 – Bảng dòng theo khối và chế độ (lõi, **gate G2**)
Đo trung bình 30 s mỗi trạng thái:

| Trạng thái | MCU clock | Camera | LCD + đèn nền | SD | USB | I (mA) @ V |
|---|---|---|---|---|---|---|
| Chờ, màn tắt | | PWDN | tắt | idle | — | |
| Preview | | QVGA 30 fps | bật 100% | idle | — | |
| Preview, đèn nền 30% | | | | | | |
| Đang quay 720p (board dev: VGA) | | | | ghi | — | |
| Chụp ảnh (đỉnh) | | | | | | |
| USB MSC | | tắt | | đọc | bật | |
| Stop mode | | tắt | tắt | — | — | |

Tách dòng từng khối bằng cách bật/tắt riêng (phép trừ).

### L14.3 – Thử 9 cách tiết kiệm (lõi: C, E, F; rộng: tất cả)
Bảng: cách | trạng thái áp dụng | I trước | I sau | ảnh hưởng (fps, độ trễ thức dậy…).
Đo thêm **thời gian thức dậy** từ Stop (EXTI nút → frame preview đầu tiên).

### L14.4 – Ước lượng pin cho Phase 2 (lõi)
1. Từ L14.2, tính công suất chế độ quay (W) trên **thiết kế PCB dự kiến** (bỏ phần board dev không có trên PCB như LED
   nguồn, LDO tuyến tính của board).
2. Giả định η buck-boost (tra datasheet IC dự kiến, ví dụ 85–90%) + hệ số an toàn 0.8.
3. Ra dung lượng pin cần cho **≥ 2 h quay**. Ghi rõ mọi giả định.

**Đạt:** con số mAh có công thức, giả định và nguồn, giao cho Phase 2 tại G2.

### L14.5 – [Nâng cao] Đo đỉnh dòng
Shunt 0.1–0.5 Ω + scope (hoặc ADC nhanh của chính STM32 ở MSPS) quan sát đỉnh khi thẻ SD ghi, khi bật camera. Số này
quyết định tụ bulk và giới hạn dòng IC nguồn ở Phase 2.

### L14.6 – ADC: đo điện áp pin và nhiệt độ chip (lõi)
**Nguyên lý ngắn:**
- ADC biến điện áp thành số. H750 có ADC1, ADC2, ADC3 đều 16 bit [CHƯA KIỂM: datasheet H750]. ADC so điện áp vào với
  **VREF+**. Kết quả = V_in / VREF × (2ⁿ − 1).
- **VREF không chính xác tuyệt đối.** Chip có điện áp chuẩn nội **VREFINT** và hệ số hiệu chuẩn ghi sẵn ở nhà máy
  (địa chỉ ô nhớ chứa hệ số ghi trong datasheet). Đo VREFINT để suy ra VREF thật → kết quả chính xác hơn.
- Pin LiPo 4.2 V lớn hơn VREF 3.3 V, nên phải **chia áp** bằng 2 điện trở. Điện trở lớn (ví dụ 2 × 1 MΩ) thì dòng rò
  ít, tốt cho pin, nhưng ADC lấy mẫu sai vì tụ lấy mẫu bên trong không kịp nạp → cần **tụ 100 nF** ở chân ADC hoặc
  **thời gian lấy mẫu dài**. Đây là bài học thiết kế cho Phase 2.
- Chip có **cảm biến nhiệt độ nội**, hiệu chuẩn bằng 2 điểm ghi sẵn ở nhà máy (nhiệt độ của hai điểm ghi trong datasheet).

| Cách đọc ADC | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Polling 1 kênh | Bắt đầu chuyển đổi, chờ cờ EOC | Đơn giản | Chặn CPU | Đọc thỉnh thoảng |
| B. Ngắt | Ngắt khi xong | Không chặn | Ngắt mỗi mẫu | Ít kênh |
| C. **Scan nhiều kênh + DMA vòng** | Tự đọc lần lượt pin/VREFINT/nhiệt độ, DMA ghi vào mảng | CPU không làm gì | Cấu hình phức tạp hơn | **Dự án** |
| D. Oversampling phần cứng | ADC tự cộng N mẫu rồi dịch | Giảm nhiễu, tăng độ phân giải hiệu dụng | Chậm hơn | Đo pin cần ổn định |
| E. Kích bằng timer | Timer kích ADC đều đặn | Lấy mẫu đều (cần cho xử lý tín hiệu) | — | [DỰ ÁN KHÁC] đo âm thanh, rung |
| F. Analog watchdog | ADC tự báo khi giá trị vượt ngưỡng | Báo pin yếu không cần CPU kiểm | — | Cảnh báo pin yếu |

Các bước:
1. Mạch chia áp trên breadboard cho pin LiPo (hoặc nguồn bàn chỉnh được). Tính tỉ lệ và sai số do dung sai điện trở 1%.
2. Đọc bằng A, rồi C (pin + VREFINT + nhiệt độ). Hiệu chuẩn bằng VREFINT.
3. So với đồng hồ vạn năng ở 3.0 / 3.7 / 4.2 V. Bảng sai số.
4. Thêm D (oversampling) và đo độ nhiễu (độ lệch chuẩn của 1000 mẫu) trước/sau.
5. Đo nhiệt độ chip trong lúc quay video 30 phút (vẽ đồ thị).
6. Dùng F đặt ngưỡng pin yếu → sự kiện `BAT_LOW` gửi vào statechart (Ch.09).

**Đạt:** sai số điện áp pin < 1% sau hiệu chuẩn; có đồ thị nhiệt độ; sự kiện pin yếu hoạt động.

## 5. Nâng cao
- **Fuel gauge**: đo theo điện áp (rẻ, sai khi có tải), đếm coulomb, hay mô hình kết hợp (ModelGauge kiểu MAX17048).
  Chọn ở Phase 2; đọc datasheet của hãng.
- **Đường cong xả LiPo** và hiện tượng điện áp sụt khi dòng đỉnh → brown-out (BOR, Ch.15).
- **Nhiệt**: 480 MHz + camera trong hộp kín. Đo nhiệt độ chip bằng cảm biến nội (ADC) theo thời gian quay.
- **Ước lượng năng lượng trong RTOS**: Tracealyzer/tự viết log thời gian ở từng trạng thái.

## 6. Tự kiểm tra
1. Bạn đo ở đầu 5 V USB và thấy 180 mA. Board dùng LDO 5 V→3.3 V. Dòng thực của mạch 3.3 V là bao nhiêu? Công suất phí trong LDO?
2. Giảm SYSCLK một nửa nhưng dòng chỉ giảm 15%. Phần còn lại tiêu thụ ở đâu?
3. INA226 averaging 1024 mẫu × 1.1 ms. Một xung dòng 300 mA dài 5 ms mỗi giây hiện ra thế nào trong log?
4. Vì sao không nên chỉ dùng mAh để so sánh pin khi có bộ buck-boost?

## 7. Tài liệu
- RM0433 PWR, RCC (clock gating). DS STM32H750: bảng dòng tiêu thụ theo chế độ (để so với đo).
- INA226 datasheet (TI). AN về chế độ năng lượng thấp H7 [tìm số AN].
- Datasheet OV5640 (dòng active/standby), ILI9341 (sleep), SD spec (dòng tối đa theo class).
- Video: `measuring current consumption microcontroller shunt`, `STM32H7 OLT PWR low power`, `Dave Jones uCurrent` (EEVblog: hiểu burden voltage).

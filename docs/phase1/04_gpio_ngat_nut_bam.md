# Ch.04 – GPIO, ngắt, timer và nút bấm

> **Vì sao cần cho máy ảnh:** Nút chụp phải phản hồi đúng một lần mỗi lần bấm. Chương này cũng dạy ngắt (interrupt), nền tảng của mọi chương sau.
>
> **Cần học trước:** Ch.03. · **Thời gian ước tính:** lõi 5 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Module nút bấm có sự kiện nhấn/giữ/nhấn đúp, có unit test, bảng đo độ dội của nút thật.

## 1. Mục tiêu

- Hiểu cấu trúc mạch bên trong một chân GPIO và ảnh hưởng của từng thanh ghi (MODER, OTYPER, OSPEEDR, PUPDR, AFR, BSRR).
- Nắm NVIC: priority, preemption, sub-priority, tail-chaining, độ trễ ngắt. Đo được độ trễ ngắt thật.
- Đo đặc tính dội (bounce) của nút thật, cài đặt **7 cách chống dội**, so sánh có số.
- Tầng sự kiện nút: nhấn, nhả, giữ lâu, nhấn đúp, lặp, kèm máy trạng thái cho nút chụp (nửa nhấn/nhấn hết).

## 2. Nguyên lý

### 2.1 Bên trong một chân GPIO
- **Output**: push-pull (2 transistor) hoặc open-drain (chỉ kéo xuống, dùng cho I2C). **OSPEEDR** chỉnh tốc độ sườn (slew).
  Sườn nhanh → tín hiệu sắc nhưng gây **EMI và ringing**. Chọn tốc độ thấp nhất mà vẫn đủ (bài học cho Phase 2).
- **Input**: qua Schmitt trigger (có trễ – hysteresis) → thanh ghi IDR, đồng bộ với clock AHB, nên có độ trễ 2 chu kỳ.
- **Pull-up/down nội**: khoảng 30–50 kΩ (bảng I/O static characteristics của datasheet). Pull yếu → nhạy nhiễu với dây dài.
- **BSRR**: ghi 1 vào bit set hoặc reset. Một lệnh ghi duy nhất nên atomic, an toàn với ngắt.

### 2.2 EXTI và NVIC
- EXTI line 0–15 ứng với số chân (PA0, PB0, … cùng dùng line 0, chỉ chọn được 1 port qua SYSCFG_EXTICR).
  **⚑ Bẫy**: hai nút ở PA3 và PC3 không dùng EXTI được cùng lúc.
- NVIC: số priority càng **nhỏ** càng ưu tiên. STM32H7 dùng 4 bit priority (16 mức). Priority grouping chia thành
  preempt/sub.
- **Độ trễ ngắt** của M7: khoảng 12 chu kỳ trong điều kiện lý tưởng, cộng thêm đợi bus/flash wait/lazy FPU stacking.
  Bạn sẽ đo.

### 2.3 Dội phím (bounce)
Tiếp điểm cơ học nảy nhiều lần trong vài trăm µs tới vài ms khi chuyển trạng thái. MCU đọc mỗi cạnh là một lần nhấn,
nên một lần bấm thành "5 lần chụp". Nghiên cứu đo đạc kinh điển: Jack Ganssle, *A Guide to Debouncing* (có số đo
nhiều loại công tắc; đây là nguồn cá nhân nhưng **có dữ liệu đo công bố**, dùng để hiểu). Con số của **nút bạn mua**
phải tự đo (L4.1).

## 3. Các cách chống dội

| Cách | Nguyên lý | Ưu | Nhược | Khi nào dùng |
|---|---|---|---|---|
| A. Delay chặn sau cạnh | Thấy cạnh → `HAL_Delay(20)` → đọc lại | Đơn giản nhất | Chặn CPU; trong ISR thì thảm hoạ | Không bao giờ trong sản phẩm. Học để thấy lỗi |
| B. EXTI + khoá thời gian (lockout) | Ngắt cạnh → ghi nhận → bỏ qua cạnh trong N ms (so với tick) | Phản hồi tức thì | Nhiễu ngắn cũng bị tính là nhấn; ngắt dồn dập khi dội | Khi cần đánh thức từ sleep |
| C. Lấy mẫu định kỳ + bộ đếm (integrator) | Mỗi 1 ms đọc chân; giống trạng thái mới thì đếm++, đủ N thì chấp nhận | Miễn nhiễu tốt, CPU rất ít | Trễ N ms | **Dự án** |
| D. Shift register (Ganssle) | `state = (state << 1) \| pin`; chấp nhận khi `state == 0xF000`-kiểu mẫu | Gọn, phát hiện cạnh sạch | Như C | Nhiều nút, code ngắn |
| E. Vertical counter | Bộ đếm 2 bit cho 8/16/32 nút bằng phép bit song song | Chống dội 32 nút trong vài lệnh | Khó đọc | [DỰ ÁN KHÁC] bàn phím ma trận |
| F. Phần cứng RC + Schmitt | R-C lọc, cổng Schmitt (74HC14 chân DIP) phục hồi sườn | Không tốn phần mềm, sạch cho EXTI | Tốn linh kiện, τ phải tính | Nút wake-up, nút reset (Phase 2) |
| G. Timer input filter | Chân vào kênh TIM với bộ lọc số ICxF (N mẫu liên tiếp) | Phần cứng lọc, không tốn CPU | Chỉ chân có kênh timer; lọc chỉ vài µs (không đủ ms) | Lọc nhiễu tần cao, encoder |

**Chọn:** C hoặc D chạy trong tick 1 ms (timer hoặc task), cộng **F** cho nút nguồn/wake ở Phase 2. Dùng B để
**đánh thức** từ Stop mode (Ch.14) rồi chuyển sang C.

### Tầng sự kiện
Sau khi có trạng thái sạch, một máy trạng thái mỗi nút sinh sự kiện:

![Máy trạng thái sinh sự kiện nút](../img/p1-su-kien-nut.drawio.png)

Nút chụp của máy ảnh có 2 nấc: **S1 (nửa nhấn: khoá AE/AF)**, **S2 (nhấn hết: chụp)**. Mô phỏng bằng 2 nút hoặc
"giữ = S1, nhả nhanh = S2".

## 4. Lab

### L4.1 – Đo dội phím (lõi)
1. Nối nút 6×6 với pull-up nội. Logic analyzer ở 24 MS/s, trigger cạnh xuống.
2. Bấm 50 lần, nhả 50 lần (bấm nhanh, chậm, bấm nghiêng).
3. Ghi thời gian dội dài nhất và số cạnh nhiều nhất cho cả nhấn và nhả.

**Đạt:** CSV 100 dòng + histogram (script Python). Chọn N cho cách C dựa trên **max đo được × hệ số an toàn**, ghi lý do.

### L4.2 – Đo độ trễ ngắt
1. Timer xuất PWM ra một chân, nối vòng sang chân EXTI. Trong ISR set chân debug khác.
2. Đo khoảng cạnh PWM → cạnh chân debug.
3. Đổi: ISR trong flash vs ITCM; cache on/off; có/không dùng FPU trong ISR; HAL callback vs handler trực tiếp.

**Bảng:** độ trễ (ns) cho mỗi cấu hình. **Câu hỏi:** vì sao `HAL_GPIO_EXTI_Callback` chậm hơn handler trực tiếp bao nhiêu chu kỳ, và tiền đó đi đâu?

### L4.3 – Bảy cách chống dội (lõi: C; rộng: tất cả)
Cài lần lượt A → G (F cần RC + 74HC14 DIP cắm trên breadboard, đây là cổng đảo nên logic nút bị đảo; tính τ = RC so với thời gian dội đo ở L4.1).
Dùng **một bộ test chung**: script đếm số sự kiện CLICK sau 100 lần bấm thật.

**Bảng:** cách | số click sai /100 | CPU (% hoặc chu kỳ/ms) | độ trễ phản hồi | RAM/flash.
**Đạt:** cách C/D đạt 100/100.

### L4.4 – Máy trạng thái sự kiện
Cài sơ đồ §3 cho 5 nút, viết **unit test trên PC** (đọc trước mục L15.4 ở Ch.15 để biết cách dựng khung Unity, chỉ mất khoảng 1 h) cấp chuỗi trạng thái giả theo thời gian → kiểm tra sự kiện ra.
**Đạt:** test bao các trường hợp: click, double, long, repeat, nhả đúng ngưỡng.

### L4.5 – Timer cơ bản
Dùng TIM: tạo tick 1 ms (update interrupt), PWM đèn nền LCD (Ch.07), input capture đo tần số XCLK/PCLK (Ch.05).
Tính PSC/ARR tay cho từng việc. **Câu hỏi:** đọc RM0433 phần RCC: khi prescaler APB1 khác 1, clock vào timer bằng mấy lần clock APB1? Bit `TIMPRE` đổi điều gì?

## 5. Nâng cao
- **Wake-up** từ Stop bằng EXTI, đo thời gian thức dậy (Ch.14).
- **Nút qua ADC** (nhiều nút trên một chân bằng thang điện trở): [DỰ ÁN KHÁC] tiết kiệm chân.
- **Rotary encoder** bằng timer encoder mode: [DỰ ÁN KHÁC] menu cuộn.
- **ESD trên nút**: nút là cổng tĩnh điện đi vào. Phase 2 cần TVS/điện trở nối tiếp. Đọc AN về ESD của ST.

## 6. Tự kiểm tra
1. Pull-up nội 40 kΩ, dây nút dài 20 cm cạnh dây XCLK 24 MHz. Điều gì có thể xảy ra với cách B? Còn cách C?
2. Với cách D (shift register 16 bit, mẫu 1 ms), độ trễ nhỏ nhất từ lúc ngừng dội tới lúc chấp nhận là bao nhiêu?
3. Bạn đặt ISR EXTI priority 0 và ISR DCMI priority 5. Bấm nút dội 30 cạnh đúng lúc frame kết thúc. Chuyện gì xảy ra với DCMI?
4. Vì sao đọc chân trong ISR EXTI ngay lập tức có thể thấy mức **ngược** với cạnh vừa kích hoạt ngắt?

## 7. Tài liệu
- RM0433: GPIO, EXTI, NVIC (PM0253), TIM general-purpose.
- DS STM32H750: I/O static/dynamic characteristics (pull-up, slew).
- Video: Samek các bài *interrupts* + *state machines*; `Ganssle debouncing` (bài viết).

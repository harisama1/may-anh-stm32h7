# S3. GPIO và thời gian

Nửa đầu của B0: LED nháy đúng 2 Hz, và chứng minh được bằng phép đo.

## S3.1 Sáng LED bằng C

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link | **Bài làm để ở:** `phase1_module/tu_hoc/S3/1-led-bang-c/`

**1. Đọc trước (khoảng 20 phút).** File `stm32h750xx.h` trong repo GitHub STMicroelectronics/cmsis-device-h7: tìm `GPIO_TypeDef`, `GPIOA_BASE`, `RCC_TypeDef`. RM0433 §11.4.11, tr. 547–548. RM0433 tr. 372, đoạn *Clock enabling delays*

**Nghĩ trong lúc đọc:** Vì sao các trường trong `GPIO_TypeDef` phải đứng đúng thứ tự offset của tài liệu?

**2. Bài thực hành (khoảng 15 phút).** Viết lại script S1.5 thành C, dùng header của ST. Chỉ sửa đúng 2 bit của chân LED trong MODER.

**3. Bài cơ chế (khoảng 25 phút).** Ngay sau lệnh bật clock, vì sao nhiều code mẫu đọc lại thanh ghi RCC? Trả lời từ tr. 372, rồi tìm lệnh đọc đó trong mã hợp ngữ của bạn.

**Xong khi.** LED sáng sau khi cấp điện, không cần ST-Link. Giải thích được lần đọc lại.

## S3.2 SysTick: đếm mili giây

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link | **Bài làm để ở:** `phase1_module/tu_hoc/S3/2-systick/`

**1. Đọc trước (khoảng 20 phút).** CMSIS-Core, *SysTick Timer* (arm-software.github.io/CMSIS_6/latest/Core/group__SysTick__gr.html). Hàm `SysTick_Config` trong `core_cm7.h`. RM0433 Bảng 147, tr. 753 (vị trí của SysTick)

**Nghĩ trong lúc đọc:** Bộ đếm SysTick rộng bao nhiêu bit, và điều đó giới hạn cái gì?

**2. Bài thực hành (khoảng 15 phút).** Tạo ngắt mỗi 1 ms từ clock mặc định 64 MHz. Viết hàm chờ theo mili giây và cho LED nháy 2 Hz.

**3. Bài cơ chế (khoảng 25 phút).** Tính khoảng thời gian dài nhất giữa hai ngắt SysTick ở 64 MHz. Dự đoán `SysTick_Config` trả về gì nếu bạn xin 1 giây, rồi thử.

**Xong khi.** LED nháy 20 lần trong 10 giây. Phép tính giới hạn khớp với kết quả thử.

## S3.3 BSRR và lỗi tranh chấp

**Thời gian:** khoảng 1 giờ | **Cần:** Board, ST-Link | **Bài làm để ở:** `phase1_module/tu_hoc/S3/3-bsrr/`

**1. Đọc trước (khoảng 20 phút).** RM0433 §11.3.4–11.3.5, tr. 535. §11.4.6 ODR và §11.4.7 BSRR, tr. 543–544

**Nghĩ trong lúc đọc:** Câu lệnh `ODR |= x` gồm mấy thao tác trên bus?

**2. Bài thực hành (khoảng 15 phút).** Viết hàm bật, tắt LED bằng BSRR.

**3. Bài cơ chế (khoảng 25 phút).** Vòng lặp chính đảo liên tục một bit ODR của chân **không dùng** cùng cổng (để nguyên chế độ mặc định), còn ngắt SysTick đảo LED. Dự đoán LED có nháy đều không khi cả hai dùng `ODR ^=`. Thử, rồi đổi sang BSRR.

**Xong khi.** Đếm được số lần cập nhật bị mất với ODR (hoặc giải thích vì sao lần chạy của bạn không mất), và bằng 0 với BSRR.

## S3.4 Đo bằng logic analyzer

**Thời gian:** khoảng 1 giờ | **Cần:** Board, logic analyzer | **Bài làm để ở:** `phase1_module/tu_hoc/S3/4-logic-analyzer/`

**1. Đọc trước (khoảng 20 phút).** Trang PulseView trên wiki sigrok (sigrok.org/wiki/PulseView), phần hướng dẫn sử dụng. DS12556 bảng *HSI oscillator characteristics*: tr. 118 nếu chip revision Y, tr. 222 nếu revision V

**Nghĩ trong lúc đọc:** Tốc độ lấy mẫu phải lớn hơn tần số tín hiệu bao nhiêu thì đo độ rộng xung mới tin được?

**2. Bài thực hành (khoảng 15 phút).** Nối chung GND, đo chân LED, đọc chu kỳ bằng con trỏ của PulseView.

**3. Bài cơ chế (khoảng 25 phút).** Thay SysTick bằng vòng lặp đếm suông. Dự đoán chu kỳ thay đổi thế nào giữa `-O0` và `-O2`, rồi đo cả hai.

**Xong khi.** Ảnh chụp ba phép đo: SysTick, vòng lặp `-O0`, vòng lặp `-O2`, có nhận xét.

## S3.5 Tổng kết: hai nhịp độc lập

**Thời gian:** khoảng 1 giờ | **Cần:** như các mục trước trong phần này | **Bài làm để ở:** `phase1_module/tu_hoc/S3/5-tong-ket/`

**Đề bài.** LED nháy 2 Hz, đồng thời một chân trống khác (đã kiểm là không nối vào đâu) đổi mức mỗi 7 ms. Không dùng hàm chờ chặn chương trình.

**Xong khi.** Logic analyzer đo được 500 ms và 14 ms cho một chu kỳ đầy đủ, sai không quá 2 %. Đổi nhịp này không ảnh hưởng nhịp kia.

Trước khi làm, viết thiết kế ngắn vào `notes.md`.

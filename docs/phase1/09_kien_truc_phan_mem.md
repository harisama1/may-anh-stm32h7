# Ch.09 – Kiến trúc phần mềm: từ superloop đến active object và RTOS

> **Vì sao cần cho máy ảnh:** Máy ảnh làm nhiều việc cùng lúc (nhận frame, ghi thẻ, vẽ màn hình, đọc nút). Kiến trúc phần mềm quyết định nó có mượt và không treo hay không.
>
> **Cần học trước:** Ch.04, Ch.08 (biết độ trễ ghi thẻ). · **Thời gian ước tính:** lõi 8 h · rộng thêm 15 h
>
> **Kết quả bàn giao:** Bảng so sánh 4 kiến trúc có số đo, statechart máy ảnh, buffer pool không copy dữ liệu.

## 1. Mục tiêu

- Viết cùng **một ứng dụng mẫu** (camera giả lập: capture → xử lý → lưu → hiển thị + nút) theo **6 kiến trúc**, đo
  độ trễ, jitter, CPU load, RAM, độ dễ sửa.
- Hiểu sâu FreeRTOS: scheduler, context switch, priority, queue, semaphore/mutex, priority inversion, ISR-safe API,
  stack sizing, tickless idle.
- Thiết kế luồng dữ liệu zero-copy: buffer pool, ring buffer lock-free, backpressure, chính sách drop.
- Mô hình hoá máy ảnh bằng **statechart** (máy trạng thái phân cấp) và cài đặt.

## 2. Nguyên lý

### 2.1 Những gì một máy ảnh phải làm "cùng lúc"
| Công việc | Hạn chót | Loại |
|---|---|---|
| Nhận frame từ DCMI (ngắt FRAME) | Trước frame sau (~33 ms), xử lý ISR < vài µs | Hard real-time |
| Ghi SD | Mềm, nhưng buffer phải kịp xả | Throughput |
| Cập nhật viewfinder | ~30 fps, trễ được | Soft |
| Đọc nút | Phản hồi < 50–100 ms | Soft |
| USB | Theo host, ngắt nhanh | Dịch vụ |
| Theo dõi pin | Vài giây | Nền |

### 2.2 Khái niệm cốt lõi
- **Concurrency vs parallelism**: M7 một lõi → "đồng thời" là luân phiên.
- **Preemptive vs cooperative**: có/không cắt ngang task đang chạy.
- **Shared resource** và **race condition**: hai luồng cùng sửa một biến/ngoại vi.
- **Critical section**: tắt ngắt (`__disable_irq`), BASEPRI (chỉ chặn ngắt priority thấp), mutex.
- **Priority inversion**: task thấp giữ mutex, task cao chờ, task trung bình chiếm CPU. Giải bằng
  **priority inheritance** (mutex FreeRTOS có, binary semaphore thì không).
- **Rate Monotonic Analysis (RMA)**: kiểm tra tập task tuần hoàn có lập lịch được không, U ≤ n(2^(1/n) − 1).

### 2.3 Active object (Samek)
Mỗi "đối tượng hoạt động" = **một hàng đợi sự kiện riêng + một máy trạng thái + một luồng** (hoặc chia sẻ luồng).
Không chia sẻ biến, chỉ gửi sự kiện → hầu như không cần mutex. Đây là kiến trúc của QP framework, và phù hợp với
máy ảnh: `Camera`, `Storage`, `Display`, `UI`, `Power`, `USB` mỗi cái một active object.

### 2.4 Statechart máy ảnh (gợi ý, bạn tự hoàn thiện)

![Statechart cấp ngoài: các chế độ của máy ảnh](../img/p1-statechart-tong.drawio.png)

![Statechart bên trong trạng thái Shooting (khung gợi ý, bạn tự hoàn thiện)](../img/p1-statechart-shooting.drawio.png)

## 3. Các kiến trúc

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Superloop polling | `while(1){ poll_a(); poll_b(); }` | Dễ hiểu, không có race | Độ trễ = cả vòng lặp; một hàm chậm (ghi SD 250 ms) chặn tất cả | Thiết bị rất đơn giản |
| B. Foreground/background (ISR + cờ) | ISR đặt cờ/đẩy dữ liệu; vòng lặp xử lý | Phản hồi ngắt nhanh | Vẫn bị chặn bởi việc dài; cờ chia sẻ dễ race | Phổ biến nhất trong MCU nhỏ |
| C. Time-triggered cooperative scheduler | Bảng task chạy theo chu kỳ cố định; mỗi task phải ngắn | Dự đoán được, dễ phân tích (ngành ô tô/an toàn) | Task dài phải chia nhỏ (state machine) | [DỰ ÁN KHÁC] hệ an toàn |
| D. Event-driven + active objects (tự viết hoặc QP/C) | Hàng đợi sự kiện + HSM, run-to-completion | Ít race, kiến trúc rõ, kiểm thử dễ | Phải nghĩ theo sự kiện; việc chặn (ghi SD) phải bất đồng bộ | **Lớp ứng dụng** |
| E. **FreeRTOS** tasks + queue | Preemptive priority | Việc chặn (SD, USB) để trong task riêng, dễ ghép thư viện | Race, deadlock, inversion, tốn stack | **Nền hệ thống** |
| F. [DỰ ÁN KHÁC] Eclipse ThreadX (gói X-CUBE-AZRTOS của ST) / Zephyr | RTOS khác, có FileX/USBX/NetX | Hệ sinh thái ST tích hợp sẵn FileX, USBX | Học thêm API | Dự án dùng middleware ST mới |

**Chọn cho dự án: E + D.** FreeRTOS làm nền (mỗi active object là một task với queue riêng), logic từng khối là máy
trạng thái, giao tiếp bằng **sự kiện**, không chia sẻ biến. Lý do: ghi SD/USB là việc chặn và dài, cần preemption;
active object giữ cho hệ thống không biến thành rừng mutex.

### 3.1 Luồng dữ liệu frame

| Cách | Nguyên lý | Ưu | Nhược |
|---|---|---|---|
| A. Copy frame qua queue | `xQueueSend(frame)` copy dữ liệu | Đơn giản | Copy 100 KB mỗi frame → lãng phí |
| B. **Buffer pool + con trỏ** | Pool N buffer cố định; queue truyền **con trỏ**; ai dùng xong trả lại pool | Zero-copy, bộ nhớ biết trước | Phải quản lý quyền sở hữu |
| C. Ring buffer SPSC lock-free | Một producer (ISR), một consumer (task); chỉ cần barrier | Nhanh nhất, không khoá | Chỉ đúng với 1–1; phải hiểu memory ordering |
| D. Stream buffer/message buffer FreeRTOS | Có sẵn | Ít code | Copy dữ liệu |
| E. Reference counting | Buffer có `refcnt` khi cùng gửi tới Display và Storage | Một frame, nhiều người dùng | Phức tạp hơn |

**Chính sách khi đầy (backpressure):** drop frame mới, drop frame cũ, hay chặn producer? Với camera: **drop và đếm**,
không bao giờ chặn ISR.

## 4. Lab

### L9.1 – Ứng dụng mẫu theo A, B, D, E (lõi: B, E)
Ứng dụng giả lập (chưa cần camera thật): timer 30 Hz giả "frame tới" (ISR), xử lý 5 ms CPU, "ghi SD" có độ trễ lấy
ngẫu nhiên từ **histogram thật ở L8.3**, nút bấm phải phản hồi.
1. Cài lần lượt A, B, D (active object tự viết, không RTOS: một vòng lặp phân phối sự kiện), E (FreeRTOS).
2. Đo: độ trễ nút (GPIO), số frame drop, jitter xử lý frame, CPU idle %, RAM/flash.

**Bảng 4 kiến trúc × 5 chỉ số.** **Đạt:** kết luận bằng số, không bằng cảm giác.

### L9.2 – FreeRTOS từ bên trong
1. Đặt breakpoint ở `PendSV_Handler`, theo dõi context switch: thanh ghi nào được lưu, ở đâu.
2. Đo thời gian context switch (GPIO toggle task A → task B).
3. Bật `configCHECK_FOR_STACK_OVERFLOW = 2`, cố tình tràn stack một task.
4. `uxTaskGetStackHighWaterMark` cho mọi task, chỉnh stack size có biên 25%.
5. Bật run-time stats (dùng DWT hoặc timer) → % CPU mỗi task.

### L9.3 – Priority inversion có chủ đích
Tạo 3 task L/M/H; L giữ **binary semaphore** dùng như khoá, H chờ, M chạy dài. Đo thời gian H bị chặn. Đổi sang
**mutex** (có priority inheritance), đo lại. Vẽ timeline bằng GPIO trên analyzer.

### L9.4 – Buffer pool zero-copy (lõi)
Cài cách B cho frame: pool 4 buffer; ISR DCMI lấy buffer trống → DMA → đẩy con trỏ vào queue Storage và Display
(refcount, cách E). Kiểm tra không rò buffer sau 1 giờ (đếm buffer trống định kỳ).

### L9.5 – Ring buffer SPSC lock-free
Tự viết ring buffer cho log/byte stream. Lý luận tại sao cần `__DMB()` giữa ghi dữ liệu và cập nhật `head`. Test stress:
ISR 100 kHz ghi, task đọc, kiểm tra không mất/không lặp byte trong 10⁸ byte.

### L9.6 – Statechart máy ảnh
1. Vẽ statechart đầy đủ (draw.io hoặc PlantUML) với mọi sự kiện: S1, S2, REC, MODE, UP, DOWN, SD_INSERT, SD_REMOVE,
   USB_CONNECT, BAT_LOW, ERROR.
2. Cài bằng switch-case lồng nhau, rồi bằng **bảng trạng thái**, rồi bằng **HSM kiểu QP** (hàm trạng thái trả về
   handled/super). So độ dài code và cảm giác khi thêm trạng thái mới.
3. Unit test trên PC (Ch.15): chuỗi sự kiện → trạng thái mong đợi.

### L9.7 – [DỰ ÁN KHÁC] Time-triggered scheduler
Cài scheduler bảng (Pont): task 1 ms nút, 10 ms UI, 100 ms pin. Tính WCET từng task, chứng minh không vượt slot.

### L9.8 – [DỰ ÁN KHÁC] ThreadX
Port ứng dụng mẫu sang ThreadX (X-CUBE-AZRTOS-H7). So API, kích thước, công cụ (TraceX).

## 5. Nâng cao
- **Tracing**: Percepio Tracealyzer (có bản miễn phí giới hạn), SEGGER SystemView với ST-Link (cần chuyển firmware
  J-Link OB hoặc RTT qua OpenOCD; kiểm với debugger bạn có), hoặc trace tự viết ghi sự kiện vào RAM rồi vẽ ở PC.
- **Tickless idle** và ảnh hưởng tới pin (Ch.14).
- **Watchdog theo task**: mỗi task "điểm danh", task giám sát mới feed IWDG (Ch.15).
- **Static allocation** (`xTaskCreateStatic`, không heap) cho sản phẩm thật.
- **Rate Monotonic Analysis** cho tập task của máy ảnh.

## 6. Tự kiểm tra
1. Superloop: hàm `sd_write()` mất tối đa 250 ms. Nút được đọc trong cùng vòng lặp. Độ trễ nút tệ nhất là bao nhiêu? Người dùng có nhận ra không?
2. ISR DCMI gọi `xQueueSend` (không phải `...FromISR`). Chuyện gì có thể xảy ra?
3. Vì sao ISR có priority **cao hơn** `configMAX_SYSCALL_INTERRUPT_PRIORITY` **không được** gọi API FreeRTOS, kể cả bản FromISR?
4. Active object `Storage` đang ghi SD (chặn 200 ms) thì nhận sự kiện `STOP_RECORDING`. Sự kiện được xử lý khi nào? Có mất không?
5. Buffer pool có 3 buffer: Display giữ 1, Storage giữ 2 (thẻ đang busy). Frame mới tới. Theo chính sách của bạn, chuyện gì xảy ra?

## 7. Tài liệu
- FreeRTOS: *Mastering the FreeRTOS Real Time Kernel* + *Reference Manual* (freertos.org, của tác giả kernel).
- Arm: PM0253 phần PendSV/SVC/BASEPRI.
- Miro Samek: *Practical UML Statecharts in C/C++* (sách) + tài liệu QP (Quantum Leaps).
- Michael J. Pont: *Patterns for Time-Triggered Embedded Systems* (sách, có bản PDF miễn phí từ tác giả).
- Video: **Samek *Modern Embedded Systems Programming*** các bài RTOS, active objects, state machines (xem trọn);
  DigiKey *Introduction to RTOS* (đã xem).

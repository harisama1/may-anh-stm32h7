# Ch.15 – Độ tin cậy và kiểm thử: watchdog, xử lý lỗi, test trên PC, HIL, CI

> **Vì sao cần cho máy ảnh:** Sản phẩm thật không được treo. Chương này dạy cách phát hiện lỗi, tự hồi phục và kiểm thử tự động.
>
> **Cần học trước:** Ch.03, Ch.09. · **Thời gian ước tính:** lõi 6 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** Watchdog điểm danh, crash log, unit test chạy trong CI.

## 1. Mục tiêu

- Máy ảnh **không bao giờ treo vĩnh viễn**: phát hiện, ghi lại, tự hồi phục.
- Có hệ thống kiểm thử nhiều tầng: unit test trên PC, phân tích tĩnh, kiểm thử trên phần cứng (HIL) tự động, CI.
- Biết thiết kế lỗi (error handling) có chủ đích, không phải `while(1);` rải khắp nơi.

## 2. Nguyên lý

### 2.1 Các loại lỗi trong máy ảnh
| Loại | Ví dụ | Phản ứng mong muốn |
|---|---|---|
| Lỗi ngoại cảnh dự kiến | Thẻ đầy, rút thẻ, pin yếu | Báo người dùng, chuyển trạng thái, không reset |
| Lỗi giao tiếp tạm thời | I2C NACK, CRC thẻ SD, DCMI overrun | Thử lại có giới hạn, đếm, log |
| Lỗi ngoại vi kẹt | Cảm biến không còn xuất VSYNC | Reset riêng khối đó (PWDN/RESET cảm biến, khởi tạo lại DCMI) |
| Lỗi phần mềm | Assert sai, fault, stack overflow | Ghi crash log → reset có kiểm soát |
| Treo | Deadlock, vòng lặp vô hạn | Watchdog reset |

### 2.2 Watchdog
- **IWDG**: clock LSI riêng, không tắt được sau khi bật → cứu mọi trường hợp, kể cả clock chính chết.
- **WWDG**: phải feed **trong cửa sổ**, không sớm quá, không muộn quá → bắt cả trường hợp chạy quá nhanh (vòng lặp
  bỏ qua công việc).
- **⚑ Sai lầm kinh điển**: feed watchdog trong ngắt timer → hệ thống treo nhưng timer vẫn chạy → watchdog vô dụng.
  Đúng: **task giám sát** chỉ feed khi **mọi task quan trọng** đều đã điểm danh trong chu kỳ.

### 2.3 Brown-out
Pin yếu + dòng đỉnh (ghi thẻ) → điện áp sụt → chip chạy sai trước khi reset. **BOR** (option byte, chọn ngưỡng) reset
sạch khi VDD < ngưỡng. Phase 2: cảnh báo pin yếu **trước** ngưỡng BOR để kịp đóng file video.

### 2.4 Kim tự tháp kiểm thử
```
              /  Thử thủ công (bảng test)  \
             /  HIL tự động (Python + board) \
            /   Test tích hợp trên PC (mock HAL) \
           /  Unit test trên PC (logic thuần, nhanh) \
          /    Phân tích tĩnh + cảnh báo compiler      \
```
Nguyên tắc thiết kế cho dễ test: **tách logic khỏi phần cứng**. Ví dụ `avi_writer` chỉ gọi interface `write(buf,len)`,
`seek(pos)` → trên PC dùng file thật, trên MCU dùng FatFs.

## 3. Các cách giải

### 3.1 Phát hiện treo
| Cách | Ưu | Nhược |
|---|---|---|
| A. IWDG feed trong main loop | Đơn giản | Không biết task nào treo |
| B. **IWDG + task giám sát điểm danh** | Phát hiện từng task | Phải thiết kế chu kỳ |
| C. WWDG | Bắt cả chạy quá nhanh | Cửa sổ khó chỉnh khi tải thay đổi |
| D. Timeout trong từng thao tác (I2C, SD, DCMI frame) | Hồi phục cục bộ, không cần reset | Phải có ở mọi nơi chờ |

**Chọn:** D ở mọi chỗ chờ + B làm lưới an toàn cuối.

### 3.2 Ghi crash log
| Cách | Ưu | Nhược |
|---|---|---|
| Backup SRAM (giữ qua reset) | Nhanh, an toàn trong fault handler | Mất khi mất nguồn hoàn toàn (trừ VBAT) |
| Flash sector riêng | Bền | Ghi flash trong fault handler rủi ro |
| SD | Dễ đọc trên PC | Không làm trong fault handler được → lưu backup SRAM, khởi động lại thì chép ra SD |

### 3.3 Khung unit test
| Khung | Ghi chú |
|---|---|
| **Unity** (+ Ceedling tạo mock) | C thuần, nhẹ, phổ biến trong embedded |
| CppUTest | C/C++, có mock, memory leak detection |
| GoogleTest | C++, mạnh, nặng hơn |
| Tự viết macro `ASSERT` | Học nguyên lý |

## 4. Lab

### L15.1 – Watchdog điểm danh (lõi)
1. IWDG timeout 2 s. Task giám sát mỗi 500 ms kiểm tra bit điểm danh của Camera, Storage, UI, Display.
2. Lần lượt làm treo từng task (vòng lặp vô hạn, deadlock 2 mutex) → phải reset, log ghi task nào treo.
3. Bật watchdog **trong bootloader** trước khi nhảy (liên hệ trial boot Ch.13).

### L15.2 – Crash log
Fault handler (Ch.03) ghi vào backup SRAM: CFSR, PC, LR, task đang chạy, uptime. Khởi động lần sau đọc ra, chép vào
`CRASH.TXT` trên thẻ + in qua CDC. Đọc `RCC_RSR` để biết lý do reset.

### L15.3 – Hồi phục cục bộ
1. Rút dây camera (hoặc giữ PWDN) khi đang preview → firmware phát hiện (không có VSYNC trong 500 ms) → reset cảm biến
   → preview trở lại khi cắm lại. Không reset MCU.
2. Rút thẻ khi đang quay → đóng file (nếu được), báo lỗi, quay lại Preview.

### L15.4 – Unit test trên PC (lõi)
Chọn Unity. Viết test cho: debounce + sự kiện nút (Ch.04), ring buffer (Ch.09), statechart (Ch.09), `avi_writer`
(Ch.11), parser giao thức bootloader (Ch.13), parser header JPEG (Ch.10). Build bằng `gcc` của PC qua CMake target riêng.
Đo **code coverage** (`gcov`/`lcov`) cho các module này, mục tiêu > 80% dòng.

### L15.5 – Fuzzing parser
Dùng **libFuzzer** (clang `-fsanitize=fuzzer,address`) cho parser giao thức bootloader và parser JPEG/AVI. Chạy 30 phút,
sửa mọi crash. Đây là kỹ thuật tìm lỗi bảo mật thật sự (buffer overflow do dữ liệu từ PC/thẻ SD độc hại).

### L15.6 – HIL tự động
Script Python (pytest) điều khiển board qua CDC shell (Ch.12): `capture` → kiểm file JPEG hợp lệ qua MSC; `record 10` →
kiểm AVI bằng `ffprobe`; `reboot` → kiểm thời gian khởi động. Chạy 100 vòng ban đêm, báo cáo thống kê.

### L15.7 – Phân tích tĩnh + CI
`-Wall -Wextra -Wshadow -Wconversion` (đếm cảnh báo, giảm dần), `cppcheck`, `clang-tidy`. GitHub Actions: build
firmware + chạy unit test + coverage + cppcheck mỗi lần push.

### L15.8 – [Nâng cao] MISRA C
Đọc tóm tắt các quy tắc MISRA C:2012 phổ biến (nguồn: tài liệu công khai của MISRA, công cụ cppcheck có addon MISRA).
Chạy addon trên driver của bạn, phân loại vi phạm: cái nào có lý do kỹ thuật thật, cái nào hình thức.

## 5. Nâng cao
- **Test chịu đựng (soak test)**: quay liên tục 8 giờ (cấp nguồn USB), theo dõi rò buffer, nhiệt, lỗi thẻ.
- **Test môi trường**: nóng (máy sấy tóc, cẩn thận), lạnh, rung. Ghi các lỗi xuất hiện.
- **Error budget và thống kê**: số overrun/giờ, số lỗi CRC thẻ/GB, thời gian trung bình giữa các lần reset (MTBF tự đo).
- **Static allocation toàn bộ** + kiểm stack bằng phân tích tĩnh (`-fstack-usage`, công cụ tính call graph).

## 6. Tự kiểm tra
1. Task giám sát feed IWDG mỗi 500 ms, timeout 2 s. Task Storage bị chặn hợp lệ 300 ms khi thẻ busy. Có reset nhầm không?
   Nếu thẻ busy 2.5 s (thẻ lỗi) thì sao? Thiết kế đúng là gì?
2. Vì sao không được ghi flash/SD trong HardFault handler?
3. Unit test `avi_writer` chạy đúng trên PC (x86 little-endian, `int` 32 bit) nhưng sai trên MCU. Hai nguyên nhân khả dĩ?
4. Fuzzer tìm ra crash khi chuỗi lệnh `WRITE` có `len` = 0xFFFF. Lỗi gì, và tại sao kiểm thử thông thường không thấy?

## 7. Tài liệu
- RM0468: IWDG, WWDG, PWR (BOR), RCC (reset flags).
- Unity/Ceedling, CppUTest docs; LLVM libFuzzer docs.
- James Grenning, *Test-Driven Development for Embedded C* (sách).
- Video: Samek các bài *testing* + *assertions/design by contract*; `unit testing embedded C Unity Ceedling`;
  `fuzzing with libFuzzer`.

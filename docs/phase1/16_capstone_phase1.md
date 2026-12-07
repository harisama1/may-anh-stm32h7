# Ch.16 – Bài tập lớn Phase 1: firmware máy ảnh v0.1 + thang kiểm chứng

> Mọi chương trước là "luyện từng kỹ năng". Chương này ghép tất cả thành **một sản phẩm firmware** chạy trên board dev,
> và chứng minh nó đạt yêu cầu bằng một **thang kiểm chứng** có tiêu chí đạt/không đạt. Bạn tự thiết kế, tự viết. Tôi
> chỉ đưa đặc tả, gợi ý và câu hỏi.

## 1. Đặc tả firmware v0.1 (trên FK STM32H750VBT6, không SDRAM)

| ID | Yêu cầu v0.1 | Liên quan |
|---|---|---|
| C1 | Bật máy → preview QVGA trên LCD 8080 ≥ 20 fps trong < 3 s | F3, Ch.05–07 |
| C2 | S1 khoá AE (+AF nếu có), S2 chụp JPEG ≥ 1280×720, lưu `DCIM/IMG_xxxx.JPG` có EXIF thời gian | F1, Ch.10 |
| C3 | Nút REC: quay MJPEG AVI VGA ≥ 25 fps (hoặc 720p chất lượng thấp), phát được trên PC, số frame rơi được log | F2, Ch.11 |
| C4 | Overlay: chế độ, thời gian quay, số ảnh còn lại, cảnh báo thẻ | F4, Ch.07 |
| C5 | Cắm USB → chế độ MSC + CDC shell; rút → quay lại preview, thẻ không hỏng | F5, Ch.12 |
| C6 | Bootloader: cập nhật qua USB DFU và từ thẻ SD, A/B + rollback | F6, Ch.13 |
| C7 | Không treo: watchdog điểm danh, hồi phục cảm biến/thẻ, crash log | Ch.15 |
| C8 | Bảng dòng tiêu thụ theo chế độ + ước lượng pin cho PCB | NF1, Ch.14 |

## 2. Việc bạn phải tự làm (không có lời giải)

1. **Tài liệu kiến trúc 2–3 trang** (`phase1_module/fw/ARCHITECTURE.md`): sơ đồ khối phần mềm, danh sách active object
   và sự kiện, statechart, sơ đồ luồng buffer (ai sở hữu buffer lúc nào), bản đồ bộ nhớ (buffer nào ở vùng nào, cache
   policy gì, vì sao), bảng priority ngắt + task.
2. **Ngân sách tài nguyên** (tính trước, đo sau): RAM từng vùng, flash, CPU % mỗi task ở chế độ quay, băng thông bus
   (DCMI + LCD + SD cùng lúc).
3. Cài đặt theo kiến trúc. Mỗi module có unit test nếu là logic thuần.
4. Chạy thang kiểm chứng §4, điền bảng kết quả.

### Gợi ý (đọc khi kẹt, không đọc trước)
<details><summary>Gợi ý về bộ nhớ</summary>

Liệt kê mọi buffer lớn trước: preview frame, buffer JPEG chụp, ring buffer video, buffer FatFs, stack các task, heap
TinyUSB. Cộng lại so với từng vùng (Ch.02). Nếu không vừa: preview zero-copy (DCMI → LCD, không frame buffer) giải phóng
bao nhiêu? Chụp ảnh có thể **tái dùng** ring buffer video vì hai chế độ không chạy cùng lúc không?
</details>

<details><summary>Gợi ý về đổi chế độ</summary>

Đổi preview ↔ capture ↔ record nghĩa là: dừng DMA DCMI an toàn (chờ hết frame hay abort?), cấu hình lại cảm biến, cấu
hình lại DCMI (JPEG on/off), đổi đích DMA. Viết một hàm `camera_switch_mode()` duy nhất, chạy trong active object Camera,
và mọi bên khác chỉ **gửi sự kiện**. Hỏi: nếu Storage còn đang giữ buffer của chế độ cũ thì sao?
</details>

<details><summary>Gợi ý về priority</summary>

Ngắt DCMI/DMA cao nhất trong nhóm gọi FreeRTOS API; SDMMC/USB thấp hơn; nút thấp nhất. Task: Camera > Storage > Display
> UI > Power. Kiểm tra lại bằng run-time stats và Rate Monotonic Analysis thô.
</details>

## 3. Câu hỏi thiết kế bắt buộc trả lời trong ARCHITECTURE.md
1. Vì sao chọn kiến trúc phần mềm này thay vì superloop? Dẫn số đo từ L9.1.
2. Buffer JPEG chụp đặt ở vùng nào, cache policy gì, ai ghi (DMA nào), ai đọc (IDMA SDMMC)? Có tới được không (bảng Ch.02)?
3. Khi thẻ SD busy 250 ms trong lúc quay, dữ liệu đi đâu? Buffer bao nhiêu, dựa trên số đo nào (L8.3, L11.2)?
4. Khi USB cắm vào lúc đang quay, trình tự chính xác là gì để thẻ không hỏng?
5. Bootloader và app chia flash thế nào, metadata ghi thế nào khi không thể ghi đè flash-word?

## 4. Thang kiểm chứng (bắt buộc)

Bốn bậc, làm theo thứ tự. Một bậc không đạt thì sửa trước khi lên bậc sau.

### Bậc 1 – Tính toán (trước khi viết code)
| Mục | Công thức / nguồn | Kết quả tính | Đạt khi |
|---|---|---|---|
| Băng thông DCMI đỉnh ở chế độ quay | PCLK × 1 B | | < khả năng DMA đo ở L6.2 có biên ≥ 30% |
| Băng thông SD cần | kích thước frame trung bình × fps | | < 50% tốc độ ghi trung bình đo ở L8.4 |
| Buffer video tối thiểu | mô phỏng L11.2 | | Vừa RAM còn trống |
| RAM từng vùng | tổng các buffer + stack | | Mỗi vùng còn ≥ 10% |
| Thời gian xử lý mỗi frame preview | đo L7.4 | | < 1/fps mục tiêu |

### Bậc 2 – Review tĩnh
| Mục | Cách | Đạt khi |
|---|---|---|
| Pin map | So `.ioc` với `mau/pin_map.csv` + schematic board | Không lệch |
| Cảnh báo compiler | `-Wall -Wextra` | 0 cảnh báo |
| cppcheck / clang-tidy | CI | 0 lỗi mức error |
| Checklist cache/DMA | Mỗi buffer DMA: căn 32 B, kích thước bội 32, đúng vùng, đúng policy | 100% buffer qua |
| Checklist ISR | Không gọi API chặn, priority ≤ ngưỡng FreeRTOS, ngắn | 100% |

### Bậc 3 – Mô phỏng / test trên PC
| Mục | Cách | Đạt khi |
|---|---|---|
| Unit test | Unity, CI | 100% pass, coverage > 80% các module logic |
| Statechart | Chuỗi sự kiện kịch bản (chụp, quay, rút thẻ, cắm USB khi quay, pin yếu) | Đúng trạng thái mọi bước |
| AVI writer | Sinh AVI từ JPEG mẫu trên PC, `ffprobe` | Không cảnh báo |
| Fuzz parser | libFuzzer 30 phút | 0 crash |
| Mô phỏng buffer | Python với dữ liệu đo thật | P(drop) trong 1 h ≈ 0 với buffer đã chọn |

### Bậc 4 – Test trên phần cứng (bảng test)
| # | Kịch bản | Cách đo | Tiêu chí đạt | Kết quả |
|---|---|---|---|---|
| T1 | Bật máy tới preview | GPIO/đồng hồ bấm giờ | < 3 s | |
| T2 | fps preview | Đếm frame trong 10 s | ≥ 20 | |
| T3 | Shutter lag | GPIO + analyzer, 20 lần | Ghi p50/max, max < 500 ms | |
| T4 | 100 ảnh liên tiếp | Mở trên PC + `exiftool` | 100/100 hợp lệ, có EXIF | |
| T5 | Quay 10 phút | `ffprobe` + log firmware | fps đúng ±1%, drop = số log | |
| T6 | Quay 60 phút | Như T5 | Không reset, drop < 0.1% | |
| T7 | USB MSC | Copy 100 ảnh, SHA-256 | 100% khớp, tốc độ ghi lại | |
| T8 | Cắm USB khi đang quay | `fsck.fat` sau đó | File video đóng đúng, FS không lỗi | |
| T9 | Rút thẻ khi đang quay | Quan sát + log | Không treo, báo lỗi, phục hồi khi cắm lại | |
| T10 | Ngắt camera khi preview | Rút cáp/giữ PWDN | Tự phục hồi < 2 s khi cắm lại | |
| T11 | Cập nhật DFU | `dfu-util` | App mới chạy, version tăng | |
| T12 | Cập nhật SD | `FIRMWARE.BIN` | Như T11 | |
| T13 | Mất điện giữa cập nhật | 10 lần mỗi bước | 0 lần "gạch" | |
| T14 | App lỗi không confirm | Firmware cố tình treo | Rollback tự động | |
| T15 | Treo task | Lệnh shell `hang storage` | Watchdog reset, CRASH.TXT có tên task | |
| T16 | Dòng tiêu thụ | INA226, bảng L14.2 | Đủ ô, sai số đã hiệu chuẩn | |
| T17 | Soak 8 h quay luân phiên | HIL script | 0 treo; thống kê lỗi | |

## 5. Bàn giao cho Phase 2 (từ capstone)

| Bàn giao | Dùng ở Phase 2 cho | Gate |
|---|---|---|
| Pin map đã chạy (`pin_map.csv`) | Schematic MCU | G1 |
| Bảng dòng + ước lượng pin + đỉnh dòng | Chọn pin, IC nguồn, tụ | G2 |
| Histogram độ trễ thẻ + kết quả mô phỏng buffer | Kích thước SDRAM, xác nhận lựa chọn | G2 |
| Danh sách vấn đề phần cứng gặp ở board dev (nhiễu, dây, mức logic camera) | Review schematic/layout | G3 |
| Firmware build được với `board.h` mới cho PCB | Bring-up | G5 |

## 6. Tự đánh giá sau Phase 1
Trả lời trong nhật ký (đây cũng là nguyên liệu cho chương "Bài học" của báo cáo):
1. Ba quyết định kỹ thuật bạn thay đổi sau khi có số đo (trước nghĩ gì, đo ra gì, đổi thành gì).
2. Ba lỗi mất nhiều thời gian nhất: triệu chứng, nguyên nhân gốc, cách tìm ra, cách phòng.
3. Cách nào "không chọn cho dự án" mà bạn thấy sẽ dùng cho dự án khác, và dự án nào.
4. Nếu làm lại Phase 1 từ đầu, bạn làm khác điều gì?

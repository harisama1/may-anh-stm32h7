# Ch.12 – Bring-up: cấp điện lần đầu và cho từng khối chạy (gate G5)

> **Vì sao cần cho máy ảnh:** Cấp điện cả board một lúc mà có chập thì cháy nhiều linh kiện, và không biết lỗi ở đâu.
> Bring-up có kỷ luật biến "không chạy" thành "khối X sai ở điểm Y".
>
> **Cần học trước:** Ch.11 (lắp theo khối), Phase 1 hoàn chỉnh (firmware + test) · **Thời gian ước tính:** lõi 12 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Bảng bring-up điền đủ, firmware Phase 1 chạy trên PCB, danh sách lỗi phần cứng (errata rev A).

## 1. Mục tiêu

- Cấp điện an toàn, từng bước, có giới hạn dòng.
- Kiểm từng khối với tiêu chí đạt/không đạt rõ ràng.
- Chạy lại toàn bộ bộ test Phase 1 trên PCB.

## 2. Nguyên lý: chia để trị
Mỗi bước chỉ thêm **một** yếu tố mới. Có 0 Ω/jumper để cắt rail (Ch.02 L2.4), nên mỗi rail bật riêng được. Luôn **đo
trước khi tin**.

## 3. Các cách cấp điện lần đầu

| Cách | Ưu | Nhược |
|---|---|---|
| A. **Nguồn bàn có giới hạn dòng** (đặt 50–100 mA lúc đầu) | An toàn nhất, thấy dòng ngay | Cần nguồn bàn |
| B. USB qua đồng hồ đo dòng USB | Rẻ | Không giới hạn dòng thấp |
| C. Pin trực tiếp | — | **Nguy hiểm**: pin cấp dòng rất lớn khi chập |

## 4. Bảng bring-up (lõi, điền từng dòng)

| # | Bước | Cách | Đạt khi | Kết quả |
|---|---|---|---|---|
| 1 | Nhìn kính lúp | Chập thiếc, linh kiện ngược chiều, chân 1 | Không lỗi nhìn thấy | |
| 2 | Đo điện trở rail–GND khi chưa cấp điện | Đồng hồ | Không có rail nào ≈ 0 Ω | |
| 3 | Cấp 5 V vào VBUS, giới hạn 100 mA, chưa nối pin | Nguồn bàn | Dòng nhỏ, không nóng | |
| 4 | Đo SYS, 3V3 (chưa nối jumper tải) | Đồng hồ | Đúng ± dung sai | |
| 5 | Nối pin (qua nguồn bàn giả pin 3.7 V, giới hạn dòng) | | Sạc bắt đầu, LED/trạng thái đúng | |
| 6 | Nối jumper 3V3 → MCU | | Dòng tăng hợp lý | |
| 7 | SWD kết nối, đọc ID | CubeProgrammer | Đọc được ID | |
| 8 | Blink + UART log + clock HSE 550 MHz | Firmware Ch.03 P1 | Xung 1 kHz đúng (L3.1 P1) | |
| 9 | Nút, LED, ADC đo pin | Firmware | Đúng | |
| 10 | SDRAM: walking 1, địa chỉ, March C− (Ch.04 L4.4) | Firmware test | 0 lỗi, kể cả sau 1 h | |
| 11 | Thẻ SD: init, đọc CSD, đo tốc độ ghi | Firmware Ch.08 P1 | Bằng hoặc hơn board dev | |
| 12 | USB: enumeration CDC, MSC | Ch.12 P1 | Đúng | |
| 13 | LCD: init, tô màu, TE | Ch.07 P1 | Đúng | |
| 14 | Camera: nguồn 2.8/1.5 V, chip ID, test pattern, ảnh thật | Ch.05–06 P1 | Đúng | |
| 15 | Bootloader: DFU + SD update + rollback | Ch.13 P1 | Đúng | |
| 16 | Chạy **toàn bộ bảng test capstone P1 (T1–T17)** + 720p30 đầy đủ (giờ đã có SDRAM) | Ch.16 P1 | Mọi mục đạt | |
| 17 | Fuel gauge, nút nguồn mềm, tắt/bật | | Đúng | |

**Quy tắc:** mỗi dòng "không đạt" → mở mục trong `errata_revA.md`: triệu chứng, đo được gì, nguyên nhân, cách sửa tạm
(dây câu, cắt mạch), cách sửa ở rev B.

## 5. Lab bổ sung

### L12.1 – Test SDRAM nghiêm ngặt (lõi)
Chạy March C− trên toàn bộ 32 MB ở SDCLK cao nhất, ở nhiệt độ phòng và khi board nóng (để máy sấy cách xa, cẩn thận). Ghi lỗi.

### L12.2 – Firmware Phase 1 → PCB (lõi)
Chỉ đổi `board.h` (pin map) và cấu hình clock/MPU cho SDRAM. Đếm: bao nhiêu dòng code phải đổi? Nếu nhiều, kiến trúc Phase
1 chưa tách phần cứng tốt (bài học cho báo cáo).

### L12.3 – [Rộng] Tìm lỗi có chủ đích
Nhờ người khác (hoặc tự làm) gây lỗi: nhấc một chân SDRAM, tháo tụ VCAP, đảo cực LED. Bạn tìm lại bằng quy trình ở trên.
Ghi thời gian tìm.

## 6. Tự kiểm tra
1. Bước 3 dòng chạm giới hạn 100 mA ngay khi cấp. Bạn làm gì tiếp, theo thứ tự?
2. Test SDRAM walking-1 qua, March C− báo lỗi ở vài địa chỉ rải rác. Nghi phạm là gì?
3. Vì sao không cấp pin thật ở lần đầu?

## 7. Tài liệu
- Bảng test capstone Phase 1 (Ch.16 P1), Ch.04 L4.4.
- Video: **Phil's Lab** `PCB bring-up`, **Robert Feranec** `how to bring up a new board`, `EEVblog first power up`.

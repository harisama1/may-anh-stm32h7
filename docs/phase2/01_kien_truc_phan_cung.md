# Ch.01 – Kiến trúc phần cứng: sơ đồ khối, cây nguồn, ngân sách, chốt pin map

> **Vì sao cần cho máy ảnh:** Trước khi vẽ một ký hiệu nào, phải biết board có những khối gì, mỗi khối cần bao nhiêu
> dòng, bao nhiêu chân, nối với nhau thế nào. Sai ở đây thì sai tới cuối.
>
> **Cần học trước:** Phase 1 Ch.00 (pin map), Ch.08 + Ch.14 (số đo cho G2), Ch.00 Phase 2 · **Thời gian ước tính:** lõi 8 h · rộng thêm 6 h
>
> **Kết quả bàn giao:** Sơ đồ khối, cây nguồn, bảng ngân sách dòng, bảng chân LQFP144 đã chốt (G1), kích thước board dự kiến.

## 1. Mục tiêu

- Vẽ sơ đồ khối và **cây nguồn** (power tree) có số liệu.
- Lập **ngân sách**: dòng từng rail, chân MCU, băng thông bus, diện tích board.
- Giải bài toán **pin map LQFP144** (điểm mở O6): đủ chân cho DCMI + SDRAM 16 bit + LCD 8080 + SDMMC 4 bit + USB +
  OCTOSPI + nút không?

## 2. Nguyên lý

### 2.1 Sơ đồ khối (bạn tự vẽ lại bằng draw.io, đây là khung)

![Sơ đồ khối và cây nguồn board máy ảnh (khung để bạn vẽ lại có số liệu)](../img/p2-so-do-khoi.drawio.png)

### 2.2 Ngân sách dòng (điền số từ Phase 1 L14.2, đây là mẫu)

| Rail | Tải | Dòng trung bình (mA) | Dòng đỉnh (mA) | Nguồn số liệu |
|---|---|---|---|---|
| 3V3 | MCU 550 MHz | ? | ? | P1 L14.2 + DS H723 bảng dòng |
| 3V3 | SDRAM | ? | ? | Datasheet SDRAM (IDD) |
| 3V3 | Thẻ SD khi ghi | ? | 100–200 [ASSUME] | SD spec, P1 L14.5 |
| 3V3 | LCD logic + đèn nền | ? | ? | P1 L14.2 |
| 2V8 | Camera AVDD | ? | ? | Datasheet OV5640 |
| 1V5 | Camera DVDD | ? | ? | Datasheet OV5640 |
| **Tổng 3V3 + biên 30%** | | | | |

Từ đó: dòng ra buck-boost, dòng vào từ pin ở 3.0 V (trường hợp xấu nhất), dòng sạc cho phép, dung lượng pin (NF1).

### 2.3 Ngân sách chân LQFP144

| Nhóm | Số chân | Ghi chú |
|---|---|---|
| DCMI 8 bit + PIXCLK + HSYNC + VSYNC | 11 | |
| I2C camera + XCLK + PWDN + RESET | 5 | |
| FMC SDRAM 16 bit (A0–A12, BA0–1, D0–D15, DQM0–1, CLK, CKE, CS, RAS, CAS, WE) | ~39 | [CHƯA KIỂM: SDRAM 13 bit địa chỉ hàng] |
| FMC LCD (dùng chung D0–D7) + NE1 + NOE + NWE + 1 chân A làm RS | 4 thêm | Chia sẻ bus với SDRAM |
| SDMMC1 4 bit | 6 | |
| USB + VBUS sense | 3 | |
| OCTOSPI flash 4 bit | 6 | Tuỳ chọn |
| SWD + UART debug | 4 | |
| Nút 5 + LED + đèn nền PWM + LCD reset/TE + SD detect + load switch EN ×3 + I2C fuel gauge | ~15 | |
| **Tổng** | **~93** | LQFP144 có khoảng 114 I/O [CHƯA KIỂM] |

Tổng số chân có vẻ đủ, **nhưng** mỗi tín hiệu chỉ đặt được ở vài chân cố định (AF), và có xung đột. Ví dụ các chân DCMI
và SDMMC1 trùng nhau ở PC6–PC12 [CHƯA KIỂM]. Bài toán thật là **ghép AF**, không phải đếm chân.

### 2.4 Ngân sách băng thông (AXI/FMC)
Cùng lúc khi quay: DCMI ghi ~4 MB/s đỉnh 24+ MB/s vào SDRAM, SDMMC đọc SDRAM ~4 MB/s, LCD preview ~5 MB/s, CPU. FMC chia
sẻ giữa SDRAM và LCD. Tính tổng và so với băng thông FMC lý thuyết (16 bit × f_SDCLK × hiệu suất ~50–70% [ASSUME]).

## 3. Các cách giải

### 3.1 Bài toán pin map

| Cách | Nguyên lý | Ưu | Nhược |
|---|---|---|---|
| A. CubeMX: bật từng ngoại vi, để nó tự chọn chân | Công cụ tìm chân không xung đột | Nhanh | Không tối ưu cho đi dây; dễ "kẹt" khi bật ngoại vi cuối |
| B. **Bảng tính tay**: liệt kê mọi AF của mọi tín hiệu, giải theo thứ tự ràng buộc chặt trước (SDRAM, DCMI, SDMMC), lỏng sau (GPIO) | Hiểu toàn bộ ràng buộc | Mất công | **Dự án** (rồi kiểm lại bằng CubeMX) |
| C. Theo hướng đi dây (Feranec): chọn chân sao cho tín hiệu đi thẳng ra phía linh kiện đích | Board dễ đi dây hơn hẳn | Phải có floorplan trước | Kết hợp với B ở vòng 2 (sau Ch.08) |
| D. Script giải ràng buộc (CSP/SAT) | Máy tìm mọi nghiệm | Học thuật toán | [DỰ ÁN KHÁC] chip nhiều chân |

### 3.2 Nếu LQFP144 không đủ chân

| Phương án | Hệ quả |
|---|---|
| Lên gói nhiều chân hơn của cùng dòng H723/H733 (LQFP176 hoặc BGA, nếu có) [CHƯA KIỂM: xem bảng "Ordering information" trong DS] | Khác footprint; BGA thì không hàn tay được |
| Đổi SDRAM sang **HyperRAM/PSRAM OCTOSPI** (12 chân thay vì 39) | Xem Ch.04; gói BGA khó hàn tay |
| LCD sang **SPI** (giải phóng 4 chân, nhưng chậm hơn) | Preview chậm |
| SDMMC 4 bit → 1 bit | Ghi thẻ chậm 4 lần → hỏng yêu cầu video |
| Bỏ flash OCTOSPI | Mất slot B ngoài; dùng flash trong |
| Mở rộng GPIO bằng I/O expander I2C cho nút/LED/EN | Tốn 1 IC, chậm nhưng nút không cần nhanh |

## 4. Lab

### L1.1 – Sơ đồ khối + cây nguồn (lõi)
Vẽ bằng draw.io (`phase2_pcb/docs/block.drawio`): khối, giao tiếp, rail điện áp, dòng ước tính trên mỗi mũi tên.

### L1.2 – Ngân sách dòng (lõi, cần G2)
Điền bảng §2.2 từ số đo Phase 1. Tính: dòng buck-boost ra, dòng pin vào ở 3.0 V với hiệu suất trong datasheet IC dự kiến,
dung lượng pin cho ≥ 2 h quay. **Viết thành script** `power_budget.py` (input là bảng, output là markdown) để tính lại khi
số đo thay đổi.

### L1.3 – Pin map LQFP144 (lõi, G1)
1. Bảng tính (cách B): mỗi tín hiệu → danh sách chân có AF phù hợp (từ bảng AF trong DS H723).
2. Giải theo thứ tự: SDRAM → DCMI → SDMMC1 → LCD → USB → OCTOSPI → còn lại.
3. Kiểm bằng CubeMX (cách A): file `.ioc` không báo xung đột.
4. So với pin map board dev (Phase 1): tín hiệu nào phải đổi chân? Firmware đổi gì (`board.h`)?

**Đạt:** `.ioc` sạch + `mau/pin_map_pcb.csv` + danh sách khác biệt với board dev.

### L1.4 – Ngân sách băng thông
Tính bảng §2.4. Câu hỏi: SDRAM chạy ở bao nhiêu MHz thì đủ biên ≥ 2 lần?

### L1.5 – Kích thước board sơ bộ
Cộng diện tích courtyard của mọi linh kiện lớn (MCU 22×22 mm, SDRAM, đầu nối, cuộn cảm, khe SD, USB-C, nút), chia cho
mật độ ~0.5–0.65 → diện tích board. Đề xuất 2 kích thước (gọn vs dễ đi dây).

## 5. Nâng cao
- **Phân tích lỗi đơn (single-fault)**: nếu một rail chết, khối nào chết theo, máy có tự báo lỗi được không?
- **Power sequencing**: rail nào phải lên trước (camera có yêu cầu thứ tự)? Dùng EN của LDO hay load switch có delay?
- **So sánh với v2 (STM32N6)**: những khối nào tái dùng được (nguồn, SD, USB, UI)? Thiết kế sheet để tái dùng.

## 6. Tự kiểm tra
1. Pin 3.0 V, buck-boost hiệu suất 85%, tải 3V3 500 mA. Dòng rút từ pin là bao nhiêu? So với lúc pin 4.2 V?
2. SDRAM và LCD dùng chung FMC. Khi DMA đẩy preview ra LCD, DCMI ghi frame vào SDRAM có bị chậm không? Vì sao?
3. Vì sao giải pin map nên làm SDRAM trước, nút bấm sau cùng?

## 7. Tài liệu
- DS STM32H723 (bảng AF, gói chân), RM0468 (FMC, DCMI, SDMMC, OCTOSPI).
- Schematic **NUCLEO-H723ZG** (cách ST đi chân trên LQFP144).
- Video: **Robert Feranec** `how to start a schematic block diagram`, **Phil's Lab** `hardware design block diagram power tree`.

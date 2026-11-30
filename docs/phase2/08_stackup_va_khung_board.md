# Ch.08 – Stackup, trở kháng, khung board, floorplan khối

> **Vì sao cần cho máy ảnh:** Số lớp và thứ tự lớp quyết định đường hồi dòng, nhiễu và khả năng đi dây SDRAM. Khung board
> và floorplan quyết định 80% độ khó của bước đặt linh kiện và đi dây.
>
> **Cần học trước:** Ch.01, Ch.04 (ràng buộc), Ch.07 (G3 đã qua) · **Thời gian ước tính:** lõi 6 h · rộng thêm 6 h
>
> **Kết quả bàn giao:** Stackup đã chọn (khớp nhà sản xuất), bảng bề rộng dây theo trở kháng, khung board đã khoá, 2–3 phương án floorplan có hình.

## 1. Mục tiêu

- Hiểu vì sao mặt GND liền ngay dưới lớp tín hiệu quan trọng hơn mọi mẹo khác.
- So sánh các cách gán lớp cho board 4 lớp, chọn có lý do.
- Dựng khung cơ khí tạm khi chưa có vỏ, theo quy tắc Phil's Lab/Feranec.

## 2. Nguyên lý

### 2.1 Đường hồi và mặt tham chiếu
Dòng tín hiệu tần số cao **quay về ngay dưới đường đi** trên mặt tham chiếu gần nhất (vì đó là đường có cảm kháng thấp
nhất). Nếu mặt đó bị cắt (khe, vùng trống), dòng hồi phải đi vòng → vòng lớn → phát xạ + nhiễu xuyên kênh. Đây là
nguyên lý số 1 của layout (Zach Peterson, Phil's Lab, TI SZZA009).

### 2.2 Stackup 4 lớp của nhà sản xuất
Nhà sản xuất (JLCPCB, PCBWay…) có bảng stackup chuẩn: độ dày lõi/prepreg, εr. Ví dụ JLC 4 lớp 1.6 mm [CHƯA KIỂM mã và
số]: L1–L2 cách nhau prepreg mỏng (~0.2 mm) → trở kháng 50 Ω với dây ~0.35 mm. Dùng **máy tính trở kháng của nhà sản
xuất** cho đúng stackup.

### 2.3 Trở kháng cần cho board này
| Tín hiệu | Trở kháng | Mức nghiêm ngặt |
|---|---|---|
| USB D+/D− | 90 Ω vi sai | Thấp (FS 12 Mbit/s, đường ngắn) nhưng luyện làm đúng |
| SDRAM, DCMI, SDMMC | ~50 Ω đơn | Trung bình: quan trọng là **mặt tham chiếu liền** và chiều dài |
| Nguồn | — | Bề rộng theo dòng (IPC-2221, `kroute`) |

## 3. Các cách giải

### 3.1 Gán lớp 4 lớp

| Cách | L1 | L2 | L3 | L4 | Ưu | Nhược |
|---|---|---|---|---|---|---|
| A. **SIG / GND / PWR / SIG** | Tín hiệu | GND liền | Nguồn (pour) | Tín hiệu | Phổ biến; L1 có GND sát | L4 tham chiếu mặt PWR (vẫn được nếu có tụ nối, nhưng kém hơn) |
| B. SIG / GND / GND / SIG | | | | | Cả hai mặt ngoài có GND sát | Nguồn phải đi bằng pour trên lớp tín hiệu |
| C. SIG+PWR / GND / GND / SIG+PWR | | | | | Như B, nguồn đi trên lớp ngoài | Phải gọn |
| D. GND / SIG / SIG / GND | | | | | Che chắn tốt | Khó sửa, khó đo, linh kiện vẫn ở lớp ngoài |

**Gợi ý:** A hoặc B. Đi tín hiệu tốc độ cao (SDRAM, DCMI) **trên L1** ngay trên L2 GND. Hạn chế đổi lớp tín hiệu nhanh;
khi đổi thì có via GND bên cạnh (Ch.10). Chọn bằng lập luận + đọc `zach_altium_rules.md`, `philslab_rules.md`.

### 3.2 2 lớp có được không?
| Phương án | Kết luận |
|---|---|
| 2 lớp | SDRAM 100 MHz + DCMI + nguồn xung trên 2 lớp: mặt GND bị cắt nhiều. Rất khó làm sạch. **Không chọn**, nhưng trả lời câu hỏi "tại sao" trong nhật ký |
| 6 lớp | Dư; đắt hơn. Phase 4 (N6, BGA) cần |

### 3.3 Khung board khi chưa có cơ khí
- Hình chữ nhật, kích thước tròn số (ví dụ 80 × 55 mm, theo L1.5 Ch.01).
- Lỗ bắt vít M2.5/M3 ở 4 góc, **khoảng cách lỗ tròn số**, góc bo tròn **đồng tâm với lỗ**, vùng cấm đồng quanh lỗ
  (philslab_rules §5, §8b).
- Mép đặt đầu nối: USB-C + khe SD cùng một mép (cắm cáp/thẻ ở một phía), FPC camera và LCD ở vị trí hợp lý với
  "mặt trước/mặt sau" của máy ảnh tương lai.
- **Khoá** các thứ trên trước khi đặt linh kiện.

### 3.4 Floorplan khối

| Cách | Mô tả |
|---|---|
| A. **Vẽ tay hình hộp khối trên giấy/draw.io**, 2–3 phương án | Nhanh, tư duy dòng tín hiệu |
| B. `kblock` sinh và vẽ floorplan | Tự động, có điểm số |
| C. Đặt luôn linh kiện | Không có floorplan → board rối (bài học từ board trước) |

Nguyên tắc floorplan: **dòng tín hiệu** (camera → MCU → SDRAM; MCU → SD; USB → nguồn), **SDRAM sát MCU** (≤ 15–20 mm),
**nguồn xung xa camera và thạch anh**, ESD tại mép đầu nối.

## 4. Lab

### L8.1 – Chọn stackup (lõi)
Lấy bảng stackup 4 lớp của nhà sản xuất định đặt. Nhập vào KiCad Board Setup. Tính bề rộng 50 Ω (L1/L2) và 90 Ω vi sai bằng
máy tính của nhà sản xuất + KiCad calculator. So hai kết quả.

### L8.2 – Khung board (lõi)
Vẽ Edge.Cuts, lỗ, góc bo, keep-out; đặt và **khoá** USB-C, khe SD, FPC camera, FPC LCD, nút, header debug.

### L8.3 – 3 phương án floorplan (lõi)
Vẽ 3 phương án khối (hình), chấm điểm theo: chiều dài SDRAM, khoảng cách nguồn xung–camera, số lần cắt nhau của luồng
tín hiệu, chỗ đi dây. Chọn 1, ghi lý do. (Theo cách làm của bạn ở board Zigbee: chọn phương án qua hình.)

### L8.4 – [Rộng] Thử kblock
Chạy `kblock` với `kblock.json` của board này, so với phương án tay.

### L8.5 – [Rộng] Đo trở kháng thật
Đặt thêm "coupon" (đoạn dây thử 50 Ω) ở mép board để sau này so với tính toán (nếu có công cụ TDR, hoặc đặt dịch vụ kiểm
trở kháng của nhà sản xuất).

## 5. Nâng cao
- **Crosstalk**: khoảng cách 3W giữa các dây song song dài.
- **Via stub** và **back-drill**: chỉ quan trọng ở GHz (Phase 4 MIPI).
- **Stackup 6 lớp cho Phase 4**: SIG/GND/SIG/PWR/GND/SIG.

## 6. Tự kiểm tra
1. Một dây SDCLK đi trên L4 nhưng tham chiếu mặt PWR ở L3 có nhiều vùng nguồn khác nhau. Dòng hồi đi đâu khi dây băng qua ranh giới hai vùng nguồn?
2. Vì sao lỗ vít nên có khoảng cách tròn số?
3. Board 2 lớp rẻ hơn. Trình bày bằng nguyên lý đường hồi vì sao không chọn.

## 7. Tài liệu
- Bảng stackup + máy tính trở kháng của nhà sản xuất; IPC-2141 (trở kháng) ở mức khái niệm.
- `PCB_design_learning/guidelines/` (philslab, feranec, zach_altium, layout_guidelines), TI SZZA009.
- Video: **Zach Peterson / Altium Academy** `4 layer stackup`, **Phil's Lab** `4 layer PCB stackup`, **Eric Bogatin** `return path`.

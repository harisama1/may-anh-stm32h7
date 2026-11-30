# Ch.07 – Kiểm chứng schematic trước khi layout (gate G3)

> **Vì sao cần cho máy ảnh:** Schematic là bản "hợp đồng" cho layout. Lỗi lọt qua đây sẽ lọt tới board thật. Gate G3 là
> điểm dừng bắt buộc: chưa qua thì chưa vẽ layout.
>
> **Cần học trước:** Ch.02–06 xong schematic · **Thời gian ước tính:** lõi 10 h · rộng thêm 6 h
>
> **Kết quả bàn giao:** Bảng tính tự động, ERC 0 lỗi, báo cáo so sánh net với pin map, kết quả mô phỏng, checklist đã điền, BOM có link mua VN.

## 1. Mục tiêu

- Áp dụng **thang kiểm chứng** ở mức schematic: tính tay → ERC/so net → mô phỏng → review theo checklist.
- Có BOM sạch: mọi linh kiện có MPN, có hàng ở VN, đúng footprint.

## 2. Nguyên lý: các loại lỗi và công cụ bắt chúng

| Loại lỗi | Ví dụ | Công cụ bắt |
|---|---|---|
| Nối điện sai | Hai output nối nhau, chân nguồn để hở | **ERC** |
| Nối đúng điện nhưng sai ý | DCMI_D3 nối nhầm chân MCU khác pin map | **So sánh net với pin map** (script) |
| Giá trị sai | Tụ thạch anh 22 pF thay vì 12 pF | **Bảng tính** + review |
| Mạch không ổn định | Nguồn xung dao động, latch không giữ | **Mô phỏng** |
| Thiếu chức năng | Quên pull-up, quên BOOT0, quên test point | **Checklist** |
| Linh kiện không mua được | IC hết hàng | **BOM check** |
| Footprint sai | Sai pitch đầu nối | Review footprint (Ch.00 L0.2) + in 1:1 |

## 3. Các cách giải

| Cách | Bắt được | Chi phí |
|---|---|---|
| A. ERC của KiCad | Lỗi điện cơ bản (cần gán đúng loại chân: power in/out, passive…) | Thấp |
| B. **Script so sánh netlist với pin map** (`check_net.py` như đồng hồ sức khoẻ) | Nối sai chân MCU | Thấp, một lần viết |
| C. **Bảng tính** (`power_calc.py`, `xtal_calc.py`, chia áp, pull-up, LED) | Giá trị sai | Trung bình |
| D. Mô phỏng (ngspice trong KiCad, PSpice-for-TI, LTspice) | Hành vi động | Trung bình–cao |
| E. **Checklist review** theo nguồn hãng | Thiếu sót | Trung bình |
| F. Review chéo bởi người khác (gửi tôi, diễn đàn, bạn bè) | Điểm mù của chính mình | Thời gian chờ |
| G. In 1:1 và đặt linh kiện thật lên giấy | Footprint/kích thước | Rất thấp, rất hiệu quả |

Làm **tất cả**. Mỗi cách bắt một loại lỗi khác nhau.

## 4. Lab

### L7.1 – ERC sạch (lõi)
`kicad-cli sch erc`. Sửa đến **0 lỗi**. Mỗi cảnh báo còn lại phải có lý do ghi trong file `erc_waivers.md`. Gán đúng
"pin type" cho symbol tự vẽ, nếu không ERC vô dụng.

### L7.2 – So sánh net với pin map (lõi)
Script đọc netlist (`kicad-cli sch export netlist`) + `pin_map_pcb.csv` → báo mọi khác biệt. **Đạt:** 0 khác biệt.

### L7.3 – Bảng tính tổng (lõi)
Gom các script Ch.02–06 thành một lệnh `make calc` sinh `calc_report.md`. Mọi giá trị trên schematic phải trùng giá trị
trong báo cáo.

### L7.4 – Mô phỏng (lõi: 3 mạch)
1. Buck-boost: bước tải (Ch.02 L2.3).
2. Latch nút nguồn: nhấn ngắn không bật, nhấn giữ bật, MCU nhả thì tắt.
3. Lọc nguồn camera: đáp ứng tần số từ 3V3 tới AVDD.
Lưu file mô phỏng + ảnh kết quả + kết luận có số.

### L7.5 – Checklist review (lõi)
Tạo `schematic_checklist.md` từ: Phil's Lab rules (phần schematic), Feranec, AN hardware H72x/73x, các mục dưới. Điền ✓/✗/lý do.

Mục bắt buộc (gợi ý, bổ sung thêm):
- Mỗi chân nguồn MCU có tụ; VCAP đúng giá trị; supply config ghi chú.
- BOOT0 có kéo xuống + đường lên; NRST có tụ + nút; SWD ra đầu nối.
- Thạch anh đúng tụ tải, gain margin ≥ 5.
- USB: CC1/CC2 riêng 5.1 kΩ, D+/D− nối cả hai cặp, ESD tại đầu nối.
- SD: pull-up, load switch, CD.
- Camera: mức logic đã tính, LDO sát đầu nối, pull-up SCCB.
- SDRAM: mọi chân theo pin map, decoupling đủ.
- Mọi rail có test point và có cách cắt (0 Ω/jumper).
- Mọi IC có trường MPN, Why, Source.
- Mọi I/O ra ngoài có ESD.
- Không có net chỉ một đầu (trừ khi cố ý).

### L7.6 – BOM và hàng VN (lõi)
Xuất BOM, kiểm từng dòng bằng `cxt.py` (hoặc tay). Đánh dấu linh kiện không có ở VN → tìm thay thế hoặc chấp nhận mua
LCSC (ghi thời gian chờ). Tính tổng giá cho 2 board + dự phòng 20%.

### L7.7 – In 1:1 (lõi)
In layout trống (chỉ footprint) đúng tỉ lệ, đặt khe SD, USB-C, FPC, nút, MCU thật lên giấy. Sai kích thước thì phát hiện ngay.

### L7.8 – Review chéo (gate G3)
Gửi tôi PDF schematic + checklist + calc_report. Tôi review theo nguồn hãng; bạn sửa; lặp tới khi không còn mục ✗.

## 5. Nâng cao
- **ERC/DRC trong CI**: chạy `kicad-cli` mỗi lần push, fail nếu có lỗi mới.
- **FMEA đơn giản**: mỗi linh kiện hỏng (hở/chập) thì hệ thống phản ứng thế nào?
- **Thiết kế cho test**: test point cho mọi tín hiệu quan trọng, chừa chỗ cho kim đo.

## 6. Tự kiểm tra
1. ERC 0 lỗi nhưng board vẫn sai. Kể 3 loại lỗi ERC không bao giờ bắt được.
2. Vì sao nên viết bảng tính bằng script thay vì Excel/tay?
3. Một linh kiện không có hàng ở VN nhưng có trên LCSC rẻ hơn. Bạn cân nhắc những gì?

## 7. Tài liệu
- KiCad `kicad-cli` docs; `PCB_design_learning/guidelines/*` (phần schematic).
- AN hardware development H72x/73x (checklist của ST), schematic NUCLEO-H723ZG.
- Video: **Phil's Lab** `schematic review checklist`, **Robert Feranec** `schematic review`.

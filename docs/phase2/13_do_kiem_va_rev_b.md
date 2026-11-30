# Ch.13 – Đo kiểm board thật và chuẩn bị rev B

> **Vì sao cần cho máy ảnh:** "Chạy được" chưa có nghĩa là "đạt yêu cầu". Phải đo nguồn, nhiệt, dòng, chất lượng tín
> hiệu và so với số đã tính, để biết thiết kế đúng ở đâu và sai ở đâu.
>
> **Cần học trước:** Ch.12 · **Thời gian ước tính:** lõi 8 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** Bảng "tính toán vs đo" cho mọi khối, đánh giá yêu cầu NF1, danh sách thay đổi rev B.

## 1. Mục tiêu

- Đo được những gì có thể đo với dụng cụ hiện có, và biết rõ cái gì chưa đo được.
- Đóng vòng: mỗi con số đã tính ở Ch.01–06 có một con số đo bên cạnh.

## 2. Nguyên lý: đo cái gì, bằng gì

| Đại lượng | Dụng cụ tối thiểu | Tốt hơn | Ghi chú |
|---|---|---|---|
| Điện áp rail | Đồng hồ vạn năng | — | Đo tại test point |
| Gợn (ripple) nguồn xung | — | **Oscilloscope** + đầu dò lò xo GND ngắn | Không có scope: ghi "chưa đo" |
| Dòng theo chế độ | INA226 (P1) | Power analyzer | So với P1 |
| Nhiệt độ IC | Cặp nhiệt / cảm biến nội MCU | Camera nhiệt (thuê/mượn) | IC sạc, buck-boost |
| Tín hiệu SDCLK, PCLK | — | Scope ≥ 300 MHz | Logic analyzer không đủ |
| Hiệu suất buck-boost | Đo V, I vào/ra | — | So với đồ thị datasheet |
| Thời gian chạy pin | Quay tới khi tắt | — | NF1 |
| Nhiễu ảnh | Chụp tối hoàn toàn (nắp ống kính), tính độ lệch chuẩn | — | So board dev vs PCB |

## 3. Các cách đánh giá chất lượng nguồn với ít dụng cụ

| Cách | Mô tả |
|---|---|
| A. Đo bằng ADC của chính MCU | Lấy mẫu rail qua chia áp ở tốc độ cao nhất: thấy sụt áp chậm, không thấy ripple MHz |
| B. Ảnh tối | Nhiễu nguồn → nhiễu ảnh: so ảnh tối khi buck-boost chạy vs khi cấp nguồn bàn sạch |
| C. Scope mượn/thuê 1 buổi | Đo ripple, SDCLK, PCLK một lần, chụp lại |
| D. Đầu dò trường gần tự chế (vòng dây + đầu SMA) + SDR rẻ | [DỰ ÁN KHÁC] tiền kiểm EMC |

## 4. Lab

### L13.1 – Bảng tính vs đo (lõi)
Cho mọi số trong `calc_report.md` (Ch.07): cột "đo được", "chênh", "giải thích". Ví dụ: dòng tải 3V3, nhiệt độ IC sạc ở
dòng sạc 1 A, hiệu suất ở 3.0/3.7/4.2 V, thời gian sạc đầy.

### L13.2 – NF1: thời gian quay bằng pin (lõi)
Sạc đầy → quay 720p30 liên tục tới khi máy cảnh báo pin yếu và tự đóng file. Ghi thời gian, so với ≥ 2 h. File cuối cùng
có hợp lệ không (đóng file trước khi tắt)?

### L13.3 – So sánh board dev vs PCB (lõi)
Cùng firmware: dòng, fps, độ trễ ghi thẻ, nhiễu ảnh tối, nhiệt. Giải thích mọi khác biệt.

### L13.4 – Errata rev A → danh sách rev B (lõi)
Từ `errata_revA.md` + bảng đo: liệt kê thay đổi rev B, mỗi thay đổi có lý do và cách kiểm sau khi sửa. Phân loại: bắt
buộc (lỗi), nên (cải thiện), có thể (tối ưu).

### L13.5 – [Rộng] Tiền kiểm EMC
Đầu dò trường gần + SDR (RTL-SDR): quét quanh nguồn xung, SDCLK, cáp USB. Chỉ để học nguồn phát xạ, không thay thế phòng đo.

## 5. Nâng cao
- **ESD test** (nếu tiếp cận được súng ESD): chạm 4 kV vào vỏ USB/SD/nút, máy có treo/reset không.
- **Đo trở kháng bằng TDR** trên coupon (Ch.08 L8.5).
- **Đo jitter XCLK** và ảnh hưởng tới ảnh.

## 6. Tự kiểm tra
1. Đo ripple bằng đầu dò có dây GND kẹp cá sấu dài 15 cm thấy 200 mV. Có tin được không? Vì sao?
2. Thời gian quay thực tế 1 h 40 phút, tính toán 2 h 15 phút. Liệt kê 4 nguyên nhân khả dĩ và cách kiểm từng cái.
3. Ảnh tối trên PCB nhiễu hơn board dev. Làm thế nào để chứng minh lỗi do nguồn chứ không phải do nhiệt cảm biến?

## 7. Tài liệu
- Datasheet các IC nguồn (đồ thị hiệu suất, cách đo ripple), TI app note về đo ripple [tìm số].
- Video: **EEVblog** `how to measure ripple`, **Phil's Lab** `PCB testing measurement`, `near field probe EMC precompliance`.

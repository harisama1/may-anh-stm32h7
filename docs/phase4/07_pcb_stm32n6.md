# Ch.07 – PCB cho STM32N6: BGA, 6 lớp, nguồn nhiều rail, MIPI

> **Vì sao cần cho máy ảnh:** Đây là bước nhảy lớn nhất về phần cứng trong dự án: chip BGA bước nhỏ, đi dây vi sai MIPI,
> nguồn lõi điện áp thấp dòng lớn, bắt buộc PCBA. Nhiều kỹ năng Phase 2 vẫn dùng, nhưng mọi thứ chặt hơn.
>
> **Cần học trước:** Phase 2 toàn bộ, Ch.03 Phase 4 · **Thời gian ước tính:** lõi 60 h · rộng thêm 30 h
>
> **Kết quả bàn giao:** Board v2 rev A (hoặc carrier board cho SoM), qua thang kiểm chứng 4 bậc như Phase 2.

## 1. Mục tiêu
- Quyết định có đi "chip-down" (hàn chip lên board của bạn) hay dùng module.
- Học fanout BGA, stackup 6 lớp, trở kháng vi sai 100 Ω cho MIPI, nguồn lõi.
- Làm việc với nhà máy PCBA (BGA không hàn tay).

## 2. Nguyên lý

### 2.1 BGA
Chân là bi hàn dưới gói, bước có thể 0.5–0.8 mm [CHƯA KIỂM gói của N6]. Hàng bi bên trong phải đi ra bằng via
(**fanout**): via giữa các bi (dog-bone), via trên pad (via-in-pad, cần lấp và mạ phẳng: đắt hơn), hoặc microvia (HDI).
Bước càng nhỏ, công nghệ càng đắt.

### 2.2 Nguồn
Chip SoC thường cần nhiều rail: lõi điện áp thấp (dưới 1 V) dòng lớn, I/O 1.8/3.3 V, analog, PHY [CHƯA KIỂM danh sách rail
của N6]. Có thể dùng **SMPS trong chip** + cuộn cảm ngoài, hoặc PMIC. Thứ tự bật rail theo datasheet.

### 2.3 MIPI CSI-2 trên PCB
Cặp vi sai **100 Ω**, chênh chiều dài trong cặp rất nhỏ, chênh giữa các lane theo spec, không stub, ít via, mặt tham
chiếu liền, đầu nối FPC/board-to-board đúng loại.

### 2.4 Bộ nhớ ngoài
Flash boot (xSPI) **bắt buộc** (không có flash trong). PSRAM/HyperRAM nếu cần thêm RAM. Tốc độ cao, có ràng buộc layout
giống Phase 2 Ch.04 nhưng chặt hơn.

## 3. Các cách giải

| Cách | Mô tả | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. **Carrier board + SoM / module STM32N6** (nếu có trên thị trường) [CHƯA KIỂM] | Board của bạn chứa nguồn, camera, SD, USB; module chứa chip + bộ nhớ | Không phải đi BGA phức tạp | Phụ thuộc nhà làm module | Bước an toàn đầu tiên |
| B. **Chip-down, 6 lớp, via thường (không HDI)** | Tự đi fanout nếu bước bi cho phép | Học trọn vẹn | Khó, chi phí PCBA | **Mục tiêu học chính** |
| C. Chip-down, HDI (microvia, via-in-pad) | Khi bước bi quá nhỏ | Gọn | Đắt nhiều | Chỉ khi B không làm được |
| D. Dùng dev kit + board mở rộng | Board của bạn cắm vào dev kit | Rẻ, nhanh | Không phải sản phẩm | Prototype cơ khí |

Đọc **layout của dev kit ST** (file thiết kế nếu ST công bố) và **AN hardware getting started cho N6** trước khi chọn.

## 4. Lab

### L7.1 – Đọc thiết kế tham chiếu (lõi)
Schematic + layout dev kit: stackup, fanout BGA, nguồn, MIPI, xSPI. Lập bảng "quy tắc rút ra" có trích trang.

### L7.2 – Chọn A/B/C (lõi)
Bảng so sánh chi phí (PCB 6 lớp + PCBA BGA), rủi ro, thời gian, cái học được. Quyết định.

### L7.3 – Thiết kế theo quy trình Phase 2 (lõi)
Lặp lại Phase 2 Ch.00–14 với mức chặt hơn: ngân sách, nguồn, schematic, kiểm chứng (G3), stackup 6 lớp, fanout, MIPI 100 Ω,
DRC 0/0/0, review, PCBA, bring-up. Tái dùng sheet Phase 2 (SD, USB-C, sạc, nút) nếu kiến trúc cho phép.

### L7.4 – Bring-up BGA (lõi)
Không nhìn thấy mối hàn: dựa vào kiểm tra điện (điện trở rail–GND, dòng khi cấp điện, boundary scan nếu hỗ trợ), X-ray (dịch
vụ của nhà máy). Bảng bring-up như Phase 2 Ch.12, thêm bước chuỗi boot từ flash ngoài.

## 5. Nâng cao
- **Mô phỏng SI cho MIPI** (eye diagram) bằng công cụ có mô hình IBIS-AMI/S-parameter.
- **Nhiệt**: SoC + NPU tỏa nhiệt nhiều hơn H7; vùng đồng, via nhiệt, có thể cần tản nhiệt.
- **EMC**: cáp MIPI dài là nguồn phát xạ.

## 6. Tự kiểm tra
1. BGA bước 0.5 mm: via thường (khoan 0.2 mm, pad 0.4 mm) có đặt được giữa 4 bi không? Tính.
2. Vì sao MIPI cần 100 Ω vi sai còn USB 2.0 là 90 Ω?
3. Không có flash trong, flash xSPI hỏng. Thiết bị có cứu được không, bằng cách nào?

## 7. Tài liệu
- DS + RM + AN hardware getting started STM32N6, user manual + schematic + layout dev kit.
- Tài liệu năng lực của nhà máy PCB/PCBA (HDI, via-in-pad, BGA).
- Video: **Robert Feranec** `BGA fanout`, **Phil's Lab** `6 layer PCB`, `MIPI CSI PCB layout`, **Zach Peterson** `HDI via in pad`.

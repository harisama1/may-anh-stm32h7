# Ch.00 – Vì sao STM32N6, và có thật sự cần không

> **Vì sao cần cho máy ảnh:** Nâng cấp phần cứng tốn kém (BGA, PCB 6 lớp, PCBA). Quyết định phải dựa vào **giới hạn đã đo
> được** trên H7, không phải vì chip mới "xịn hơn".
>
> **Cần học trước:** Phase 1–3 capstone · **Thời gian ước tính:** lõi 6 h · rộng thêm 4 h
>
> **Kết quả bàn giao:** Bảng "giới hạn H7 đo được → N6 giải quyết thế nào → cách kiểm chứng", lựa chọn nền tảng v2 có lý do, dev kit đã mua.

## 1. Mục tiêu
- Lập bảng giới hạn của máy ảnh H7 bằng **số đo** từ Phase 1–3.
- So sánh các nền tảng v2 (không chỉ N6), chọn có lập luận.
- Chuẩn bị tài liệu và dev kit.

## 2. Nguyên lý: nâng cấp theo nút thắt

| Nút thắt đo được ở H7 (điền số của bạn) | Nguồn số đo | N6 có gì [CHƯA KIỂM] |
|---|---|---|
| Chất lượng ảnh bị giới hạn bởi ISP của OV5640 / ISP phần mềm chậm | P3 Ch.01, Ch.06 | ISP phần cứng trong chip |
| Video chỉ MJPEG, file to | P1 Ch.11 | Bộ mã hoá H.264 phần cứng |
| AI chạy chậm (ms/suy luận) | P3 Ch.07–09 | NPU Neural-ART |
| Băng thông DCMI 8 bit | P1 Ch.06 | MIPI CSI-2 (cặp vi sai, nhanh hơn nhiều) |
| SIMD M7 hạn chế | P3 Ch.06 | Cortex-M55 + Helium (vector 128 bit) |
| Bảo mật boot phải tự làm bằng phần mềm | P1 Ch.13 | TrustZone-M + chuỗi boot bảo mật của ST |
| RAM trong nhỏ, phải có SDRAM | P2 Ch.04 | RAM trong lớn hơn nhiều (~4 MB) |

## 3. Các nền tảng v2 để so sánh

| Cách | Ví dụ | Ưu | Nhược | Bạn học được gì |
|---|---|---|---|---|
| A. Giữ H7, tối ưu thêm | H7 + OV5640 | Không tốn thêm | Chạm trần đã đo | Ít mới |
| B. H7 + cảm biến có ISP tốt hơn | H7 + module có ISP mạnh | Rẻ | Vẫn MJPEG, vẫn AI chậm | Ít mới |
| C. **STM32N6** | Dev kit STM32N6570-DK [CHƯA KIỂM tên] | ISP + MIPI + NPU + H.264 trong một MCU, vẫn là thế giới "bare-metal/RTOS" bạn đã quen | Mới, BGA, tài liệu đang hoàn thiện | MIPI, ISP, NPU, Helium, TrustZone, BGA 6 lớp |
| D. MPU/SoC chạy Linux (STM32MP2, Rockchip RV1106) | Luckfox Pico, board STM32MP2 | Hệ sinh thái camera Linux đầy đủ | Thế giới khác: Linux kernel, driver V4L2 | Liên hệ giáo trình Linux kernel/driver của bạn |
| E. SoC camera chuyên dụng | Chip camera hành trình | Rẻ, mạnh | Tài liệu đóng | Ít |

**Gợi ý:** C cho Phase 4 (đúng hướng đã chốt, liền mạch với Phase 1–3). D đáng làm như **dự án song song** để so sánh
MCU vs Linux, vì bạn đang học Linux kernel/driver.

## 4. Lab

### L0.1 – Bảng giới hạn H7 (lõi)
Điền bảng §2 bằng số đo thật + trích nhật ký. Mỗi dòng ghi "N6 cần đạt bao nhiêu để đáng nâng cấp".

### L0.2 – Chọn và mua dev kit (lõi)
Tìm dev kit STM32N6 chính hãng (có camera MIPI + màn hình), kiểm giá và đường mua về VN. Ghi rõ module camera đi kèm.

### L0.3 – Tải tài liệu (lõi)
Datasheet, reference manual, errata, user manual dev kit, schematic dev kit, tài liệu ISP và NPU, AN hardware getting
started. Ghi phiên bản vào `datasheets/README.md`.

### L0.4 – [Rộng] So sánh với Linux SoC
Đọc thông số một board Linux camera (Luckfox Pico RV1106 hoặc STM32MP2): ISP, NPU, H.264, giá. Viết ½ trang so sánh.

## 5. Tự kiểm tra
1. Nếu bảng giới hạn cho thấy H7 đã đủ mọi yêu cầu của bạn, Phase 4 còn ý nghĩa gì? (gợi ý: mục tiêu học)
2. Vì sao "RAM trong 4 MB" có thể giúp bỏ được SDRAM, và điều đó làm PCB đơn giản thế nào?

## 6. Tài liệu
- Trang sản phẩm STM32N6 của ST (datasheet, RM, errata, AN), user manual + schematic dev kit.
- Video: `STM32N6 introduction`, `STM32N6 Neural-ART`, kênh **STMicroelectronics**.

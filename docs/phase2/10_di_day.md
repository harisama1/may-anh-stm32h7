# Ch.10 – Đi dây: thứ tự, tín hiệu nhanh, nguồn, làm sạch, stitching via, DRC (gate G4)

> **Vì sao cần cho máy ảnh:** SDRAM, DCMI, SDMMC và nguồn xung cùng nằm trên một board nhỏ. Đi dây sai thứ tự hoặc
> cắt mặt GND là nguồn gốc của lỗi bộ nhớ ngẫu nhiên và ảnh nhiễu.
>
> **Cần học trước:** Ch.04 (ràng buộc), Ch.08 (stackup), Ch.09 (đặt xong) · **Thời gian ước tính:** lõi 16 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** Board đi dây 100%, DRC 0 lỗi / 0 cảnh báo / 0 chưa nối, báo cáo chiều dài nhóm SDRAM, ảnh từng lớp.

## 1. Mục tiêu

- Đi dây theo thứ tự ưu tiên, tôn trọng đường hồi.
- Cân chiều dài theo **ràng buộc đã tính** (Ch.04), không theo cảm tính.
- Quy trình cuối: đi dây → làm sạch hình học → **stitching via cuối cùng** → silkscreen → DRC 0/0/0.

## 2. Nguyên lý

### 2.1 Thứ tự đi dây
1. **Tín hiệu quan trọng, ngắn, ít đổi lớp**: SDRAM (clock trước), DCMI, SDMMC, USB D+/D−, thạch anh.
2. **Nguồn**: vòng dòng nóng nguồn xung (theo EVM), pour/dây nguồn đủ rộng (IPC-2221 theo dòng), decap.
3. Tín hiệu chậm: I2C, nút, LED, EN.
4. Pour GND toàn bộ, kiểm mặt GND liền dưới tín hiệu nhanh.
5. Làm sạch hình học: góc 45°, không gấp khúc thừa, bề rộng đều, không "mẩu vụn".
6. **Stitching via** (`kstitch`): lưới λ/10, hàng mép λ/20, via chuyển lớp đặt cạnh mọi via tín hiệu đổi lớp tham chiếu.
7. Silkscreen: tên linh kiện đọc được, đánh dấu chân 1, tên test point, logo/phiên bản.

### 2.2 Đổi lớp và via GND
Tín hiệu đổi từ L1 sang L4 thì mặt tham chiếu đổi từ L2 (GND) sang L3 (PWR). Dòng hồi phải "nhảy lớp" qua **via GND gần
nhất** (hoặc qua tụ nếu đổi sang mặt nguồn). Vì vậy đặt via GND sát via tín hiệu (TI: ≤ 200 mil, đối xứng; `kstitch`
chế độ transition).

### 2.3 Cân chiều dài
Ràng buộc từ Ch.04 L4.3 (đã tính ra biên rộng ở 100 MHz). Dùng công cụ **Tune length** của KiCad, uốn rắn (serpentine)
với biên độ ≥ 3× bề rộng, khoảng cách các khúc đủ lớn để không tự ghép nhiễu.

## 3. Các cách giải

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. **Đi tay toàn bộ** | Kỹ sư vẽ từng dây | Kiểm soát hoàn toàn, đẹp | Lâu | Tín hiệu nhanh, nguồn (**bắt buộc**) |
| B. `kroute` (Freerouting) toàn bộ | Router mê cung | Nhanh | Không route vi sai/cân chiều dài; kết quả khác mỗi lần chạy; đường gấp khúc | Thử đặt linh kiện (Ch.09) |
| C. **Lai**: tay cho nhóm quan trọng + khoá, router cho phần còn lại, rồi làm sạch | Tận dụng cả hai | Cần bước làm sạch (`refine_layout.py`) | **Dự án** |
| D. Interactive router của KiCad (push & shove) | Bán tự động | Nhanh hơn tay thuần | — | Dùng trong A |

## 4. Lab

### L10.1 – Nhóm SDRAM (lõi)
1. Netclass `SDRAM` (bề rộng 50 Ω theo Ch.08), đi trên L1 trên mặt GND L2.
2. SDCLK trước, ngắn nhất. Rồi dữ liệu, rồi địa chỉ/lệnh.
3. Báo cáo chiều dài (script hoặc KiCad) → so với ràng buộc Ch.04. **Đạt:** mọi nhóm trong ràng buộc.

### L10.2 – DCMI, SDMMC, USB, thạch anh (lõi)
DCMI ≤ chiều dài hợp lý, PCLK có điện trở nối tiếp gần nguồn phát. SDMMC: CLK có R nối tiếp gần MCU. USB: cặp vi sai 90 Ω,
đi song song, chênh chiều dài trong cặp nhỏ. Thạch anh: dây ngắn, vòng bảo vệ GND (nếu theo AN2867).

### L10.3 – Nguồn (lõi)
Theo EVM. Kiểm bề rộng mọi dây nguồn bằng `kroute` (IPC-2221 theo dòng). Via nguồn đủ số lượng cho dòng.

### L10.4 – Phần còn lại + làm sạch (lõi)
Router cho tín hiệu chậm (cách C), rồi làm sạch: góc 45°, kéo thẳng, bỏ mẩu vụn, đồng đều bề rộng. Kiểm lại chiều dài
SDRAM sau khi làm sạch (không được để công cụ làm sạch đụng vào nhóm đã cân).

### L10.5 – Stitching via cuối cùng (lõi)
`kstitch` các chế độ edge/grid/transition. Kiểm không đặt via vào vùng cấm (dưới thạch anh, dưới khe SD nếu cấm).

### L10.6 – DRC 0/0/0 + review (lõi, G4)
DRC: 0 lỗi, 0 cảnh báo, 0 chưa nối. Ảnh từng lớp. Checklist layout (philslab/feranec/zach + mục riêng: mặt GND dưới
SDRAM/DCMI không bị cắt, via GND cạnh via tín hiệu…). Gửi tôi review.

### L10.7 – [Rộng] So sánh 3 cách
Đi dây cùng khối camera theo A, B, C. So: tổng chiều dài, số via, thời gian, và **nhìn**.

## 5. Nâng cao
- **Mô phỏng SI sau layout** (IBIS) cho SDCLK.
- **Phân tích PDN** sau layout (trở kháng mặt nguồn).
- **Teardrop**, **thermal relief** cho pad nối pour (hàn tay dễ hơn).

## 6. Tự kiểm tra
1. Bạn kéo một dây nguồn 3V3 cắt ngang mặt GND L2 dài 20 mm ngay dưới nhóm DCMI. Điều gì xảy ra với dòng hồi của DCMI?
2. Vì sao bắn stitching via trước khi đi dây khiến đường dây gấp khúc?
3. Uốn rắn với khoảng cách các khúc quá sát gây gì?

## 7. Tài liệu
- `PCB_design_learning/guidelines/*`, README `kroute`, `kstitch`; TI SZZA009; TI high-speed layout guide (trong `kroute/refs`).
- Video: **Phil's Lab** `PCB routing tips`, `length matching`, **Robert Feranec** `routing high speed`, **Zach Peterson** `stitching vias`.

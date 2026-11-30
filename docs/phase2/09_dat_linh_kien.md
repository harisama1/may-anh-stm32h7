# Ch.09 – Đặt linh kiện

> **Vì sao cần cho máy ảnh:** Đặt tốt thì đi dây gần như tự chạy. Đặt kém thì board không đi dây được hoặc đi được mà
> nhiễu. Ở các board trước, bạn đã thấy cách đặt "đúng luật nhưng xấu" phải làm lại.
>
> **Cần học trước:** Ch.08 (khung + floorplan đã chọn) · **Thời gian ước tính:** lõi 12 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Board đã đặt xong, ảnh chụp từng khối, bảng kiểm luật đặt linh kiện, thử route sơ bộ không có chỗ kẹt.

## 1. Mục tiêu

- Đặt linh kiện theo **phương pháp khối** của bạn và theo luật của hãng cho từng IC.
- So sánh đặt tay với `kplace`/`kblock`, hiểu công cụ tối ưu cái gì và bỏ sót cái gì.

## 2. Nguyên lý

### 2.1 Thứ tự đặt (staged)
1. Cơ khí đã khoá (Ch.08).
2. MCU (tâm) → xoay để các nhóm chân hướng về khối đích (pin swap nếu cần, Feranec).
3. SDRAM sát MCU, các chân FMC "nhìn" nhau.
4. Nguồn: buck-boost theo **layout tham chiếu trong datasheet** (vòng dòng nóng nhỏ nhất), sạc, LDO.
5. Thạch anh sát chân OSC, không có dây khác bên dưới.
6. Decap: **mỗi tụ song song giữa chân nguồn và GND, sát chân, via GND ngay cạnh**.
7. Đầu nối đã khoá, ESD sát đầu nối.
8. Phần còn lại (điện trở kéo, LED, nút).

### 2.2 Phương pháp khối (của bạn)
1. Chia mọi linh kiện vào khối chức năng; đặt trong từng khối trước.
2. Trong khối: chân cùng net nhìn nhau; tụ decap song song giữa chân nguồn và GND.
3. Linh kiện nối hai khối: chân của mỗi phía hướng về khối đó.
4. **Chừa chỗ đi dây**: đặt mà sau đó cần thêm diện tích mới đi dây được là đặt hỏng.
Sau mỗi khối: **chụp hình và nhìn**. Chỉ kiểm luật thì không đủ.

### 2.3 Luật riêng cho khối nguồn xung
Vòng dòng nóng (tụ vào → khoá → cuộn cảm → tụ ra) phải nhỏ nhất, trên cùng một lớp, GND liền bên dưới. Nút
**SW** (chuyển mạch) nhỏ để giảm phát xạ. Đường **FB** (phản hồi) xa cuộn cảm. Theo TI SNVA021 + layout EVM.

## 3. Các cách giải

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. **Đặt tay theo khối** | Kỹ sư quyết định | Hiểu sâu, kết quả đẹp | Chậm | **Dự án (bắt buộc làm)** |
| B. `kplace` (simulated annealing + luật datasheet) | Tối ưu chiều dài dây (HPWL), số giao cắt, luật | Nhanh, khách quan theo số | Từng thua đặt tay ở RF/thạch anh; đôi khi "đúng mà xấu" | So sánh với A |
| C. `kblock` floorplan + đặt tay trong khối | Công cụ cho bố cục khối, người làm chi tiết | Kết hợp ưu điểm | — | Đáng thử |
| D. Đặt theo board tham chiếu (copy layout khối nguồn từ EVM) | Dùng kết quả đã đo của hãng | Nguồn xung chạy đúng ngay | Phải chỉnh cho vừa | **Khối nguồn** |

## 4. Lab

### L9.1 – Đặt từng khối (lõi)
Theo thứ tự §2.1. Sau mỗi khối: ảnh chụp 3D + 2D (lưu `phase2_pcb/docs/img/place_<khoi>.png`), ghi luật đã áp dụng
(trích nguồn).

### L9.2 – Bảng kiểm đặt linh kiện (lõi)
| Luật | Nguồn | ✓/✗ | Ghi chú |
|---|---|---|---|
| Decap ≤ ? mm từ chân, via GND cạnh | AN H7 / MT-101 | | |
| Thạch anh ≤ ? mm, không dây bên dưới | AN2867 | | |
| Vòng dòng nóng buck-boost theo EVM | Datasheet IC | | |
| SDRAM ≤ 20 mm | Ch.04 | | |
| ESD sát đầu nối | SLVA680 | | |
| Linh kiện cao không che FPC/khe SD | Cơ khí | | |
| (bổ sung từ philslab_rules, feranec_rules) | | | |

### L9.3 – Thử route sơ bộ (lõi)
Chạy `kroute` (Freerouting) **chỉ để thử**, không giữ kết quả: còn bao nhiêu net không đi được, chỗ nào tắc? Quay lại
chỉnh đặt. Lặp tới khi thử route gần 100%.

### L9.4 – [Rộng] So với kplace
Chạy `kplace` trên cùng board (khoá cơ khí + MCU), so HPWL, số giao cắt, số via khi route thử, và **nhìn bằng mắt**. Viết
nhận xét: công cụ giỏi ở đâu, kém ở đâu.

## 5. Nâng cao
- **Đặt hai mặt**: linh kiện mặt dưới (decap dưới MCU) có lợi về điện nhưng khó hàn tay. Cân nhắc.
- **Nhiệt**: IC sạc, buck-boost tỏa nhiệt. Thêm vùng đồng + via nhiệt theo datasheet.
- **Thiết kế cho hàn tay**: chừa khoảng cách cho mỏ hàn quanh LQFP144 và TSOP-54.

## 6. Tự kiểm tra
1. Tụ decap đặt cách chân 10 mm, via GND cách tụ 5 mm nữa. Vì sao tụ gần như vô dụng ở tần số cao?
2. Bạn xoay SDRAM 180° để chân dữ liệu "nhìn" MCU, nhưng chân địa chỉ giờ ở xa. Làm sao biết phương án nào tốt hơn?
3. Công cụ tự động cho HPWL nhỏ hơn đặt tay 20% nhưng bạn vẫn chọn đặt tay. Lập luận được không?

## 7. Tài liệu
- `PCB_design_learning/guidelines/philslab_rules.md`, `feranec_rules.md`, `layout_guidelines.md`; README của `kplace`, `kblock`.
- Layout EVM của IC nguồn; TI SNVA021.
- Video: **Robert Feranec** `component placement tips`, **Phil's Lab** `PCB component placement STM32`.

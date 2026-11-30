# Phase 2 – Thiết kế PCB máy ảnh: từ sơ đồ khối đến board chạy được

> Phase 2 biến đống module của Phase 1 thành **một board duy nhất** dùng STM32H723ZGT6 + SDRAM. Cách học giống Phase 1:
> mỗi quyết định có **bảng các cách làm**, cách nào hợp với dự án và **vì sao**, kèm bài thực hành để bạn **tự thử, tự đo**.
>
> Yêu cầu dự án: [../00_yeu_cau.md](../00_yeu_cau.md). Firmware và số đo đầu vào: [../phase1/README.md](../phase1/README.md).

## 1. Mục lục

| # | Chương | Nội dung chính | Gate liên quan |
|---|---|---|---|
| 00 | [00_quy_trinh_cong_cu.md](00_quy_trinh_cong_cu.md) | Quy trình thiết kế, KiCad 9, thư viện, các công cụ kplace/kroute/kstitch, cách tổ chức project | — |
| 01 | [01_kien_truc_phan_cung.md](01_kien_truc_phan_cung.md) | Sơ đồ khối, cây nguồn, ngân sách dòng/chân/băng thông, chốt pin map LQFP144 | G1, G2 |
| 02 | [02_nguon_dien.md](02_nguon_dien.md) | USB-C vào, bảo vệ, sạc pin, power-path, buck-boost 3V3, LDO camera, bật/tắt mềm, đo pin | G2 |
| 03 | [03_mcu_loi.md](03_mcu_loi.md) | Chân nguồn H723, VCAP, decoupling, thạch anh, reset/boot, debug | G3 |
| 04 | [04_bo_nho_ngoai.md](04_bo_nho_ngoai.md) | SDRAM vs HyperRAM vs PSRAM, flash ngoài, ràng buộc layout | G3 |
| 05 | [05_camera_va_lcd.md](05_camera_va_lcd.md) | Đầu nối camera, mức logic DVP, LDO camera, LCD 8080, đèn nền | G3 |
| 06 | [06_the_sd_usb_nut.md](06_the_sd_usb_nut.md) | Khe SD, USB-C dữ liệu + ESD, nút, LED, pin RTC | G3 |
| 07 | [07_kiem_chung_schematic.md](07_kiem_chung_schematic.md) | Bảng tính, ERC, so sánh net, mô phỏng SPICE, checklist review, BOM mua ở VN | **G3** |
| 08 | [08_stackup_va_khung_board.md](08_stackup_va_khung_board.md) | Chọn số lớp và stackup, trở kháng, khung cơ khí tạm, floorplan khối | — |
| 09 | [09_dat_linh_kien.md](09_dat_linh_kien.md) | Đặt linh kiện theo khối, decap, thạch anh, nguồn xung, công cụ kplace/kblock | — |
| 10 | [10_di_day.md](10_di_day.md) | Thứ tự đi dây, SDRAM/DCMI/USB, cân chiều dài, đường hồi, làm sạch, stitching via cuối cùng, DRC 0/0/0 | **G4** |
| 11 | [11_san_xuat_va_han.md](11_san_xuat_va_han.md) | File sản xuất, DFM, đặt mạch, 5 cách lắp ráp, hàn LQFP144/TSOP-54 | G4 |
| 12 | [12_bring_up.md](12_bring_up.md) | Cấp điện lần đầu từng bước, test SDRAM, chạy lại firmware Phase 1 | **G5** |
| 13 | [13_do_kiem_va_rev_b.md](13_do_kiem_va_rev_b.md) | Đo nguồn, nhiệt, dòng; so với Phase 1; danh sách lỗi; rev B | — |
| 14 | [14_capstone_phase2.md](14_capstone_phase2.md) | Bài tập lớn Phase 2 + thang kiểm chứng 4 bậc | Toàn bộ |

Thuật ngữ dùng chung: [../phase1/thuat_ngu.md](../phase1/thuat_ngu.md), phần PCB bổ sung ở cuối [00_quy_trinh_cong_cu.md](00_quy_trinh_cong_cu.md).

## 2. Phase 2 chạy song song với Phase 1 thế nào

![Số liệu Phase 1 mở các gate của Phase 2](../img/p2-gate.drawio.png)

Trong lúc chờ số đo từ Phase 1, bạn vẫn làm được: Ch.00, phần nguyên lý của mọi chương, chọn linh kiện, vẽ các khối
không phụ thuộc số đo (MCU lõi, USB, SD).

## 3. Thời gian

Không giới hạn. Ước tính để bạn tự lên kế hoạch: **lõi ~120 h**, mỗi chương ghi số giờ riêng. Cộng thêm thời gian chờ
mạch về (1–3 tuần) và chờ linh kiện.

## 4. Nguyên tắc riêng của Phase 2 (rút từ các board trước của bạn)

1. **Bằng chứng từ hãng**: mỗi mạch con (nguồn, USB, thạch anh, SDRAM…) phải có nguồn là datasheet, app note, hoặc
   board tham chiếu của hãng có công bố kết quả đo. Mạch hobby chỉ dùng làm bài tập tìm lỗi.
2. **Linh kiện mua được ở Việt Nam**: kiểm trên CXT (`linhkien.cxtvn.com`) trước, footprint theo đúng gói đang có hàng.
   Điện trở/tụ 0603 dùng pad loại HandSolder.
3. **Khung cơ khí trước, rồi khối, rồi chi tiết** (Phil's Lab + Feranec): lỗ vít, góc bo tròn, đầu nối ở mép, khoá lại,
   rồi mới đặt linh kiện. Quy tắc đầy đủ ở `~/workspace/PCB_design_learning/guidelines/`.
4. **Đặt theo khối** (cách của bạn): chia khối trước; trong khối, chân cùng net nhìn nhau; tụ decap nằm song song giữa
   chân nguồn và GND; chừa chỗ đi dây.
5. **Đi dây xong, làm sạch hình học, rồi mới bắn stitching via**. DRC phải 0 lỗi, 0 cảnh báo, 0 chưa nối.
6. **Thang kiểm chứng 4 bậc** cho mọi khối: tính tay → ERC/review → mô phỏng SPICE → bảng đo trên board thật.

## 5. Công cụ đã có trong `~/workspace/PCB_design_learning/`

| Công cụ | Làm gì | Chương |
|---|---|---|
| `guidelines/philslab_rules.md`, `feranec_rules.md`, `zach_altium_rules.md`, `layout_guidelines.md`, `references_index.md` | Luật schematic, đặt linh kiện, layout có trích nguồn | 03–10 |
| `tools/kblock` | Đặt linh kiện theo khối (floorplan) | 09 |
| `tools/kplace` | Đặt linh kiện tự động (simulated annealing) + luật datasheet | 09 |
| `tools/kroute` | Sinh luật IPC-2221, đi dây tự động bằng Freerouting | 10 |
| `tools/kstitch` | Stitching via theo công thức (λ/10, λ/20, ≤ λ/8) | 10 |
| `tools/kpanel` | Ghép panel | 11 |
| `zigbee_smart_home/tools/cxt.py`, `refine_layout.py` | Tra hàng CXT; làm sạch đường dây sau khi route | 07, 10 |

Phase 2 dùng các công cụ này như **một trong các cách** để so sánh với làm tay. Bạn phải tự làm tay ít nhất một lần
cho mỗi bước, để hiểu công cụ đang tối ưu cái gì.

## 6. Board tham chiếu của hãng nên tải về

| Board | Vì sao | Ghi chú |
|---|---|---|
| **NUCLEO-H723ZG** | Đúng chip H723ZG (LQFP144): nguồn, decoupling, thạch anh, USB | Schematic tải ở trang sản phẩm ST [CHƯA KIỂM mã MB] |
| **STM32H735G-DK** | Cùng họ H72x/73x (chung RM0468): HyperRAM qua OCTOSPI, LCD, SD, USB | [CHƯA KIỂM] chi tiết |
| **STM32H7B3I-DK** hoặc **STM32H747I-DISCO** | Có đầu nối camera DCMI của ST | Tham chiếu mạch camera |
| EVM của TI cho IC nguồn bạn chọn (sạc, buck-boost) | Layout nguồn xung đã đo | Ch.02 |
| Board tham chiếu Winbond/ISSI cho SDRAM (nếu có) hoặc app note layout SDRAM | Ràng buộc layout | Ch.04 |

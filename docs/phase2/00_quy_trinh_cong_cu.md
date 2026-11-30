# Ch.00 – Quy trình thiết kế PCB, công cụ và tổ chức project

> **Vì sao cần cho máy ảnh:** Board này có khoảng 150–200 linh kiện, 4 lớp, SDRAM và nhiều nguồn. Không có quy trình
> rõ ràng thì rất dễ sai một chân mà chỉ phát hiện khi mạch đã về.
>
> **Cần học trước:** Phase 1 Ch.00 (pin map) · **Thời gian ước tính:** lõi 4 h · rộng thêm 6 h
>
> **Kết quả bàn giao:** Project KiCad trống có cấu trúc chuẩn, thư viện riêng, file luật, checklist quy trình.

## 1. Mục tiêu

- Biết đầy đủ các bước từ ý tưởng tới board chạy, và **sản phẩm trung gian** của mỗi bước.
- So sánh các cách vẽ schematic (tay, phân cấp, sinh bằng script) và các cách quản lý thư viện.
- Dựng project KiCad 9 cho máy ảnh với cấu trúc, quy ước đặt tên, quản lý phiên bản.

## 2. Nguyên lý

### 2.1 Quy trình (mỗi bước có cổng kiểm tra riêng)

![Quy trình thiết kế PCB và các gate](../img/p2-quy-trinh.drawio.png)

Lỗi càng phát hiện muộn càng đắt: sửa trên schematic mất 1 phút, trên layout 1 giờ, trên board thật là dây câu + vài
tuần chờ rev mới.

### 2.2 Các file trong một project KiCad
- `.kicad_pro` (cấu hình, netclass), `.kicad_sch` (schematic, có thể nhiều sheet), `.kicad_pcb` (layout),
  `.kicad_dru` (luật DRC tuỳ chỉnh), `sym-lib-table` / `fp-lib-table` (thư viện riêng của project).
- Mỗi linh kiện cần: **symbol** (ký hiệu), **footprint** (hình hàn), tuỳ chọn **mô hình 3D**, và các trường thông tin
  (MPN – mã nhà sản xuất, nhà cung cấp, link datasheet).

### 2.3 Nguồn footprint đáng tin
Theo thứ tự: bản vẽ "recommended land pattern" trong datasheet → chuẩn IPC-7351 (máy tính footprint của KiCad) → thư viện
KiCad chính thức → thư viện tải về (SnapEDA, Ultra Librarian) **phải kiểm lại với datasheet**.
⚑ Lỗi footprint (sai pitch, sai thứ tự chân, nhìn từ trên vs từ dưới) là nguyên nhân số 1 khiến board đầu tiên hỏng.

## 3. Các cách giải

### 3.1 Cách vẽ schematic

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Một sheet phẳng | Tất cả trên một trang | Nhanh với board nhỏ | Board 150+ linh kiện rất rối | Board < 30 linh kiện |
| B. **Nhiều sheet phân cấp** (hierarchical) | Mỗi khối một sheet, nối bằng hierarchical label | Dễ đọc, dễ review từng khối, tái dùng khối | Phải quản lý nhãn | **Dự án** |
| C. Sinh schematic bằng script (`design.py` như đồng hồ sức khoẻ) | Mô tả linh kiện/net bằng Python, script vẽ | Không lệch giữa BOM/schematic/báo cáo, kiểm tự động | Bố cục phải làm tay cho đẹp; mất công viết script | Khi muốn kiểm chứng tự động mạnh |
| D. [DỰ ÁN KHÁC] Mô tả mạch bằng code (SKiDL, atopile) | Mạch là code, có kiểu dữ liệu | Tái dùng như phần mềm | Hệ sinh thái nhỏ | Thiết kế lặp lại nhiều biến thể |

**Chọn:** B, vẽ tay trong KiCad để luyện đọc/vẽ schematic như người làm nghề. Làm thêm C cho **một khối** (ví dụ nguồn)
để so sánh, vì bạn đã có kinh nghiệm với cách này ở đồng hồ sức khoẻ.

### 3.2 Quản lý thư viện

| Cách | Ưu | Nhược |
|---|---|---|
| Dùng thẳng thư viện KiCad chuẩn | Có sẵn, đã review | Thiếu nhiều IC; không có trường MPN/CXT |
| **Thư viện riêng của project** (copy symbol/footprint vào project) | Project tự chứa, không hỏng khi KiCad cập nhật | Phải tự duy trì |
| Thư viện chung cá nhân (`HW_IC` 352 part đã có) | Tái dùng giữa các dự án | Sửa một chỗ ảnh hưởng nhiều project |

**Chọn:** lấy từ `HW_IC` nếu có, **copy vào thư viện riêng của project** rồi kiểm lại với datasheet.

### 3.3 Quản lý phiên bản
Git cho mọi file KiCad (là text). Tag theo mốc: `p2-sch-review` (G3), `p2-rev-a-order` (G4). Không commit file backup
và cache. Ghi rõ commit nào đã gửi đi sản xuất.

## 4. Lab

### L0.1 – Dựng project (lõi)
1. Tạo `phase2_pcb/camera_main/` với KiCad 9. Sheet gốc + các sheet con: `power`, `mcu`, `memory`, `camera`, `lcd`,
   `storage_usb`, `ui`.
2. Tạo thư viện riêng `MayAnh.kicad_sym` + `MayAnh.pretty`.
3. Đặt quy ước: tên net viết hoa (`VBAT`, `3V3`, `CAM_AVDD_2V8`), tiền tố theo khối (`DCMI_D0`, `FMC_A0`, `SD_CMD`).
4. Thêm các trường cho mọi linh kiện: `MPN`, `Manufacturer`, `CXT_link`, `Datasheet`, `Why` (vì sao chọn), `Source`
   (trang datasheet làm căn cứ).

### L0.2 – Kiểm một footprint từ đầu (lõi)
Chọn footprint **USB-C 16 chân** bạn sẽ mua. Tự vẽ lại từ bản vẽ trong datasheet (kích thước pad, lỗ chân đế), so với
footprint có sẵn. Ghi mọi khác biệt.

### L0.3 – Thử cách C cho một khối (rộng)
Mô tả khối LDO camera bằng script Python (danh sách linh kiện + net), sinh netlist hoặc schematic, so sánh với bản vẽ tay.

## 5. Nâng cao
- **Variant** trong KiCad (một schematic, nhiều cấu hình lắp: có/không SDRAM).
- **Design rule** theo netclass và theo vùng (`.kicad_dru`), sinh bằng `kroute` từ bảng IPC.
- **CI cho phần cứng**: GitHub Actions chạy `kicad-cli sch erc` + `kicad-cli pcb drc` mỗi lần push.

## 6. Tự kiểm tra
1. Footprint SOT-23 của bạn có thứ tự chân 1-2-3 khác datasheet của transistor đang mua. ERC có báo không? DRC có báo không? Phát hiện bằng cách nào?
2. Vì sao nên lưu thư viện trong project thay vì chỉ trỏ tới thư viện chung?
3. Ba thông tin nào trên linh kiện giúp bạn làm báo cáo và mua hàng nhanh nhất về sau?

## 7. Tài liệu
- KiCad 9 documentation (Schematic Editor, PCB Editor, `kicad-cli`).
- IPC-7351 (land pattern), có trong `PCB_design_learning/tools/kroute/refs/`.
- Video: **Phil's Lab** `KiCad STM32 PCB design` (trọn bộ), **Robert Feranec / FEDEVEL** `hardware design process`.

## Phụ lục: thuật ngữ PCB
| Thuật ngữ | Nghĩa |
|---|---|
| Footprint / land pattern | Hình các pad hàn của linh kiện trên PCB |
| Netlist | Danh sách mọi kết nối giữa các chân |
| ERC / DRC | Kiểm lỗi điện trên schematic / kiểm luật hình học trên layout |
| Stackup | Thứ tự và độ dày các lớp đồng, lớp cách điện |
| Pour / plane | Vùng đồng lớn nối vào một net (thường GND) |
| Via / stitching via | Lỗ nối giữa các lớp / via nối các vùng GND với nhau dày đặc |
| Decap (decoupling capacitor) | Tụ đặt sát chân nguồn IC để cấp dòng tức thời |
| Return path (đường hồi) | Đường dòng điện quay về nguồn, thường chạy ngay dưới đường tín hiệu trên lớp GND |
| Length matching | Làm các đường cùng nhóm dài bằng nhau để tín hiệu tới cùng lúc |
| Impedance (trở kháng) | Đặc tính của đường dây tốc độ cao, phụ thuộc bề rộng và stackup |
| Courtyard | Vùng chiếm chỗ của linh kiện, không được chồng nhau |
| DFM | Thiết kế sao cho nhà máy sản xuất được, rẻ, ít lỗi |
| Gerber / drill / pick-and-place | File gửi nhà máy: hình các lớp / lỗ khoan / toạ độ linh kiện |
| Bring-up | Cấp điện và cho từng khối chạy lần đầu |
| Rev A / Rev B | Phiên bản board thứ nhất / thứ hai |

# Ch.01 – Thu thập bằng chứng trong lúc làm

> **Vì sao quan trọng nhất:** Báo cáo chỉ tốt bằng dữ liệu bạn giữ lại. Sau 6 tháng bạn sẽ không nhớ vì sao chọn
> SDRAM chạy 110 MHz, cũng không nhớ con số 47 ms đo trong điều kiện nào. Chương này là việc **làm ngay từ lab đầu tiên**.
>
> **Thời gian:** thiết lập 1–2 h; sau đó 15–30 phút mỗi lab.

## 1. Năm loại bằng chứng

| Loại | Ví dụ | Lưu ở đâu | Định dạng |
|---|---|---|---|
| **Nhật ký lab** | Mục đích, cách làm, kết quả, bài học | `phase1_module/nhat_ky/chXX.md` (tương tự cho phase khác) | Markdown theo mẫu |
| **Số đo thô** | Từng mẫu độ trễ ghi thẻ, log AE từng frame | `nhat_ky/data/<lab>.csv` | CSV, có dòng tiêu đề và đơn vị |
| **Hình ảnh** | Ảnh logic analyzer, ảnh board, ảnh chụp từ máy ảnh, ảnh màn hình | `nhat_ky/img/<lab>_<mô tả>.png` | PNG/JPG, tên có ý nghĩa |
| **Phiên bản** | Commit firmware/PCB tại lúc đo | Ghi trong nhật ký | `git rev-parse --short HEAD` |
| **Nguồn trích dẫn** | Tài liệu hãng đã dùng | `datasheets/README.md` + trong nhật ký | Tên tài liệu, phiên bản, mục, trang |

## 2. Nguyên tắc ghi nhật ký

1. **Ghi ngay khi làm**, không ghi lại sau. Ghi cả thất bại: phần "đã thử mà không được" thường có giá trị nhất.
2. **Dự đoán trước khi đo** ("tôi nghĩ sẽ là X vì Y"), rồi so với kết quả. Đây vừa là cách học, vừa là chất liệu báo cáo.
3. **Ghi điều kiện đo**: clock, cache, nhiệt độ phòng, nguồn cấp, phiên bản thẻ SD, ánh sáng (với ảnh).
4. **Không sửa số đo cũ.** Đo lại thì ghi thêm dòng mới, ghi vì sao đo lại.
5. **Mọi quyết định có một dòng "vì sao"** và dẫn tới số đo hoặc tài liệu.

Mẫu một mục: `~/workspace/may_anh/mau/nhat_ky_mau.md`.

## 3. Các cách lưu và quản lý

| Cách | Ưu | Nhược | Gợi ý |
|---|---|---|---|
| A. **Markdown trong repo git** | Có lịch sử, đi kèm code, viết nhanh trong VS Code | Ảnh làm repo nặng | **Chính** |
| B. Sổ giấy | Nhanh khi đang hàn/đo | Không tìm kiếm được | Ghi tạm, chép vào A cuối ngày |
| C. Notebook Jupyter | Số liệu + đồ thị + giải thích chung một chỗ | Khó review diff | Phase 3 (thuật toán) |
| D. Công cụ ghi chú (Notion, Obsidian) | Tiện | Tách khỏi code, khó tái lập | Không dùng làm bản chính |

**Quản lý ảnh/dữ liệu lớn:** ảnh > 1 MB nên nén (PNG tối ưu, JPG 85%). Dữ liệu lớn (video, bộ ảnh thử) để ngoài git
hoặc dùng Git LFS, và ghi trong nhật ký nơi lưu.

## 4. Đặt tên và tổ chức

```
phase1_module/nhat_ky/
  ch08.md                       # mọi lab của chương 8
  data/l8_3_ghi_tho_32k.csv     # l<chương>_<lab>_<mô tả>.csv
  img/l8_3_histogram.png
  scripts/plot_l8_3.py          # script vẽ đồ thị từ CSV (để vẽ lại được)
```

**Quy tắc vàng:** mọi đồ thị trong báo cáo phải vẽ lại được bằng một lệnh, từ CSV trong repo.

## 5. Lab

### LB.1 – Thiết lập (làm trước lab đầu tiên của Phase 1)
1. Tạo thư mục nhật ký theo §4 cho Phase 1.
2. Copy `mau/nhat_ky_mau.md`. Viết thử mục cho L0.1 (thu thập tài liệu board).
3. Tạo `datasheets/README.md` với bảng: tên file, tài liệu, phiên bản/ngày, nguồn tải.

### LB.2 – Script đo → CSV → đồ thị
Với lab đo đầu tiên có số liệu (ví dụ L4.1 đo dội phím): firmware in CSV qua UART → script Python lưu file → script vẽ
histogram → ảnh trong `img/`. Từ nay mọi lab đo đều theo khuôn này.

## 6. Tự kiểm tra
1. Ba tháng sau bạn thấy trong nhật ký "ghi thẻ max 310 ms". Bạn cần những thông tin gì đi kèm để còn tin và dùng được con số này?
2. Vì sao nên ghi dự đoán trước khi đo?
3. Một đồ thị trong báo cáo không có CSV gốc. Rủi ro là gì khi có người hỏi lại?

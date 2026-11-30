# Ch.02 – Chuyển firmware máy ảnh sang STM32N6

> **Vì sao cần cho máy ảnh:** Đây là bài kiểm tra kiến trúc phần mềm của Phase 1. Nếu đã tách logic khỏi phần cứng tốt
> (active object, driver qua interface), việc chuyển chủ yếu là viết lại driver. Nếu không, phải viết lại gần hết.
>
> **Cần học trước:** Ch.01, Phase 1 Ch.09, Ch.15 · **Thời gian ước tính:** lõi 15 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Firmware v2 trên dev kit: UI, nút, thẻ SD, USB MSC/CDC, màn hình. Camera ở Ch.03. Bảng "giữ nguyên / sửa / viết lại".

## 1. Mục tiêu
- Đo chất lượng kiến trúc Phase 1 bằng số dòng code phải đổi.
- Xây lớp trừu tượng phần cứng (HAL của riêng bạn) cho hai nền tảng.

## 2. Nguyên lý: phân tầng
```
Ứng dụng (statechart, chế độ chụp, UI)        ← giữ nguyên
Dịch vụ (lưu trữ, AVI/MP4 writer, log, cấu hình) ← giữ nguyên phần lớn
Lớp trừu tượng: camera_if, display_if, storage_if, input_if, power_if  ← giao diện giữ, cài đặt viết lại
Driver/HAL của ST cho từng chip                 ← viết lại
```

## 3. Các cách chuyển
| Cách | Ưu | Nhược |
|---|---|---|
| A. Sao chép rồi sửa trực tiếp (hai nhánh code) | Nhanh lúc đầu | Hai bản sửa lỗi lệch nhau |
| B. **Một repo, lớp trừu tượng + thư mục `ports/h7`, `ports/n6`** | Logic chung một bản, test chung | Phải thiết kế giao diện cẩn thận |
| C. Dùng RTOS/framework trừu tượng sẵn (Zephyr) | Driver có sẵn cho nhiều chip | Hỗ trợ N6 và camera có thể chưa đủ [CHƯA KIỂM] |

**Chọn B.**

## 4. Lab

### L2.1 – Kiểm kê (lõi)
Liệt kê mọi file Phase 1, phân loại: giữ / sửa / viết lại. Ước lượng % dòng code.

### L2.2 – Tách lớp trừu tượng trên H7 trước (lõi)
Refactor firmware H7 theo §2 **trước khi** đụng N6. Chạy lại toàn bộ test Phase 1 (T1–T17): phải đạt như cũ.

### L2.3 – Port N6 (lõi)
Viết `ports/n6`: nút, LCD của dev kit, thẻ SD, USB (có thể là High-Speed nếu có PHY [CHƯA KIỂM]: đo lại tốc độ MSC so với
FS ở Phase 1). Unit test chạy chung cho cả hai port.

### L2.4 – Đo
Bảng: số dòng thay đổi thực tế vs ước lượng L2.1; tốc độ MSC; thời gian khởi động.

## 5. Tự kiểm tra
1. Driver thẻ SD của bạn gọi thẳng HAL H7 ở 15 chỗ trong lớp ứng dụng. Chi phí port là gì? Sửa kiến trúc thế nào?
2. Vì sao nên refactor trên H7 và chạy lại test trước khi port?

## 6. Tài liệu
- Phase 1 Ch.09, Ch.15; user manual dev kit (ngoại vi trên board).
- Sách: James Grenning *TDD for Embedded C* (phần thiết kế giao diện phần cứng).
- Video: `hardware abstraction layer design embedded`, Samek `embedded software architecture`.

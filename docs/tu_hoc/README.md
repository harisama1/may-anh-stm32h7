# Tự học: từ board trống tới nạp code qua UART và USB

27 mục, mỗi mục khoảng 1 giờ, chia làm 5 phần. Làm lần lượt từ trên xuống; mỗi phần kết thúc bằng một bài tổng kết.

| Phần | Kết quả | Số mục |
|---|---|---|
| [S1. Board và ST-Link](S1-board-va-st-link.md) | Làm chủ đường nối máy tính với chip. Cả phần này chưa cần viết chương trình C nào. | 5 |
| [S2. Từ file C tới chương trình trong chip](S2-tu-c-toi-chip.md) | Tự dựng chương trình từ thư mục trống, hiểu từng byte nằm ở đâu. Bootloader sau này dùng đúng kiến thức này. | 6 |
| [S3. GPIO và thời gian](S3-gpio-va-thoi-gian.md) | Nửa đầu của B0: LED nháy đúng 2 Hz, và chứng minh được bằng phép đo. | 5 |
| [S4. UART](S4-uart.md) | Nửa sau của B0: chip nói chuyện được với máy tính. Cũng là đường dây dùng để nạp code ở S5. | 5 |
| [S5. Khởi động và nạp code không cần ST-Link](S5-boot-va-nap.md) | Mục tiêu ban đầu của bạn: nạp qua UART và USB. | 6 |

## Một buổi học

1. Đọc đúng các trang được ghi.
2. Làm bài thực hành.
3. Viết dự đoán vào `notes.md`, rồi mới chạy bài cơ chế. Đoán sai không sao, miễn là giải thích được.
4. Nhắn "review S1.2" (thay bằng số mục). Mentor hỏi 2–3 câu về cơ chế rồi xem bài làm.
5. Sửa, commit, push.

Kẹt ở đâu thì hỏi, nhắn "gợi ý S1.2". Mục nào làm quá 90 phút thì báo để chia nhỏ.

## Tài liệu

- **RM0433**, **DS12556**, **AN2606**, **AN3155**, **AN3156**: file PDF trong `datasheets/`. Số trang ở đây trùng với số trang PDF.
- Các trang web và bản nháp chuẩn C đều đọc miễn phí.

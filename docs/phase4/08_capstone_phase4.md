# Ch.08 – Bài tập lớn Phase 4: máy ảnh v2 + so sánh H7 vs N6

> Bài tập lớn cuối dự án: máy ảnh v2 hoàn chỉnh trên STM32N6 và một **bảng so sánh có số đo** với v1 (H7). Bảng này là
> phần giá trị nhất của báo cáo tổng kết.

## 1. Đặc tả v2

| ID | Yêu cầu | Chương |
|---|---|---|
| V1 | Ảnh từ cảm biến MIPI qua ISP phần cứng, 3A chạy được (ST hoặc của bạn) | Ch.03 |
| V2 | Video H.264 ≥ 720p30 (mục tiêu 1080p30) [CHƯA KIỂM khả năng encoder], MP4 chịu mất điện | Ch.04 |
| V3 | Phát hiện mặt + nhận diện cảnh mỗi frame trên NPU | Ch.05 |
| V4 | Secure boot + cập nhật firmware có chữ ký, ở trạng thái còn cứu được | Ch.06 |
| V5 | Firmware dùng chung lớp ứng dụng với v1 | Ch.02 |
| V6 | Board v2 (carrier hoặc chip-down) qua thang kiểm chứng 4 bậc | Ch.07 |
| V7 | ≥ 2 h quay bằng pin (hoặc ghi rõ lý do không đạt + số đo) | Ch.07 + Phase 2 Ch.13 |

## 2. Thang kiểm chứng
- **Phần cứng**: như Phase 2 Ch.14 (tính → ERC/review → mô phỏng → đo), thêm kiểm tra BGA (X-ray/điện).
- **Thuật toán/AI**: như Phase 3 Ch.10 (tham chiếu PC → unit test → thực tế R1–R9).
- **Bảo mật**: bảng mối đe doạ Ch.06 L6.4, mỗi dòng có cách thử.

## 3. Bảng so sánh v1 (H7) vs v2 (N6), phần chính của báo cáo

| Tiêu chí | v1 H7 (số đo) | v2 N6 (số đo) | Ghi chú |
|---|---|---|---|
| Độ phân giải/fps video | | | |
| Dung lượng file / phút | | | MJPEG vs H.264 |
| Chất lượng ảnh (ΔE, MTF50, nhiễu ảnh tối) | | | |
| AE/AWB/AF: thời gian hội tụ | | | |
| Phát hiện mặt: ms, fps | | | |
| Nhận diện cảnh: ms | | | |
| Dòng khi quay, thời gian pin | | | |
| Thời gian khởi động | | | |
| Số lớp PCB, số linh kiện, giá BOM | | | |
| Hàn tay được? | Có | Không | |
| Thời gian phát triển (giờ) | | | Từ nhật ký |
| Bảo mật | Chữ ký phần mềm | TrustZone + secure boot | |

## 4. Bàn giao
- Repo: `ports/h7`, `ports/n6`, lớp ứng dụng chung; PCB v2; bảng so sánh; nhật ký.
- Báo cáo tổng kết dự án (theo hướng dẫn viết báo cáo).

## 5. Tự đánh giá cuối dự án
1. Nếu làm lại từ đầu, bạn có chọn đi H7 trước rồi N6 không, hay vào thẳng N6? Lập luận bằng những gì đã học được ở H7.
2. Ba kiến thức "nền" (từ Phase 1) dùng nhiều nhất ở Phase 4.
3. Kỹ năng nào bạn giờ có thể dạy lại người khác? Đó là dấu hiệu đã làm chủ.

# Ch.02 – Tự động phơi sáng (AE)

> **Vì sao cần cho máy ảnh:** Ảnh quá sáng hay quá tối là lỗi người dùng thấy đầu tiên. AE là một **vòng điều khiển**
> thật: đo → so mục tiêu → chỉnh thời gian phơi sáng và độ khuếch đại → đo lại.
>
> **Cần học trước:** Ch.00–01, Phase 1 Ch.05 (thanh ghi exposure/gain OV5640) · **Thời gian ước tính:** lõi 12 h · rộng thêm 10 h
>
> **Kết quả bàn giao:** AE tự viết thay AE của cảm biến, bảng so sánh 6 cách đo sáng, đồ thị hội tụ.

## 1. Mục tiêu
- Hiểu tam giác phơi sáng trên máy ảnh không có khẩu độ: **thời gian phơi sáng** và **gain**.
- Cài 6 cách đo sáng, 3 bộ điều khiển; đo tốc độ hội tụ, vọt lố (overshoot), dao động.
- Xử lý nhấp nháy đèn (flicker 50 Hz).

## 2. Nguyên lý

### 2.1 Phơi sáng
- Độ sáng ảnh (tuyến tính) ∝ **ánh sáng × thời gian phơi sáng × gain**. Ống kính OV5640 khẩu độ cố định.
- Tăng thời gian: ít nhiễu nhưng **nhoè chuyển động**, giới hạn bởi fps (≤ 1/fps).
- Tăng gain: không nhoè nhưng **tăng nhiễu**.
- Chiến lược thường dùng: tăng thời gian trước tới ngưỡng chống nhoè (ví dụ 1/60 s), rồi mới tăng gain.

### 2.2 Làm việc trong miền log
Mắt và độ sáng cảnh trải nhiều bậc (EV, mỗi bậc gấp đôi). Điều khiển trong **miền log2** cho đáp ứng đều: sai số
`e = log2(mục_tiêu) − log2(đo_được)`, đổi phơi sáng theo `2^(k·e)`.

### 2.3 Chống nhấp nháy
Đèn điện lưới 50 Hz nhấp nháy 100 Hz. Thời gian phơi sáng là **bội số của 10 ms** thì mỗi dòng nhận cùng lượng sáng →
hết sọc. (OV5640 có chế độ banding; bạn tự làm lại logic này.)

## 3. Các cách giải

### 3.1 Đo sáng (metering)
| Cách | Nguyên lý | Ưu | Nhược |
|---|---|---|---|
| A. Trung bình toàn ảnh | Mean luminance | Đơn giản | Ngược sáng → chủ thể tối |
| B. Trọng số trung tâm | Trọng số cao ở giữa | Hợp chủ thể ở giữa | Chủ thể lệch thì sai |
| C. Spot (điểm) | Chỉ vùng nhỏ giữa | Chính xác cho chủ thể | Nhạy vị trí |
| D. **Ma trận/vùng (zone)** | Chia lưới, trọng số theo luật (bầu trời sáng thì giảm trọng số…) | Cân bằng tốt | Phải chỉnh luật |
| E. Theo histogram | Đặt mục tiêu cho phân vị (ví dụ 99% pixel không cháy) | Tránh cháy sáng | Ảnh có thể tối |
| F. Ưu tiên khuôn mặt (Ch.09) | Đo trên vùng mặt | Chân dung đúng sáng | Cần detector |

### 3.2 Bộ điều khiển
| Cách | Mô tả | Hành vi |
|---|---|---|
| A. Bước cố định | Sai số > ngưỡng thì tăng/giảm một nấc | Chậm, có thể dao động |
| B. **P trong miền log** | Bước tỉ lệ với sai số | Nhanh, ít dao động nếu k < 1 |
| C. PI + vùng chết + giới hạn tốc độ | Thêm tích phân và chống "hunting" | Mượt cho video |
| D. Một bước (one-shot) | Tính thẳng phơi sáng cần (vì quan hệ tuyến tính) | Nhanh nhất; sai nếu bão hoà |

Lưu ý **trễ**: chỉnh thanh ghi thì có hiệu lực sau 1–2 frame. Đây là hệ có trễ: hệ số lớn sẽ dao động (liên hệ
`Control_learning`).

## 4. Lab

### L2.1 – Điều khiển tay (lõi)
Tắt AEC/AGC của OV5640, ghi exposure/gain tay qua shell CDC. Lập bảng: giá trị thanh ghi → độ sáng trung bình (đo trên ảnh
thẻ xám). Kiểm tra tính tuyến tính, tìm điểm bão hoà, đo độ trễ có hiệu lực (bao nhiêu frame).

### L2.2 – Sáu cách đo sáng (lõi: A, B, D; rộng: C, E, F)
Python trước trên bộ ảnh thử (cảnh ngược sáng, tuyết/giấy trắng, cảnh tối), rồi C trên MCU. Bảng: cách | lỗi phơi sáng của
chủ thể (EV) theo từng cảnh.

### L2.3 – Bộ điều khiển và hội tụ (lõi)
Cài A, B, C, D. Kịch bản: bật/tắt đèn phòng, quay từ cửa sổ vào trong. Ghi log mỗi frame (độ sáng, exposure, gain). Vẽ
đồ thị. Bảng: thời gian hội tụ, vọt lố, số lần dao động. Chọn cho chụp ảnh và cho video (có thể khác nhau).

### L2.4 – Chống nhấp nháy (lõi)
Dưới đèn huỳnh quang/LED rẻ: phơi sáng tự do → thấy sọc. Ràng buộc bội số 10 ms → hết sọc. Tự phát hiện 50/60 Hz (rộng):
phân tích dao động độ sáng theo dòng (FFT theo trục y).

## 5. Nâng cao
- **AE cho HDR**: chụp nhiều mức phơi sáng (Ch.05).
- **Tối ưu chung exposure/gain theo nhiễu**: dùng mô hình nhiễu (Ch.00) để chọn tổ hợp ít nhiễu nhất.
- **Bù trừ phơi sáng (EV ±)** do người dùng chỉnh.

## 6. Tự kiểm tra
1. Hệ số P = 1.5 trong miền log, trễ 2 frame. Điều gì xảy ra khi bật đèn?
2. Vì sao đo sáng nên làm trên dữ liệu tuyến tính, không phải JPEG đã gamma?
3. Exposure 1/30 s dưới đèn 50 Hz. Có sọc không? 1/40 s thì sao?

## 7. Tài liệu
- Datasheet + app note OV5640 (AEC/AGC, banding).
- Sách *Image Sensors and Signal Processing for Digital Still Cameras* (Nakamura, chương AE).
- Video: `auto exposure algorithm camera`, `metering modes explained`, **First Principles of Computer Vision** `radiometry`.

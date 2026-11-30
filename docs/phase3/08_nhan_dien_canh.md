# Ch.08 – Nhận diện cảnh để tự chọn chế độ chụp

> **Vì sao cần cho máy ảnh:** Máy ảnh "thông minh" nhận ra cảnh (chân dung, phong cảnh, đêm, văn bản, cận cảnh) rồi tự
> chỉnh AE/AWB/bộ lọc. Đây là bài toán phân loại ảnh, có thể giải từ cực đơn giản tới CNN, nên rất hợp để so sánh.
>
> **Cần học trước:** Ch.02–03, Ch.05, Ch.07 · **Thời gian ước tính:** lõi 12 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** Tập dữ liệu cảnh từ máy ảnh, 3–4 bộ phân loại so sánh, chế độ "Auto" dùng kết quả phân loại.

## 1. Mục tiêu
- Định nghĩa lớp cảnh có ý nghĩa với việc chỉnh thông số (không phải lớp "cho đẹp").
- So sánh đặc trưng thủ công + mô hình cổ điển với CNN.
- Gắn kết quả vào điều khiển máy ảnh, có cơ chế chống "nhảy chế độ".

## 2. Nguyên lý

### 2.1 Chọn lớp theo hành động
| Lớp | Máy ảnh làm gì |
|---|---|
| Ngoài trời sáng | AE thiên về bảo vệ vùng sáng, bão hoà màu nhẹ |
| Trong nhà | AWB bù đèn vàng, gain cao hơn |
| Đêm/tối | Chế độ trung bình nhiều frame (Ch.05), exposure dài |
| Ngược sáng | HDR (Ch.05) hoặc đo sáng theo chủ thể |
| Văn bản/tài liệu | Tương phản cao, làm sắc, đen trắng tuỳ chọn |
| Chân dung (có mặt) | Dùng Ch.09: AE/AF theo mặt, làm mịn nhẹ |

### 2.2 Đặc trưng thủ công có sẵn "miễn phí"
Máy ảnh đã biết: exposure, gain (→ độ sáng cảnh tuyệt đối, ước lượng lux), hệ số AWB (→ nhiệt độ màu nguồn sáng),
histogram, độ nét. Chỉ với những số này đã phân biệt được ngoài trời/trong nhà/đêm khá tốt.

## 3. Các cách giải
| Cách | Đầu vào | Ưu | Nhược | Chi phí H7 |
|---|---|---|---|---|
| A. **Luật tay** trên đặc trưng §2.2 | exposure, gain, AWB, histogram | Giải thích được, không cần dữ liệu lớn | Giới hạn lớp | ~0 |
| B. Cây quyết định / logistic trên đặc trưng + histogram màu | Vector ~50 số | Nhẹ, học từ dữ liệu | Không "thấy" nội dung | Rất rẻ |
| C. **CNN nhỏ tự thiết kế** | Ảnh 96×96 | Thấy nội dung (văn bản, phong cảnh) | Cần dữ liệu | Vừa |
| D. MobileNet (α nhỏ) học chuyển giao | Ảnh 96–128 | Chính xác nhất | Nặng hơn | Cao |
| E. Kết hợp: đặc trưng máy ảnh + đầu ra CNN | Cả hai | Tốt nhất về thực tế | Phức tạp | Vừa |

## 4. Lab

### L8.1 – Dữ liệu (lõi)
≥ 100 ảnh mỗi lớp từ máy ảnh của bạn (nhiều ngày, nhiều nơi) + đặc trưng §2.2 lưu kèm mỗi ảnh. Chia tập theo phiên chụp.

### L8.2 – Luật tay và mô hình cổ điển (lõi: A, B)
Vẽ phân bố đặc trưng theo lớp, đặt ngưỡng (A). Huấn luyện cây/logistic (B), xuất sang C. Ma trận nhầm lẫn.

### L8.3 – CNN (lõi: C; rộng: D, E)
Huấn luyện, lượng tử hoá, triển khai (Ch.07). Ma trận nhầm lẫn, thời gian, RAM.

### L8.4 – Gắn vào máy ảnh (lõi)
Chạy phân loại 2–5 lần/giây trên preview. **Chống nhảy**: bỏ phiếu theo cửa sổ thời gian + trễ (hysteresis) trước khi đổi
chế độ. Hiển thị icon chế độ trên LCD. Thử thực tế: đi từ trong nhà ra ngoài trời.

## 5. Nâng cao
- **Học liên tục trên thiết bị** (on-device learning) ở mức đơn giản: cập nhật lớp cuối từ phản hồi người dùng.
- **Giải thích mô hình** (saliency map) trên PC: mô hình nhìn vào đâu?

## 6. Tự kiểm tra
1. Mô hình CNN đạt 92% nhưng luật tay đạt 88% với chi phí gần 0. Bạn chọn gì cho máy ảnh, và với điều kiện nào thì đổi ý?
2. Vì sao cần chống nhảy chế độ? Thiết kế bỏ phiếu thế nào cho phản hồi đủ nhanh?
3. Đặc trưng "gain" phụ thuộc AE. Nếu AE thay đổi thuật toán (Ch.02), bộ phân loại B có còn đúng không?

## 7. Tài liệu
- Howard et al., *MobileNets* (2017); Sandler et al., *MobileNetV2* (2018).
- ST Model Zoo (image classification), ST Edge AI docs.
- Video: `transfer learning MobileNet tutorial`, `decision tree explained`, Harvard TinyML.

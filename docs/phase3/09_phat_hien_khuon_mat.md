# Ch.09 – Phát hiện khuôn mặt và ưu tiên mặt cho AE/AF

> **Vì sao cần cho máy ảnh:** Chân dung là loại ảnh phổ biến nhất. Biết mặt ở đâu thì phơi sáng và lấy nét đúng vào
> mặt. Đây là bài toán có lịch sử rõ: Viola-Jones (2001) → HOG (2005) → CNN. Cài cả ba để thấy vì sao ngành đã chuyển.
>
> **Cần học trước:** Ch.02, Ch.04, Ch.06–07 · **Thời gian ước tính:** lõi 14 h · rộng thêm 14 h
>
> **Kết quả bàn giao:** 3 detector chạy trên H7, bảng độ chính xác/tốc độ, AE + AF ưu tiên mặt, khung mặt trên LCD.

## 1. Mục tiêu
- Hiểu ba thế hệ phát hiện vật thể bằng cách tự cài đặt.
- Đo độ chính xác đúng cách: precision, recall, IoU.
- Đưa kết quả vào AE (Ch.02 cách F) và AF (Ch.04 L4.4).

## 2. Nguyên lý

### 2.1 Viola–Jones
- Đặc trưng **Haar** (hiệu tổng hai/ba hình chữ nhật sáng–tối) tính rất nhanh nhờ **ảnh tích phân** (integral image):
  tổng mọi hình chữ nhật = 4 phép tra.
- **AdaBoost** chọn vài nghìn đặc trưng tốt; **cascade** loại nhanh vùng không phải mặt (đa số vùng bị loại sau vài tầng).
- Quét cửa sổ trượt ở nhiều tỉ lệ.

### 2.2 HOG + SVM
Histogram hướng gradient theo ô → vector đặc trưng → bộ phân loại tuyến tính SVM. Bền ánh sáng hơn Haar.

### 2.3 CNN detector nhỏ
Mạng xuất trực tiếp hộp + điểm tin cậy trên lưới (kiểu SSD/BlazeFace/YOLO thu nhỏ). Hậu xử lý **NMS** (loại hộp trùng).

### 2.4 Đo độ chính xác
**IoU** (giao/hợp của hộp dự đoán và hộp thật) ≥ 0.5 thì tính là đúng. Precision = đúng / tổng dự đoán; recall = đúng /
tổng mặt thật. Vẽ đường precision–recall theo ngưỡng.

## 3. Các cách giải
| Cách | Nguồn mô hình | Ưu | Nhược | Ghi chú |
|---|---|---|---|---|
| A. **Viola–Jones** tự cài, dùng cascade đã huấn luyện của OpenCV (XML, giấy phép BSD/Intel) | OpenCV | Không cần GPU, học integral image | Kém với mặt nghiêng, ánh sáng xấu | Cài trên H7 |
| B. HOG + SVM | Tự huấn luyện (dữ liệu mặt công khai, kiểm giấy phép) | Bền hơn A | Chậm hơn A trên MCU | |
| C. **CNN nhỏ từ ST Model Zoo** hoặc tương đương | ST / công khai | Chính xác nhất | Nặng | Kiểm mô hình có sẵn cho STM32 |
| D. Tự huấn luyện CNN detector siêu nhỏ (1 lớp: mặt) | Bạn | Học trọn quy trình detection | Khó, cần dữ liệu có hộp | Rộng |

**⚑ Dữ liệu khuôn mặt và quyền riêng tư:** chỉ dùng bộ dữ liệu công khai có giấy phép rõ ràng và ảnh của chính bạn (hoặc
người đã đồng ý). Không public ảnh mặt người khác trong repo.

## 4. Lab

### L9.1 – Ảnh tích phân + Viola–Jones (lõi)
Python trước: integral image, đánh giá một cascade XML của OpenCV bằng code **tự viết** (đọc XML, duyệt tầng), so với
`cv2.CascadeClassifier`. Rồi C trên H7 với ảnh xám 160×120. Đo thời gian theo số tỉ lệ quét.

### L9.2 – HOG + SVM (rộng)
Tính HOG tự viết (đối chiếu scikit-image), huấn luyện SVM tuyến tính, cửa sổ trượt. Thời gian trên H7.

### L9.3 – CNN detector (lõi)
Chọn mô hình phát hiện mặt nhỏ nhất có sẵn cho STM32 (ST Model Zoo hoặc tương đương), triển khai bằng ST Edge AI (Ch.07),
NMS tự viết. Đo trên tập test.

### L9.4 – So sánh (lõi)
Tập test: ≥ 100 ảnh (mặt chính diện, nghiêng, tối, ngược sáng, nhiều mặt). Bảng: cách | precision | recall | thời gian H7 | RAM.

### L9.5 – Ưu tiên mặt (lõi)
Khung mặt trên LCD; AE đo trên vùng mặt (Ch.02 F); AF trên vùng mặt (Ch.04 L4.4). Theo vết mặt giữa các frame để không phải
chạy detector mỗi frame (ví dụ chạy 5 lần/giây + nội suy vị trí).

## 5. Nâng cao
- **Theo vết** (tracking): KCF/optical flow nhẹ, giữa các lần chạy detector.
- **Landmark** (mắt, mũi) → phát hiện nhắm mắt khi chụp.
- Phase 4: chạy detector trên NPU ở 30 fps, so với H7.

## 6. Tự kiểm tra
1. Vì sao integral image cho phép tính đặc trưng Haar với chi phí không phụ thuộc kích thước hình chữ nhật?
2. Recall cao, precision thấp: máy ảnh hành xử thế nào với người dùng? Ngược lại thì sao? Bạn ưu tiên bên nào cho AE?
3. Bỏ NMS thì kết quả CNN trông thế nào?

## 7. Tài liệu
- Viola & Jones, *Rapid Object Detection using a Boosted Cascade of Simple Features* (CVPR 2001).
- Dalal & Triggs, *Histograms of Oriented Gradients for Human Detection* (CVPR 2005).
- Bazarevsky et al., *BlazeFace* (2019); ST Model Zoo (object/face detection).
- Video: **Computerphile** `Viola Jones face detection`, `HOG explained`, **First Principles of Computer Vision** `face detection`.

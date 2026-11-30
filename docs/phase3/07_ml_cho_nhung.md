# Ch.07 – Học máy cho thiết bị nhúng: từ dữ liệu đến mô hình chạy trên H7

> **Vì sao cần cho máy ảnh:** Nhận diện cảnh và khuôn mặt (Ch.08–09) cần một quy trình ML hoàn chỉnh: dữ liệu → huấn
> luyện → nén mô hình → triển khai → đo trên thiết bị. Chương này dạy quy trình chung, dùng lại cho cả Phase 4 (NPU).
>
> **Cần học trước:** Ch.00, Ch.06; nền `~/workspace/TinyML_learning` · **Thời gian ước tính:** lõi 12 h · rộng thêm 15 h
>
> **Kết quả bàn giao:** Quy trình tái lập được (notebook Colab + script), một mô hình mẫu chạy trên H7, bảng so sánh 4 cách triển khai.

## 1. Mục tiêu
- Hiểu ngân sách của thiết bị: RAM cho tensor (arena), flash cho trọng số, thời gian suy luận.
- Lượng tử hoá int8 và đo độ chính xác mất đi.
- So sánh các cách triển khai mô hình lên STM32.

## 2. Nguyên lý

### 2.1 Ngân sách
| Tài nguyên | H723 (+ board Phase 2) | Ảnh hưởng |
|---|---|---|
| Flash trọng số | 1 MB trong (chung firmware) + flash ngoài | Mô hình ≤ ~300–500 KB nếu để trong flash trong |
| RAM kích hoạt (activation) | AXI SRAM/DTCM ~500 KB [CHƯA KIỂM] + SDRAM (chậm hơn) | Đầu vào 96×96 hay 128×128 |
| Thời gian | 550 MHz, có SIMD | Mục tiêu ≤ 100–300 ms cho cảnh, ≤ 100 ms cho mặt [ASSUME] |

### 2.2 Lượng tử hoá
float32 → int8: `q = round(x/scale) + zero_point`. Mô hình nhỏ 4 lần, nhanh hơn nhiều (SIMD 8 bit), mất ít độ chính xác
nếu **lượng tử hoá sau huấn luyện có dữ liệu hiệu chuẩn**, hoặc ít hơn nữa nếu **huấn luyện có lượng tử hoá (QAT)**.

### 2.3 Dữ liệu
Quan trọng hơn kiến trúc mô hình. Dữ liệu **từ chính máy ảnh của bạn** (cùng cảm biến, cùng ISP) + dữ liệu công khai (kiểm
giấy phép). Chia train/val/test **theo cảnh/ngày chụp**, không chia ngẫu nhiên từng ảnh (tránh rò rỉ).

## 3. Các cách triển khai

| Cách | Nguyên lý | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. **ST Edge AI / STM32Cube.AI (X-CUBE-AI)** | Công cụ ST chuyển mô hình (Keras/TFLite/ONNX) thành C tối ưu cho STM32 | Tối ưu tốt cho STM32, báo RAM/flash/thời gian trước | Gắn với ST; mã sinh khó đọc | **Dự án**; Phase 4 cũng dùng cho NPU |
| B. **TensorFlow Lite Micro + CMSIS-NN** | Bộ thông dịch nhỏ + kernel tối ưu Arm | Mở, chạy nhiều MCU | Thêm overhead thông dịch | So sánh với A |
| C. Tự viết suy luận (conv, pool, dense bằng C) | Hiểu tận gốc | Học rất nhiều | Chậm, dễ sai | Mô hình rất nhỏ; học |
| D. Mô hình cổ điển (cây quyết định, SVM, logistic) xuất sang C | Không cần mạng nơ-ron | Cực nhẹ | Cần đặc trưng tốt | Ch.08 cách A |

## 4. Lab

### L7.1 – Quy trình dữ liệu (lõi)
Script thu ảnh từ máy ảnh (shell CDC → PC) ở độ phân giải đầu vào mô hình, gán nhãn (tool đơn giản), chia tập theo phiên chụp.

### L7.2 – Mô hình mẫu từ đầu đến cuối (lõi)
Bài toán nhỏ (ví dụ "trong nhà / ngoài trời", 2 lớp). CNN nhỏ trên Colab → int8 → **cả A và B** → chạy trên H7. Đo: độ
chính xác float vs int8 vs trên thiết bị, thời gian, RAM, flash.

### L7.3 – So sánh 4 cách (lõi: A, B; rộng: C, D)
Cùng một mô hình (hoặc tương đương). Bảng: cách | thời gian | RAM | flash | độ chính xác | công sức.

### L7.4 – Đặt arena ở đâu (lõi)
Arena trong DTCM vs AXI SRAM vs SDRAM: đo thời gian suy luận. Liên hệ Ch.06.

### L7.5 – [Rộng] QAT
So sánh lượng tử hoá sau huấn luyện vs QAT về độ chính xác.

## 5. Nâng cao
- **Pruning, knowledge distillation**: nén thêm.
- **NAS cho MCU** (MCUNet): tìm kiến trúc theo ngân sách RAM.
- Chuẩn bị Phase 4: mô hình phải tương thích NPU Neural-ART (toán tử hỗ trợ).

## 6. Tự kiểm tra
1. Độ chính xác trên PC 95%, trên thiết bị 70%. Liệt kê 4 nguyên nhân khả dĩ (gợi ý: tiền xử lý, thứ tự kênh màu, lượng tử hoá, ISP khác).
2. Vì sao chia tập dữ liệu ngẫu nhiên từng ảnh cho kết quả "đẹp" giả tạo?
3. Arena 400 KB không vừa DTCM. Ba hướng giải quyết?

## 7. Tài liệu
- ST Edge AI / STM32Cube.AI documentation, **ST Model Zoo** (GitHub của STMicroelectronics).
- TensorFlow Lite Micro docs, Arm CMSIS-NN docs.
- Warden & Situnayake, *TinyML* (O'Reilly); Han et al., *MCUNet* (NeurIPS 2020).
- Video: `STM32Cube.AI tutorial`, `TinyML quantization int8`, Harvard **TinyML** course (edX, có trên YouTube).

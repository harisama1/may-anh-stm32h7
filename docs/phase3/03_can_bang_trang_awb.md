# Ch.03 – Cân bằng trắng tự động (AWB)

> **Vì sao cần cho máy ảnh:** Dưới đèn vàng, tờ giấy trắng ra màu cam. Mắt người tự bù, cảm biến thì không. AWB ước
> lượng màu nguồn sáng và bù lại. Đây là bài toán "ước lượng" kinh điển: không có lời giải hoàn hảo, chỉ có giả định tốt hay kém.
>
> **Cần học trước:** Ch.00–01 · **Thời gian ước tính:** lõi 10 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** 6 thuật toán AWB trong Python + C, bảng sai số góc trên bộ ảnh thử, AWB tự viết chạy trên máy ảnh.

## 1. Mục tiêu
- Hiểu mô hình: màu đo được = phản xạ của vật × màu nguồn sáng (từng kênh).
- Cài 6 thuật toán, đo bằng **sai số góc** so với nguồn sáng thật (đo trên thẻ xám trong ảnh).
- Làm AWB mượt cho video (không nhảy màu).

## 2. Nguyên lý
Mô hình von Kries: `R_đo = R_vật × L_R`, tương tự G, B. Nếu biết `L = (L_R, L_G, L_B)` thì chia ra là có màu vật.
Mỗi thuật toán là một **giả định** về cảnh để đoán L:

| Giả định | Thuật toán |
|---|---|
| Trung bình mọi màu trong cảnh là xám | Gray World |
| Điểm sáng nhất là trắng | White Patch / Max-RGB |
| Trung bình theo chuẩn Minkowski p là xám | Shades of Gray (p = 1 → Gray World, p = ∞ → Max-RGB) |
| Trung bình **cạnh** (gradient) là xám | Gray Edge |
| Chỉ pixel gần xám mới tin được | Gray World có ràng buộc (lọc pixel gần trục xám) |
| Nguồn sáng thật nằm trên đường cong vật thể đen (Planck) | Ràng buộc nhiệt độ màu |

**Sai số góc**: `arccos( L_ước·L_thật / (|L_ước||L_thật|) )` (độ). Dưới 3° là gần như không nhận ra.

## 3. Các cách giải
| Cách | Ưu | Nhược | Chi phí MCU |
|---|---|---|---|
| A. Gray World | Đơn giản | Sai với cảnh một màu chủ đạo (bãi cỏ, bầu trời) | Rất rẻ |
| B. White Patch | Đúng khi có vật trắng | Sai khi điểm sáng nhất là đèn/vật màu; nhạy nhiễu | Rẻ |
| C. Shades of Gray (p ≈ 6) | Thường tốt hơn A, B | Phải chọn p | Rẻ |
| D. Gray Edge | Bền với cảnh một màu | Cần tính gradient | Vừa |
| E. **Gray World có lọc pixel gần xám + ràng buộc Planck** | Thực tế trong máy ảnh | Phải hiệu chuẩn đường Planck của cảm biến | Rẻ–vừa |
| F. [DỰ ÁN KHÁC] Học máy (CNN nhỏ dự đoán L) | Tốt nhất trên dữ liệu đúng loại | Cần dữ liệu có nhãn | Cao |

## 4. Lab

### L3.1 – Dữ liệu có đáp án (lõi)
Trong bộ ảnh thử, mỗi cảnh có thẻ xám → tính L thật từ vùng thẻ xám (RAW, sau black level). **Che** thẻ xám khi chạy
thuật toán để không "ăn gian".

### L3.2 – Sáu thuật toán (lõi: A, C, E; rộng: B, D, F)
Python. Bảng: cách | sai số góc trung bình | trung vị | tệ nhất 25% | thời gian. Phân tích cảnh nào làm thuật toán nào thất bại.

### L3.3 – Hiệu chuẩn đường Planck (lõi cho E)
Chụp thẻ xám dưới 3–4 nguồn sáng biết nhiệt độ màu. Vẽ các điểm (R/G, B/G), khớp đường cong. Ràng buộc ước lượng vào gần đường này.

### L3.4 – Lên MCU + làm mượt cho video
Bản C của E trên ảnh preview (half-size RAW hoặc thống kê RGB từ YUV). Lọc thông thấp hệ số qua thời gian + vùng chết.
Quay video đi từ phòng đèn vàng ra ngoài trời: màu chuyển mượt không nhảy.

## 5. Nâng cao
- **Nhiều nguồn sáng** trong một cảnh (cửa sổ + đèn vàng): AWB cục bộ.
- **Hiệu chỉnh trên YUV** vs trên RAW: vì sao trên RAW đúng hơn.
- Bộ dữ liệu chuẩn công khai cho AWB (Gehler–Shi, Cube+) để so với bài báo, nhớ kiểm giấy phép.

## 6. Tự kiểm tra
1. Chụp cận một tấm vải đỏ bằng Gray World. Ảnh ra thế nào? Vì sao?
2. White Patch chụp cảnh có bóng đèn trong khung hình. Sai thế nào?
3. Vì sao AWB cho video cần làm mượt còn cho ảnh tĩnh thì không?

## 7. Tài liệu
- van de Weijer, Gevers, Gijsenij, *Edge-based color constancy* (IEEE TIP 2007).
- Finlayson & Trezzi, *Shades of Gray and Colour Constancy* (2004).
- Gijsenij et al., *Computational Color Constancy: Survey and Experiments* (IEEE TIP 2011).
- Video: `white balance algorithm gray world`, **First Principles of Computer Vision** `color constancy`.

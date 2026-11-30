# Ch.06 – Bảo mật: TrustZone-M và chuỗi secure boot trên STM32N6

> **Vì sao cần cho máy ảnh:** Ở Phase 1 bạn tự làm bootloader có chữ ký bằng phần mềm trên chip không có vùng bảo mật.
> N6 có TrustZone và chuỗi boot bảo mật của hãng [CHƯA KIỂM]. Đây là bước tiếp theo trong lộ trình bootloader → secure boot.
>
> **Cần học trước:** Phase 1 Ch.13, Ch.01 Phase 4 · **Thời gian ước tính:** lõi 12 h · rộng thêm 12 h
>
> **Kết quả bàn giao:** Firmware chia Secure/Non-secure, secure boot bật trên dev kit (ở chế độ còn cứu được), bảng so sánh với bootloader Phase 1.

## 1. Mục tiêu
- Hiểu TrustZone-M: SAU/IDAU, vùng Secure/Non-secure/NSC, cổng gọi an toàn.
- Hiểu chuỗi tin cậy: ROM → bootloader bất biến → firmware, khoá trong OTP.
- So sánh với thiết kế tự làm ở Phase 1: cái gì phần cứng làm tốt hơn, cái gì vẫn phải tự làm.

## 2. Nguyên lý
- **TrustZone-M**: mỗi địa chỉ được gán Secure hoặc Non-secure. Code Non-secure **không đọc được** bộ nhớ Secure; chỉ gọi
  được hàm Secure qua **cổng NSC** (lệnh `SG`). Dùng để giữ khoá, mã xác thực, kiểm tra chữ ký ở vùng Secure.
- **Chuỗi tin cậy (root of trust)**: mã ROM không sửa được kiểm chữ ký bootloader, bootloader kiểm firmware. Khoá công khai
  (hoặc hash của nó) nằm trong **OTP**.
- **Vòng đời thiết bị** (product state / lifecycle): phát triển → đã khoá → hỏng. **⚑ Nhiều bước không quay lại được.**
  Chỉ làm trên dev kit sau khi đọc kỹ, và dừng ở trạng thái còn debug được.

## 3. Các cách giải
| Cách | Mô tả | Ưu | Nhược |
|---|---|---|---|
| A. Bootloader Phase 1 port sang N6, không dùng TrustZone | Chữ ký bằng phần mềm | Tái dùng | Khoá nằm chung với app |
| B. **Giải pháp secure boot của ST cho N6** (dựa trên MCUboot/TF-M [CHƯA KIỂM]) | Theo hãng | Chuẩn, có công cụ | Phức tạp, phải học công cụ |
| C. Tự chia TrustZone: Secure = bootloader + dịch vụ khoá, Non-secure = ứng dụng | Học sâu TrustZone | Dễ sai cấu hình |

## 4. Lab

### L6.1 – TrustZone tối thiểu (lõi)
Ví dụ ST hai project Secure/Non-secure. Từ Non-secure thử đọc RAM Secure → fault. Gọi hàm Secure qua NSC → được.

### L6.2 – Dịch vụ khoá (lõi)
Đặt hàm ký/xác minh (hoặc HMAC) trong Secure, Non-secure chỉ gọi API. Thử tấn công: dump RAM từ Non-secure.

### L6.3 – Secure boot của ST (lõi, cẩn thận)
Làm theo hướng dẫn của ST đến bước **còn quay lại được**. Ghi rõ từng bước có/không đảo ngược được.

### L6.4 – Bảng so sánh (lõi)
Mối đe doạ (từ threat model Phase 1 L13.10) × (Phase 1 tự làm / N6 TrustZone + secure boot): chặn được chưa.

## 5. Nâng cao
- **Mã hoá firmware** (bảo vệ sở hữu trí tuệ), **attestation** (chứng minh thiết bị đang chạy firmware gốc).
- **PSA Certified** (chuẩn bảo mật IoT của Arm) ở mức hiểu.

## 6. Tự kiểm tra
1. Vì sao khoá riêng không bao giờ nằm trên thiết bị, kể cả trong vùng Secure?
2. Non-secure gọi hàm Secure với con trỏ trỏ vào vùng Secure (để đọc trộm). Hàm Secure phải kiểm gì?

## 7. Tài liệu
- Arm *TrustZone for Armv8-M* (tài liệu giới thiệu), RM STM32N6 (security, lifecycle, OTP), tài liệu secure boot của ST cho N6.
- MCUboot, TF-M docs.
- Video: `TrustZone-M explained`, `secure boot chain of trust`.

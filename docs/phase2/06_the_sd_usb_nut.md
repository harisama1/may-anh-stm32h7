# Ch.06 – Thẻ SD, USB-C dữ liệu, nút bấm, LED, pin RTC

> **Vì sao cần cho máy ảnh:** Thẻ SD, cổng USB và nút là ba chỗ **người dùng chạm vào**, tức là ba cổng cho tĩnh điện
> (ESD) và lỗi cắm rút đi vào mạch.
>
> **Cần học trước:** Ch.01–03, Phase 1 Ch.04, 08, 12 · **Thời gian ước tính:** lõi 6 h · rộng thêm 5 h
>
> **Kết quả bàn giao:** Sheet `storage_usb` và `ui`, có ESD, pull-up, điện trở theo chuẩn có trích nguồn.

## 1. Mục tiêu

- Thiết kế giao tiếp thẻ SD theo SD Physical Layer Spec (pull-up, nguồn, phát hiện thẻ).
- Thiết kế USB-C 2.0 đúng chuẩn: CC, D+/D−, ESD, VBUS sense.
- Bảo vệ ESD đúng chỗ, đúng cách đặt.

## 2. Nguyên lý

### 2.1 Thẻ SD
- Pull-up trên CMD và DAT0–3 (giá trị theo spec, khoảng 10–100 kΩ [CHƯA KIỂM: SD spec phần bus circuitry]). DAT3 còn
  dùng để **phát hiện thẻ** ở một số chế độ.
- Có thể đặt **điện trở nối tiếp nhỏ** (~22–33 Ω) trên CLK gần MCU để giảm ringing ở 50 MHz [ASSUME].
- **Ngắt nguồn thẻ bằng load switch** để reset cứng thẻ bị treo (thẻ không có chân reset).
- Khe **push-push có công tắc CD** (card detect) để biết cắm/rút.

### 2.2 USB-C 2.0
- Đầu cái 16 chân (USB 2.0 only). D+ (A6, B6) và D− (A7, B7) **nối chung hai cặp** để cắm xuôi ngược đều được.
- CC1, CC2: mỗi chân một điện trở 5.1 kΩ xuống GND (Ch.02).
- **ESD** đặt **ngay sau đầu nối**, trước mọi linh kiện khác: TVS mảng điện dung thấp cho D+/D− (USBLC6-2 của ST,
  TPD2E… của TI).
- VBUS sense: chia áp vào chân MCU (nếu chân không chịu 5 V).
- D+/D− là **cặp vi sai 90 Ω**. Ở Full-Speed 12 Mbit/s, đường ngắn thì sai trở kháng ít ảnh hưởng, nhưng vẫn luyện làm đúng.

### 2.3 Nút bấm
- Thêm **điện trở nối tiếp** (100 Ω–1 kΩ) + TVS hoặc tụ nhỏ ở chân MCU để chống ESD (TI SLVA680).
- Mạch RC + Schmitt cho nút nguồn (Phase 1 L4.3 cách F) nếu nút đó dùng đánh thức.

### 2.4 Pin RTC (VBAT)

| Cách | Ưu | Nhược |
|---|---|---|
| A. Pin cúc áo CR1220/CR2032 + đế | Giữ giờ nhiều năm | Tốn chỗ, phải thay |
| B. **Từ pin LiPo chính qua diode/LDO nhỏ luôn bật** | Không thêm pin | Mất giờ khi tháo pin chính |
| C. Siêu tụ | Không thay | Giữ giờ ngắn (giờ–ngày) |
| D. Pin sạc ML1220 | Sạc lại được | Mạch sạc nhỏ |

## 3. Các cách giải

### 3.1 Bảo vệ ESD

| Cách | Ưu | Nhược | Khi nào |
|---|---|---|---|
| A. Không bảo vệ, dựa vào diode trong MCU | Rẻ | Diode trong chỉ chịu mức ESD thấp khi sản xuất | Không cho cổng người dùng chạm |
| B. **TVS mảng chuyên dụng ngay tại đầu nối** | Chuẩn công nghiệp, điện dung thấp | Thêm IC | **USB, SD** |
| C. Điện trở nối tiếp + tụ | Rẻ | Làm chậm tín hiệu | **Nút bấm** |
| D. Varistor | Năng lượng lớn | Điện dung cao | [DỰ ÁN KHÁC] nguồn công nghiệp |

### 3.2 Giao tiếp thẻ

| Cách | Khi nào |
|---|---|
| **SDMMC 4 bit trực tiếp 3.3 V** | **Dự án** |
| SDMMC + transceiver 1.8 V (UHS) | [DỰ ÁN KHÁC / Phase 4] tốc độ > 25 MB/s |
| eMMC hàn chết trên board | [DỰ ÁN KHÁC] sản phẩm không cần thẻ rời |

## 4. Lab

### L6.1 – Sheet `storage_usb` (lõi)
Khe SD + pull-up + R nối tiếp CLK + ESD + load switch + CD; USB-C + CC + ESD + VBUS sense. Mỗi giá trị có nguồn (SD spec,
datasheet ESD, USB-C spec).

### L6.2 – Sheet `ui` (lõi)
5 nút + bảo vệ, nút nguồn nối với mạch latch Ch.02, LED trạng thái (tính điện trở theo V_F, I_F), VBAT theo cách đã chọn,
header debug UART.

### L6.3 – Chọn và kiểm footprint (lõi)
Khe microSD và đầu USB-C: kiểm footprint với **bản vẽ của đúng mã đang mua ở VN** (Phase 2 L0.2). Chú ý chân đế xuyên lỗ
(chịu lực cắm rút) và vùng cấm đồng dưới khe SD.

### L6.4 – [Rộng] So sánh 3 IC ESD
Bảng: điện dung, điện áp kẹp (clamping), mức IEC 61000-4-2, gói, giá, hàng VN. Giải thích vì sao điện dung quan trọng với USB.

## 5. Nâng cao
- **Đường hồi ESD**: TVS phải có đường xuống GND ngắn, nhiều via. Dòng ESD hàng chục ampe trong ns (SLVA680).
- **USB High-Speed** (Phase 4/khác): trở kháng 90 Ω nghiêm ngặt, không stub, test eye diagram.
- **Thẻ SD và EMI**: clock 50 MHz là nguồn phát xạ; đường ngắn, mặt GND liền.

## 6. Tự kiểm tra
1. Nối D+ chỉ vào A6 mà quên B6. Cắm cáp một chiều chạy, chiều kia thì sao?
2. Đặt TVS ở gần MCU thay vì gần đầu nối. Dòng ESD đi đường nào trước khi bị kẹp?
3. Vì sao không nên lấy VBAT thẳng từ 3V3 qua dây nối, không diode?

## 7. Tài liệu
- SD Physical Layer Simplified Spec (bus circuitry, power), USB 2.0 + USB Type-C spec.
- **TI SLVA680** (ESD layout), datasheet USBLC6-2 (ST), TPD… (TI).
- AN4879 (USB hardware & PCB guidelines của ST) [CHƯA KIỂM số].
- Video: **Phil's Lab** `USB-C PCB design`, `ESD protection PCB`, **Robert Feranec** `ESD protection placement`.

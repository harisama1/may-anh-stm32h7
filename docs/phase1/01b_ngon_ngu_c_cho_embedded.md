# Ch.01b – Ngôn ngữ C cho embedded: những chỗ C "cắn" người làm phần cứng

> **Vì sao cần cho máy ảnh:** Phần lớn lỗi khó tìm trong dự án này có gốc ở ngôn ngữ C: DMA đọc sai, file JPEG/AVI
> hỏng, số tính sai. Gốc thường là volatile, căn lề, thứ tự byte, hoặc tràn số.
>
> **Cần học trước:** Ch.01 · **Thời gian ước tính:** lõi 4–5 h · rộng thêm 8 h
>
> **Kết quả bàn giao:** Bộ hàm tiện ích `byteorder.h`, `bits.h`, bảng đo float vs fixed-point.

## 1. Mục tiêu

- Biết chính xác compiler được phép làm gì với code của bạn (tối ưu, sắp xếp lại, bỏ đi), và cách ngăn khi cần.
- Đọc/ghi dữ liệu nhị phân (header JPEG, AVI, giao thức bootloader) đúng trên mọi máy: thứ tự byte, căn lề, đóng gói struct.
- Thao tác bit trên thanh ghi đúng và atomic.
- Chọn đúng kiểu số: số nguyên có/không dấu, fixed-point, float, double trên M7.

## 2. Nguyên lý

### 2.1 `volatile`: "đừng đoán, hãy đọc thật"
Compiler được phép giữ giá trị biến trong thanh ghi CPU và **không đọc lại bộ nhớ** nếu nó "thấy" không ai sửa biến đó.
Nhưng ngắt, DMA và thanh ghi phần cứng sửa bộ nhớ mà compiler không thấy. `volatile` buộc mỗi lần đọc/ghi trong code là
một lần truy cập bộ nhớ thật, **đúng thứ tự giữa các truy cập volatile với nhau**.

`volatile` **không** làm được:
- **Không** làm phép toán thành atomic: `counter++` vẫn là đọc → cộng → ghi, ngắt có thể chen giữa.
- **Không** ngăn CPU/bộ nhớ sắp xếp lại các truy cập *không volatile* xung quanh nó. Với DMA cần barrier `__DSB()` (Ch.02).
- **Không** xử lý cache.

### 2.2 Thứ tự byte (endianness)
Cortex-M7 chạy **little-endian**: số `0x12345678` nằm trong bộ nhớ là `78 56 34 12`.
- **JPEG** dùng **big-endian** (độ dài marker: byte cao trước).
- **AVI/RIFF, FAT32, USB** dùng **little-endian**.
- **EXIF** chọn được (header `II` = little, `MM` = big).
- **RGB565 từ cảm biến** có thể ra byte cao trước (Ch.06 bẫy màu).

### 2.3 Căn lề (alignment) và đóng gói struct
Compiler chèn **byte đệm (padding)** vào struct để mỗi trường nằm ở địa chỉ chia hết cho kích thước của nó:
![Byte đệm do căn lề trong struct](../img/p1-struct-padding.drawio.png)
Vì vậy **không được** `fwrite(&header, sizeof header)` để ghi header AVI. Trên PC và MCU kết quả có thể khác nhau.
`__attribute__((packed))` bỏ padding, nhưng truy cập trường lệch lề có thể **chậm** hoặc **gây fault** (ví dụ lệnh `LDRD`/`LDM`,
truy cập vào vùng Device memory, Ch.03).

### 2.4 Số nguyên: những bẫy âm thầm
- **Integer promotion**: `uint8_t a = 200, b = 100; if (a + b > 255)` → đúng, vì `a + b` được nâng lên `int` (300).
  Nhưng `uint8_t c = a + b;` → 44.
- **Có dấu vs không dấu**: `if (-1 < 1u)` là **sai**, vì -1 bị đổi thành `0xFFFFFFFF`.
- **Tràn số có dấu** là *undefined behavior*: compiler được phép giả định nó không xảy ra và tối ưu theo đó.
- **Dịch bit**: `1 << 31` với `int` 32 bit là UB. Viết `1u << 31`. Dịch ≥ độ rộng kiểu là UB.
- **So sánh thời gian quấn vòng (wrap-around)**: `if (now - start >= timeout)` với `uint32_t` đúng cả khi bộ đếm quay về 0.
  `if (now >= start + timeout)` thì **sai** khi quấn vòng.

### 2.5 Số thực trên Cortex-M7
M7 trên H7 có FPU **double precision**: `float` và `double` đều tính bằng phần cứng, nhưng `double` chậm
hơn. **⚑ Bẫy:** hằng số `1.402` là `double`. Viết `1.402f` để giữ phép tính ở `float`. Dùng cờ `-Wdouble-promotion` để
compiler cảnh báo.

**Fixed-point**: biểu diễn số thực bằng số nguyên đã nhân sẵn 2ⁿ. Ví dụ Q8: 1.402 ≈ 359/256. Cần khi: không có FPU,
cần SIMD số nguyên (Ch.07 cách D), hoặc cần kết quả giống hệt nhau trên mọi máy.

### 2.6 Thao tác bit trên thanh ghi
- Đọc–sửa–ghi: `REG = (REG & ~MASK) | (val << POS)`. **Không atomic**: ngắt chen giữa và sửa cùng thanh ghi → mất thay đổi.
- Thanh ghi có kiểu ghi đặc biệt như BSRR (Ch.04), ICR, "write 1 to clear" → **không** dùng `|=` với chúng.
  Ví dụ `DMA->LIFCR |= flag` có thể xoá luôn các cờ khác đang bật.

## 3. Các cách giải

### 3.1 Đọc/ghi số nhiều byte theo thứ tự cố định

| Cách | Ví dụ | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. Ép kiểu con trỏ | `*(uint32_t*)p` | Ngắn | Sai endianness trên máy khác; lệch lề → fault; vi phạm strict aliasing | Không nên |
| B. **Ghép byte bằng dịch** | `p[0] \| p[1]<<8 \| ...` | Đúng mọi máy, mọi lề | Dài hơn | **Dự án (header JPEG/AVI)** |
| C. `memcpy` + đảo byte | `memcpy(&v,p,4); v=__REV(v);` | Compiler tối ưu thành 1 lệnh | Cần biết endianness máy | Đường nóng |
| D. `union` | `union { uint32_t u; uint8_t b[4]; }` | Tiện | Phụ thuộc endianness | Biết chắc chạy trên 1 kiến trúc |
| E. Intrinsic `__REV`, `__REV16` | Lệnh đảo byte 1 chu kỳ | Nhanh | Riêng ARM | Đổi RGB565 hàng loạt |

### 3.2 Mô tả thanh ghi

| Cách | Ưu | Nhược |
|---|---|---|
| A. Macro mặt nạ CMSIS (`DMA_SxCR_EN`) | Chuẩn, rõ thứ tự truy cập | Dài |
| B. Struct bitfield | Đọc đẹp | Thứ tự bit và độ rộng truy cập **do compiler quyết định**, có thể ghi 8 bit vào thanh ghi chỉ chịu 32 bit |
| C. Hàm LL inline | Gọn, an toàn | Phụ thuộc thư viện ST |

**Chọn:** B ở §3.1 cho dữ liệu file/giao thức, E cho xử lý pixel hàng loạt; A/C cho thanh ghi, **không dùng bitfield cho thanh ghi**.

## 4. Lab

### L1b.1 – Thứ tự byte và padding (lõi)
1. In `sizeof` của 5 struct khác nhau trên PC (gcc x86-64) và trên MCU. Giải thích từng khác biệt.
2. Viết `put_le32/get_le32/put_be16/get_be16` (cách B). Unit test trên PC (Ch.15).
3. Ghi struct thẳng ra file trên PC, mở bằng `xxd`, chỉ ra byte đệm.

### L1b.2 – Bẫy số nguyên (lõi)
Viết 8 đoạn code nhỏ cho các bẫy §2.4, **dự đoán kết quả trước**, rồi chạy. Ghi đúng/sai. Bật `-Wall -Wextra -Wconversion
-Wsign-compare` và xem compiler bắt được những bẫy nào.

### L1b.3 – float vs double vs fixed-point (lõi)
Chuyển 320×240 pixel YUV→RGB (Ch.07) bằng: double, float (quên hậu tố `f`), float (đúng `f`), fixed-point Q8. Đo chu kỳ
bằng DWT, xem assembly (`vmul.f64` vs `vmul.f32`). Bảng kết quả.

### L1b.4 – Đọc–sửa–ghi không atomic
Main loop làm `GPIOx->ODR ^= pin1` liên tục, ngắt timer 100 kHz làm `GPIOx->ODR ^= pin2`. Đo bằng analyzer: có lúc pin2
"bỏ nhịp" không? Giải thích bằng assembly. Sửa bằng BSRR.

### L1b.5 – Compiler và undefined behavior
Viết vòng lặp `for (int i = 0; i >= 0; i++)` và một hàm kiểm tra tràn số kiểu `if (a + 1 < a)`. Biên dịch `-O2`,
đọc assembly: compiler đã làm gì với điều kiện? Đây là lý do tràn số có dấu nguy hiểm.

### L1b.6 – [Nâng cao] `restrict` và aliasing
Hàm copy/biến đổi buffer có và không có `restrict`. So assembly và tốc độ. Liên hệ: khi nào hai buffer DMA có thể chồng lên nhau.

## 5. Nâng cao
- **Strict aliasing** và `-fno-strict-aliasing`: vì sao nhiều dự án embedded tắt nó.
- **Atomic C11** (`<stdatomic.h>`) trên Cortex-M: `LDREX/STREX`, khi nào dùng thay vì tắt ngắt.
- **Con trỏ hàm và callback**: cách HAL làm callback, cách viết bảng trạng thái bằng con trỏ hàm (Ch.09).
- **Quản lý bộ nhớ**: stack vs biến tĩnh vs heap. Vì sao sản phẩm embedded thường cấm `malloc` sau khi khởi động.

## 6. Tự kiểm tra
1. Biến `frame_ready` khai báo `volatile bool`, ISR set, main đọc rồi xoá. Có trường hợp nào main bỏ lỡ một frame không? (gợi ý: hai frame tới rất sát nhau)
2. Header AVI đọc trên PC đúng nhưng trên MCU sai 4 byte ở giữa. Nghi phạm số 1 là gì?
3. Vì sao `if (HAL_GetTick() - start > 1000)` vẫn đúng sau 49.7 ngày, còn `if (HAL_GetTick() > start + 1000)` thì không?
4. `DMA2->LIFCR |= DMA_LIFCR_CTCIF0;` sai ở đâu? Viết đúng thế nào?

## 7. Tài liệu
- ISO C11 (bản nháp N1570 miễn phí): mục integer promotion, undefined behavior, volatile.
- Arm: *Procedure Call Standard (AAPCS)*, *Cortex-M7 Technical Reference Manual* (unaligned access).
- PM0253: lệnh `REV`, `LDREX/STREX`.
- Video: `Jacob Sorber volatile`, `struct padding alignment C`, `undefined behavior C compiler optimization`,
  Samek các bài về *embedded C*.

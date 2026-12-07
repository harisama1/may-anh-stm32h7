# Ch.06 – DCMI và DMA: đưa dữ liệu ảnh từ cảm biến vào bộ nhớ

> **Vì sao cần cho máy ảnh:** Đây là "đường ống" dữ liệu ảnh: cảm biến → DCMI → DMA → RAM. Mọi tính năng chụp/quay/xem đều đi qua đây.
>
> **Cần học trước:** Ch.02 (rất quan trọng), Ch.05. · **Thời gian ước tính:** lõi 10 h · rộng thêm 15 h
>
> **Kết quả bàn giao:** Lấy được frame bằng snapshot, liên tục và JPEG; bảng tỉ lệ tràn FIFO (overrun) theo cấu hình.

## 1. Mục tiêu

- Đọc được giản đồ thời gian DVP, cấu hình DCMI đúng cực tính và cạnh lấy mẫu.
- Hiểu DMA của H7 (stream, DMAMUX, FIFO, burst, double-buffer, giới hạn NDTR) và MDMA.
- Lấy frame bằng **9 cách** khác nhau, đo fps, tỉ lệ lỗi **overrun**, CPU load, bộ nhớ dùng.
- Tính được **băng thông** và **dung lượng buffer** trước khi viết code.

## 2. Nguyên lý

### 2.1 Thời gian DVP

![Giản đồ thời gian giao tiếp DVP](../img/p1-dvp-timing.drawio.png)

DCMI cần biết: **cực tính VSYNC** (mức nào là "đang blanking"), **cực tính HSYNC/HREF**, **cạnh PCLK lấy mẫu**.
⚑ Thuật ngữ của ST: `VSPolarity = High` nghĩa là VSYNC **mức cao khi không có dữ liệu** (blanking). Rất dễ hiểu ngược.
Kiểm tra bằng analyzer rồi mới chọn.

### 2.2 Khối DCMI
- Gom byte thành word 32 bit, qua FIFO nhỏ (8 word) → yêu cầu DMA.
- **Chế độ capture:** *snapshot* (1 frame rồi tự dừng) hoặc *continuous*.
- **Chế độ JPEG:** dữ liệu có độ dài thay đổi; HREF chỉ là tín hiệu "byte hợp lệ", không phải dòng; kết thúc frame theo VSYNC.
- **Crop:** lấy cửa sổ (x, y, w, h) trong frame.
- **Byte/line select** (BSM, LSM): lấy 1/2, 1/4 byte hoặc 1/2 dòng, decimation bằng phần cứng.
- **Embedded sync** (đồng bộ nhúng trong dữ liệu, kiểu ITU-656): [DỰ ÁN KHÁC] cảm biến không có chân sync riêng.
- Cờ ngắt: FRAME (xong frame), OVR (**overrun**: FIFO đầy mà DMA chưa lấy), ERR (sync lỗi), VSYNC, LINE.

### 2.3 DMA trên H7
- **DMA1/DMA2**: mỗi cái 8 stream. Request được định tuyến qua **DMAMUX1** (chọn request DCMI cho stream nào cũng được).
- **NDTR 16 bit**: tối đa 65535 lần truyền. Với word 32 bit → **262 140 byte** một lần. Frame lớn hơn thì phải
  double-buffer/nối chuỗi.
- **FIFO 4 word + burst**: gom dữ liệu, giảm số lần chiếm bus. Burst không được vượt ranh giới 1 KB của địa chỉ.
- **Double-buffer mode (DBM)**: 2 địa chỉ M0AR/M1AR, tự đổi sang buffer kia mỗi khi điền xong **một buffer** (NDTR về 0). CPU xử lý buffer này khi DMA ghi buffer kia.
- **Circular** + ngắt half-transfer (HT) / transfer-complete (TC).
- **MDMA** (domain D1): truy cập DTCM, có **linked-list**, có thể được kích bởi cờ của DMA khác. Dùng để chuyển
  tiếp dữ liệu từ buffer DMA nhỏ sang chỗ khác mà không cần CPU.
- **Vùng nhớ:** DMA1/2 **không tới được DTCM** (Ch.02). Frame buffer đặt ở AXI SRAM hoặc SRAM1/2.

### 2.4 Tính băng thông và bộ nhớ (làm trước khi code)

| Chế độ | Kích thước 1 frame | Băng thông ở 30 fps | Vừa AXI SRAM (~320 KB max)? |
|---|---|---|---|
| QVGA 320×240 RGB565 | 153 600 B | 4.6 MB/s | ✓ 1 frame, ✗ 2 frame nếu AXI chỉ 128 KB |
| VGA 640×480 RGB565 | 614 400 B | 18.4 MB/s | ✗ → phải theo dải (band) |
| 720p JPEG (q trung bình) | ~60–120 KB [ASSUME] | 2–4 MB/s | ✓ vài frame |
| 5 MP JPEG | ~300–900 KB [ASSUME] | — | ✗ trên board dev → chỉ chất lượng thấp; PCB có SDRAM |

**Băng thông tức thời** quan trọng hơn trung bình: trong lúc HREF hoạt động, byte đến với tốc độ **PCLK** (ví dụ
24 MHz = 24 MB/s), bất kể trung bình thấp hơn. DMA phải theo kịp **đỉnh**, nếu không sẽ overrun.

## 3. Các cách lấy frame

| Cách | Nguyên lý | Ưu | Nhược | Dùng cho |
|---|---|---|---|---|
| A. CPU đọc DCMI_DR (polling) | Vòng lặp chờ cờ, đọc word | Hiểu tại sao cần DMA | **Overrun gần như chắc chắn** ở PCLK cao | Lab minh hoạ |
| B. Snapshot + DMA 1 frame | DMA normal, đủ 1 frame, ngắt FRAME | Đơn giản | Frame ≤ 256 KB; CPU chờ giữa các frame | **Chụp ảnh JPEG** (Ch.10) |
| C. Continuous + DBM, mỗi buffer 1 frame | Hai frame buffer luân phiên | Liên tục, CPU xử lý frame cũ | Tốn 2× bộ nhớ | Preview QVGA (nếu đủ RAM) |
| D. Continuous + circular theo dải (band) | Buffer nhỏ (ví dụ 16 dòng), xử lý từng nửa ở HT/TC | Độ phân giải cao với RAM nhỏ | CPU phải xử lý kịp mỗi dải; không có "cả frame" | Preview VGA → LCD theo dòng; xử lý ảnh streaming |
| E. DMA vòng nhỏ + MDMA linked-list | DMA → buffer nhỏ ở SRAM1, MDMA chuyển tiếp sang đích lớn (AXI/DTCM/SDRAM) | Vượt giới hạn NDTR, đích linh hoạt | Phức tạp | Frame lớn, đích DTCM |
| F. DMA trực tiếp ra LCD (FMC) | Đích DMA = địa chỉ data của LCD (không tăng địa chỉ) | **Zero-copy**, không tốn RAM | Không xử lý được ảnh; LCD phải theo kịp PCLK | Viewfinder đơn giản nhất (Ch.07) |
| G. JPEG mode + buffer lớn | DCMI JPEG, DMA normal kích thước max; độ dài thật = max − NDTR còn lại | Đúng cho ảnh/video nén | Phải đoán max size; tìm marker FFD8/FFD9 | **Chụp ảnh + video** |
| H. PSSI | Ngoại vi "parallel synchronous slave interface" có trên H72x/73x; **H750 không có** | Không cần sync, nhận dữ liệu song song bất kỳ | Không hiểu khái niệm frame | [DỰ ÁN KHÁC] FPGA → MCU, ADC song song |
| I. GPIO + timer + DMA (không dùng DCMI) | PCLK kích timer → DMA đọc GPIOx->IDR | Dùng trên MCU không có DCMI | Tốc độ thấp, nhạy jitter | [DỰ ÁN KHÁC] STM32F1/G0 + camera; hiểu bản chất DVP |

**Chọn cho dự án:**
- Chụp ảnh/video: **G**, kết hợp với **E** khi frame vượt NDTR hoặc cần chuyển sang SDRAM (Phase 2).
- Viewfinder: **D** (có xử lý) hoặc **F** (zero-copy), quyết định bằng số đo ở L6.6.

## 4. Lab

### L6.1 – Snapshot QVGA RGB565 + test pattern (lõi)
1. Cảm biến ở QVGA RGB565 + color bar (L5.5). DCMI snapshot, DMA normal → buffer 153 600 B ở AXI SRAM (căn 32 B, vùng non-cacheable).
2. Sau ngắt FRAME: kiểm tra từng cột sọc có đúng giá trị không (viết hàm `verify_colorbar()`).
3. Gửi frame lên PC rồi dùng **script Python của bạn** dựng lại ảnh RGB565 → PNG.
   **Tính trước thời gian gửi:** 153 600 byte × 10 bit/byte (UART có bit start/stop) = 1.54 Mbit.
   - Ở 115 200 baud: ≈ **13 giây/frame**. Chạy được nhưng rất chậm.
   - Ở 2 Mbaud (adapter **CH340G** chịu tới 2 Mbaud; CP2102 thường chỉ tới khoảng 921.6 kbaud, CP2102N tới 3 Mbaud;
     xem datasheet adapter): ≈ 0.8 s/frame.
   - Qua USB CDC (sau Ch.12): khoảng 0.15–0.2 s/frame.
   - Mẹo khi đang bring-up: chỉ gửi 1 dòng giữa ảnh, hoặc giảm còn 80×60 bằng crop của DCMI.

**Đạt:** ảnh color bar đúng màu trên PC; verify 100/100 frame.
**⚑ Bẫy:** byte order RGB565 (big/little endian); nếu màu "gần đúng nhưng sai", hãy đảo byte.

### L6.2 – Bắt overrun có chủ đích (lõi)
1. Tăng PCLK của cảm biến từng nấc (đổi PLL cảm biến). Đếm cờ OVR mỗi giây.
2. Thêm "nhiễu bus": CPU `memcpy` liên tục vào AXI SRAM cùng lúc.
3. Thử: DMA FIFO off vs on + burst 4; đổi buffer sang SRAM1 (D2) vs AXI SRAM (D1); DMA priority Very High.

**Bảng:** PCLK | cấu hình DMA | vị trí buffer | có tải CPU | số OVR/s.
**Câu hỏi:** vì sao đặt buffer ở SRAM1 có thể giảm OVR? (gợi ý: đường đi DMA1 → AXI phải qua cầu D2→D1)

### L6.3 – Cách A: polling
Vô hiệu DMA, đọc `DCMI->DR` trong vòng lặp. Đo PCLK tối đa không overrun. So với L6.2. Ghi kết luận 3 dòng.

### L6.4 – Continuous DBM (cách C) và theo dải (cách D) (lõi)
1. C: 2 buffer QVGA, ngắt TC đổi buffer, đếm fps thực và số frame CPU kịp xử lý.
2. D: buffer 2 × 16 dòng VGA, ở HT/TC tính tổng độ sáng từng dải (giả lập xử lý). Đo thời gian xử lý mỗi dải so với thời gian dải kế tiếp đến.

**Đạt:** bảng fps, thời gian xử lý / thời gian có sẵn (phải < 1, ghi biên an toàn).

### L6.5 – JPEG mode (lõi, cách G)
1. Cảm biến: JPEG 640×480, rồi 1280×720, rồi 2592×1944 (chất lượng thấp để vừa RAM).
2. DCMI `JPEG=1`, DMA normal với kích thước max (ví dụ 200 KB).
3. Sau FRAME: số byte nhận được = (số word đã nạp vào NDTR lúc bắt đầu − NDTR còn lại) × 4. Tìm FFD8 ở đầu và **FFD9 cuối**; ghi chú phần đệm sau FFD9.
4. Lưu ra UART/PC, mở bằng trình xem ảnh.

**Bảng:** độ phân giải × chất lượng (thanh ghi QS) → kích thước file, có FFD9 không.
**Câu hỏi:** điều gì xảy ra nếu frame JPEG lớn hơn buffer? DMA báo gì? Bạn phát hiện bằng cách nào?

### L6.6 – Viewfinder zero-copy (cách F) – làm cùng Ch.07
DMA đích = địa chỉ data LCD trên FMC, tắt tăng địa chỉ đích. Cảm biến QVGA RGB565. Đo fps hiển thị, có rách hình không.

### L6.7 – MDMA linked-list (cách E)
DMA1 circular → 2 × 8 KB ở SRAM1; MDMA được kích bởi cờ TC/HT của stream đó, copy sang buffer 300 KB ở AXI SRAM.
Kiểm tra toàn vẹn bằng CRC của frame test pattern.

### L6.8 – [DỰ ÁN KHÁC] GPIO + timer + DMA (cách I)
PCLK vào chân ETR/TI của timer, timer phát request DMA, DMA đọc `GPIOx->IDR` (8 bit thấp) vào buffer. Hạ PCLK cảm biến
xuống mức thấp nhất. Tìm PCLK tối đa còn đúng dữ liệu. So với DCMI.

### L6.9 – [DỰ ÁN KHÁC] PSSI (bỏ qua trên H750)
Chỉ làm khi có chip H72x/73x (ví dụ PCB Phase 2 nếu chọn H723): nhận dữ liệu từ một MCU khác hoặc từ chính GPIO của board (loopback). Viết vài dòng so sánh với DCMI.

## 5. Nâng cao
- **Đo độ trễ "photon tới bộ nhớ"**: từ VSYNC bắt đầu frame tới khi CPU có frame. Cần cho tính shutter lag (Ch.10).
- **Ưu tiên AXI và QoS**: điều chỉnh để DCMI-DMA thắng khi tranh bus với DMA2D/LCD. AN4891 + RM.
- **DCMI crop làm zoom số** và **byte select làm decimation**: preview từ frame lớn mà không cần đổi chế độ cảm biến.
- **Ghép frame JPEG streaming**: xử lý frame JPEG theo chunk trong circular buffer mà không cần biết trước độ dài
  (tìm FFD9 trên ranh giới chunk). Chuẩn bị cho Ch.11.
- Thống kê **frame lỗi**: CRC/ checksum test pattern liên tục trong 1 giờ, đếm lỗi bit. Đây là kiểm thử độ tin cậy.

## 6. Tự kiểm tra
1. Frame QVGA RGB565 có 153 600 B. NDTR với word là 38 400 → vừa. Với VGA thì sao? Bạn chia thế nào để dùng DBM?
2. Bạn thấy ảnh bị lệch ngang dần xuống dưới (mỗi dòng trượt vài pixel). Nguyên nhân khả dĩ (gợi ý: số byte/dòng, mất byte khi overrun)?
3. JPEG mode: vì sao không dùng ngắt LINE để đếm dòng như chế độ thường?
4. DMA ghi frame vào vùng **cacheable** và bạn invalidate sau ngắt FRAME. Ảnh vẫn có vài dải sai ngẫu nhiên. Nghi phạm là gì?
5. PCLK = 24 MHz, RGB565, HREF chiếm 60% thời gian dòng. Băng thông trung bình và đỉnh là bao nhiêu? DMA phải đáp ứng con số nào?

## 7. Tài liệu
- **AN5020** (DCMI trên STM32): có ví dụ cấu hình, bảng băng thông, JPEG mode.
- RM0433: DCMI, DMA, DMAMUX, MDMA.
- AN4891: hiệu năng bus/DMA.
- Video: `STM32H7 OLT DCMI`, `STM32H7 OLT DMA`, `STM32H7 OLT MDMA`, `controllerstech DCMI`.

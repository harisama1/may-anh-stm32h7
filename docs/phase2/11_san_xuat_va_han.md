# Ch.11 – Sản xuất và lắp ráp: file, DFM, đặt mạch, 5 cách hàn

> **Vì sao cần cho máy ảnh:** Board thiết kế đúng nhưng hàn LQFP144 bị chập chân thì vẫn không chạy. Cách lắp ráp phải
> chọn **trước** khi chốt footprint (pad HandSolder hay chuẩn).
>
> **Cần học trước:** Ch.10 (G4) · **Thời gian ước tính:** lõi 6 h (+ thời gian hàn) · rộng thêm 6 h
>
> **Kết quả bàn giao:** Bộ file sản xuất đã kiểm, đơn đặt PCB + stencil, linh kiện đủ, board đã lắp.

## 1. Mục tiêu

- Xuất đúng và kiểm bộ file sản xuất.
- Hiểu luật DFM của nhà sản xuất và chi phí.
- So sánh 5 cách lắp ráp, luyện hàn gói khó trước khi hàn board thật.

## 2. Nguyên lý

### 2.1 Bộ file
Gerber (mỗi lớp đồng, solder mask, silkscreen, paste, Edge.Cuts), file khoan (Excellon, PTH/NPTH), **pick-and-place**
(nếu PCBA), **BOM**, **bản vẽ lắp ráp** (PDF vị trí + giá trị), file stackup + yêu cầu trở kháng.

### 2.2 DFM
Luật tối thiểu của nhà sản xuất (dây/khe, via, annular ring, khoảng cách mép, solder mask dam giữa chân LQFP 0.5 mm…)
[CHƯA KIỂM số của từng nhà]. `kroute` đã sinh luật IPC; đặt luật DRC **chặt hơn** luật nhà sản xuất.

## 3. Các cách lắp ráp

| Cách | Dụng cụ | Ưu | Nhược | Khi nào |
|---|---|---|---|---|
| A. **Mỏ hàn + flux + kéo (drag soldering)** | Mỏ hàn đầu dao/móng ngựa, flux, bấc hút | Rẻ, học được kỹ năng thật | Chậm; rủi ro chập chân LQFP | **Dự án**, luyện trước |
| B. Hot air | Máy khò | Hàn/tháo QFN, sửa | Dễ thổi bay linh kiện nhỏ | Kết hợp |
| C. **Stencil + kem hàn + bếp nhiệt (hot plate)** | Stencil thép, kem hàn, hot plate | Đều, nhanh, đẹp với board 1 mặt | Cần stencil, hot plate | **Đáng làm cho board này** |
| D. Lò reflow mini (lò nướng cải tiến có PID) | Lò + controller | Gần chuẩn công nghiệp | Phải tự làm/mua | [DỰ ÁN KHÁC] làm nhiều board |
| E. PCBA nhà sản xuất | — | Chất lượng ổn định, làm được BGA | Linh kiện phải có trong kho của họ (LCSC), khác "mua VN"; phí setup | Phase 4 (BGA) |

**Chọn:** C cho mặt trên + A cho sửa và linh kiện xuyên lỗ. Hoặc lai: PCBA phần nhỏ (passive) + tự hàn IC mua ở VN.

## 4. Lab

### L11.1 – Xuất và kiểm file (lõi)
Xuất Gerber + drill, mở bằng **viewer độc lập** (KiCad GerbView hoặc viewer của nhà sản xuất): kiểm từng lớp, lỗ, mép,
paste. Lỗi hay gặp: thiếu lớp paste, Edge.Cuts hở, lỗ NPTH thành PTH.

### L11.2 – Đặt hàng (lõi)
PCB 4 lớp, stackup đã chọn, trở kháng có kiểm soát (nếu muốn), màu, độ dày, stencil có khung hoặc không. Ghi lại giá, thời
gian, mã đơn hàng vào nhật ký. Tag git `p2-rev-a-order`.

### L11.3 – Luyện hàn (lõi)
Mua board tập hàn LQFP + TSOP (hoặc board hỏng). Luyện kéo hàn LQFP 0.5 mm, kiểm chập bằng kính lúp/microscope và đồng hồ.
Ghi số lần chập/hở.

### L11.4 – Lắp ráp theo khối (lõi)
Không lắp tất cả một lần. Thứ tự: **khối nguồn** → đo (Ch.12) → MCU + thạch anh + debug → đo → SDRAM → camera/LCD/SD/USB.
Mỗi khối có kiểm tra trước khi lắp khối tiếp theo.

### L11.5 – [Rộng] Hồ sơ nhiệt hot plate
Dùng cặp nhiệt đo nhiệt độ board trên hot plate, so với profile của kem hàn (datasheet kem hàn). Điều chỉnh.

## 5. Nâng cao
- **Panel và tab** (`kpanel`) khi làm nhiều board.
- **Kiểm tra quang học** (AOI) tự làm: chụp ảnh board, so với render.
- **Hàn BGA** (chuẩn bị Phase 4): reballing, X-ray (thuê dịch vụ).

## 6. Tự kiểm tra
1. Bạn quên lớp paste khi đặt stencil. Hậu quả?
2. Vì sao lắp và kiểm khối nguồn trước khi hàn MCU?
3. Chân LQFP bị chập do cầu thiếc. Cách sửa không làm hỏng pad?

## 7. Tài liệu
- Trang DFM/capability của nhà sản xuất; IPC-A-610 (tiêu chuẩn chấp nhận mối hàn) ở mức hình ảnh.
- Datasheet kem hàn (profile nhiệt).
- Video: `drag soldering LQFP`, `hot plate reflow stencil`, **Phil's Lab** `JLCPCB order assembly`, `Louis Rossmann soldering` (kỹ năng).

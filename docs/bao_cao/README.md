# Hướng dẫn viết báo cáo dự án máy ảnh

> Báo cáo của dự án này là **tự tổng kết + công bố trên GitHub** (đã chốt khi audit). Người đọc là: chính bạn sau này,
> người muốn làm lại dự án, và người xem portfolio của bạn. Báo cáo tốt phải trả lời được: **làm gì, vì sao chọn
> như vậy, đo được gì, sai ở đâu, học được gì**, và mọi con số đều kiểm lại được.

## 1. Mục lục

| # | Chương | Nội dung |
|---|---|---|
| 01 | [01_thu_thap_bang_chung.md](01_thu_thap_bang_chung.md) | **Làm ngay từ hôm nay**: nhật ký, số đo thô, ảnh, commit, trích dẫn. Thiếu bước này thì cuối dự án không viết được |
| 02 | [02_cau_truc_bao_cao.md](02_cau_truc_bao_cao.md) | Có những báo cáo nào, mỗi báo cáo gồm chương gì, mỗi chương viết gì và lấy dữ liệu từ đâu |
| 03 | [03_viet_va_trinh_bay.md](03_viet_va_trinh_bay.md) | Cách viết: câu, bảng, hình, công thức, trích dẫn, số liệu sinh bằng script, thuật ngữ |
| 04 | [04_xuat_ban.md](04_xuat_ban.md) | Xuất .docx/.pdf, đưa lên GitHub: bản quyền, dữ liệu riêng tư, giấy phép, README |

Mẫu đi kèm (trong `~/workspace/may_anh/mau/`):
- `nhat_ky_mau.md`: mẫu một mục nhật ký lab
- `bang_do_mau.csv`: mẫu file số đo thô
- `bao_cao_khung.md`: khung báo cáo có sẵn câu hỏi gợi ý ở từng mục

## 2. Ý tưởng chính trong một trang

1. **Viết dần, không viết dồn.** Mỗi lab xong là có một mục nhật ký. Mỗi phase xong là có một báo cáo phase (ghép từ
   nhật ký). Báo cáo tổng kết cuối dự án ghép từ các báo cáo phase.
2. **Mỗi con số có nguồn**: hoặc trích tài liệu hãng (tên + mục + trang), hoặc là số đo (file CSV + commit + cách đo),
   hoặc là ước lượng (ghi **ASSUME** + lý do + cách sẽ đo).
3. **Số do script sinh ra**, không gõ tay: đo lại thì chạy lại script, báo cáo tự cập nhật.
4. **Nói rõ cái chưa làm được**: "chưa đo vì không có oscilloscope" có giá trị hơn một con số bịa.
5. **Kết luận trước, chi tiết sau**: người đọc phải biết kết quả ngay ở trang đầu.

## 3. Các cách tổ chức việc viết

| Cách | Mô tả | Ưu | Nhược | Hợp với |
|---|---|---|---|---|
| A. Viết một lần ở cuối | Làm xong mới viết | Không tốn thời gian giữa chừng | Quên lý do quyết định, mất số đo, ảnh thiếu. Gần như luôn thất bại với dự án dài | Dự án vài ngày |
| B. **Nhật ký liên tục + báo cáo theo phase + tổng kết** | Ba tầng, tầng trên ghép từ tầng dưới | Không mất thông tin, mỗi phase có sản phẩm riêng | Phải giữ kỷ luật ghi nhật ký | **Dự án này** |
| C. Viết báo cáo như "tài liệu sống" sửa liên tục | Một file lớn cập nhật mãi | Luôn mới | Khó biết bản nào đã review; dễ rối | Dự án nhóm có người biên tập |
| D. Blog/bài viết từng phần | Mỗi lab một bài | Chia sẻ sớm, nhận phản hồi | Rời rạc, khó thành báo cáo | Kết hợp với B nếu muốn chia sẻ |

**Chọn B.** Nếu bạn muốn chia sẻ dần thì thêm D (mỗi phase một bài viết ngắn dẫn link repo).

## 4. Lịch viết (gắn với gate)

| Thời điểm | Viết gì | Dùng gì |
|---|---|---|
| Sau mỗi lab | 1 mục nhật ký (15–30 phút) | `mau/nhat_ky_mau.md` |
| Gate G1, G2 | Ghi chú bàn giao (pin map, bảng dòng, độ trễ thẻ) | Nhật ký Ch.00, 08, 14 Phase 1 |
| Xong Phase 1 | **Báo cáo Phase 1** | Ch.02 §3 |
| Gate G3 (review schematic) | Báo cáo thiết kế phần cứng (bản review) | Ch.02 §4 |
| Xong Phase 2 | **Báo cáo Phase 2** | Ch.02 §4 |
| Xong Phase 3, 4 | Báo cáo Phase 3, Phase 4 | Ch.02 §5–6 |
| Cuối dự án | **Báo cáo tổng kết** + README repo | Ch.02 §7, Ch.04 |

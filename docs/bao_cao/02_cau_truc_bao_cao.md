# Ch.02 – Cấu trúc các báo cáo: viết gì, lấy dữ liệu từ đâu

> Dự án có **5 báo cáo**: một cho mỗi phase + một tổng kết. Chương này cho khung từng báo cáo, và với mỗi mục: **viết
> gì**, **lấy từ đâu**, **câu hỏi gợi ý**. Khung trống có sẵn ở `mau/bao_cao_khung.md`.

## 1. Thứ tự chung của mọi báo cáo (người đọc trước)

1. **Tóm tắt (½ trang)**: mục tiêu, kết quả chính bằng số, trạng thái (đạt/chưa đạt), rủi ro lớn nhất.
2. **Yêu cầu và trạng thái**: bảng yêu cầu (ID từ `00_yeu_cau.md`) → đạt/chưa → bằng chứng (link mục).
3. **Kiến trúc và quyết định**: sơ đồ khối + bảng quyết định (chọn gì, các cách khác, vì sao, nguồn).
4. **Chi tiết từng khối**: nguyên lý ngắn → cách làm → số đo → so với dự đoán.
5. **Kiểm chứng**: thang 4 bậc, cái gì đã kiểm, **cái gì chưa kiểm**.
6. **Vấn đề gặp phải**: triệu chứng → nguyên nhân gốc → cách sửa → cách phòng.
7. **Rủi ro còn lại và câu hỏi mở.**
8. **Bài học** (cái gì làm lại sẽ khác).
9. **Phụ lục**: bảng đầy đủ, trích dẫn, cách tái lập (lệnh build, lệnh vẽ đồ thị).

Kết luận đặt **trước** phần dẫn giải. Người đọc chỉ có 5 phút phải hiểu được dự án từ mục 1–2.

## 2. Bảng quyết định: trái tim của báo cáo học thuật

Vì dự án này "học mọi cách", mỗi quyết định nên được trình bày bằng bảng:

| Bài toán | Các cách đã thử | Số đo (trích nhật ký) | Chọn | Vì sao | Khi nào cách khác tốt hơn |
|---|---|---|---|---|---|
| Lấy frame camera | Polling, snapshot, DBM, theo dải, JPEG, MDMA, GPIO+timer… | L6.2–L6.8 | JPEG + MDMA | … | GPIO+timer cho MCU không có DCMI |

Cột cuối thể hiện bạn hiểu **phạm vi đúng** của mỗi cách, đây là giá trị học thuật chính.

## 3. Báo cáo Phase 1 – Firmware trên module

| Mục | Viết gì | Lấy từ |
|---|---|---|
| Tóm tắt | Firmware v0.1 làm được gì, số chính (fps preview, shutter lag, fps video, drop, dòng) | Capstone P1 bảng T1–T17 |
| Yêu cầu | C1–C8 + F1–F6 liên quan | Capstone P1 §1 |
| Kiến trúc phần mềm | Sơ đồ tầng, active object, statechart, luồng buffer, bản đồ bộ nhớ | `ARCHITECTURE.md` |
| Quyết định theo chương | Một bảng quyết định cho mỗi chương 01–15 | Nhật ký từng chương |
| Kiểm chứng | 4 bậc của capstone + bảng T1–T17 | Capstone P1 §4 |
| Bàn giao cho Phase 2 | Pin map, bảng dòng, histogram độ trễ thẻ, mô phỏng buffer | Gate G1, G2 |
| Bài học | 4 câu tự đánh giá cuối capstone P1 | Capstone P1 §6 |

**Câu hỏi gợi ý:** Cách nào bạn dự đoán sai nhiều nhất? Lỗi nào tốn thời gian nhất và vì sao? Cache/DMA đã dạy bạn điều gì?

## 4. Báo cáo Phase 2 – PCB

Có **hai phiên bản**: bản review trước khi đặt mạch (gate G3/G4) và bản cuối sau khi đo board.

| Mục | Viết gì | Lấy từ |
|---|---|---|
| Tóm tắt | Board rev A: đạt/chưa B1–B8, thời gian pin thật, lỗi chính | Capstone P2 |
| Sơ đồ khối + cây nguồn + ngân sách | Hình + bảng có số | Ch.01 P2, `power_budget.py` |
| Từng khối (nguồn, MCU, bộ nhớ, camera/LCD, SD/USB/UI) | Mạch chọn, các cách khác, tính toán, trích trang datasheet, mô phỏng | Ch.02–06 P2, `calc_report.md`, `sim/` |
| Stackup, floorplan, đặt linh kiện, đi dây | Hình từng lớp, bảng luật đã áp dụng + nguồn | Ch.08–10 P2 |
| Kiểm chứng | Bậc 1–4: bảng tính, ERC/net/checklist, mô phỏng, bring-up + đo | Ch.07, 12, 13 P2 |
| Bảng tính vs đo | Mọi số tính ở trên có số đo bên cạnh | Ch.13 L13.1 |
| Errata rev A, kế hoạch rev B | Từ `errata_revA.md` | Ch.12–13 P2 |
| BOM + chi phí | Link VN, giá | Ch.07 L7.6 |

**Câu hỏi gợi ý:** Bậc kiểm chứng nào bắt được nhiều lỗi nhất? Lỗi nào lọt tới board thật, và bậc nào *lẽ ra* bắt được?

## 5. Báo cáo Phase 3 – Xử lý ảnh và AI

| Mục | Viết gì | Lấy từ |
|---|---|---|
| Tóm tắt | A1–A8 đạt/chưa, ảnh trước/sau tiêu biểu | Capstone P3 |
| Phương pháp đánh giá | Bộ ảnh thử, thước đo, quy trình "PC trước MCU sau" | Ch.00 P3 |
| Mỗi bài toán (ISP, AE, AWB, AF, lọc, cảnh, mặt) | Bảng các thuật toán × thước đo × thời gian M7; ảnh minh hoạ; kết luận | Ch.01–09 P3 |
| Tối ưu | Bậc thang tối ưu có số | Ch.06 P3 |
| ML | Dữ liệu (cách thu, chia tập, giấy phép), mô hình, lượng tử hoá, 4 cách triển khai | Ch.07–09 P3 |
| Thử thực tế | Bảng R1–R9 | Capstone P3 |

**Lưu ý đạo đức:** không đăng ảnh khuôn mặt người khác chưa đồng ý; ghi giấy phép mọi bộ dữ liệu.

## 6. Báo cáo Phase 4 – STM32N6

Trọng tâm: **bảng so sánh v1 vs v2** (Capstone P4 §3) và phần "giả thuyết Phase 3 về N6 đúng hay sai".

## 7. Báo cáo tổng kết dự án

Không chép lại các báo cáo phase. Gồm:
1. Tóm tắt toàn dự án (1 trang): máy ảnh làm được gì, hai phiên bản, số chính.
2. Hành trình: sơ đồ thời gian các phase, gate, số giờ thực tế vs ước tính (từ nhật ký).
3. Bảng so sánh v1 vs v2.
4. 10 bài học lớn nhất (mỗi bài: tình huống → bài học → bằng chứng).
5. Bản đồ kiến thức: những gì đã làm chủ (gắn với chương), những gì còn yếu.
6. Link tới các báo cáo phase và repo.

## 8. Lab

### LB.3 – Báo cáo thử nhỏ (làm sau Phase 1 Ch.04)
Viết một "báo cáo mini" 2–3 trang chỉ cho chương nút bấm (Ch.04): tóm tắt, bảng 7 cách chống dội, số đo, chọn gì, vì sao.
Gửi tôi để nhận góp ý **trước khi** phải viết báo cáo lớn.

### LB.4 – Báo cáo Phase 1
Dùng `mau/bao_cao_khung.md`, điền theo §3.

## 9. Tự kiểm tra
1. Người đọc chỉ đọc trang đầu. Họ cần biết những gì?
2. Vì sao mục "Kiểm chứng" phải ghi cả cái **chưa** kiểm?
3. Báo cáo tổng kết khác báo cáo phase ở điểm nào?

# Ch.03 – Viết và trình bày: câu, bảng, hình, số liệu, trích dẫn

> Mục tiêu của chương này: báo cáo **đọc nhanh, tin được, kiểm lại được**.

## 1. Câu và đoạn

- Một đoạn một ý. Câu đầu đoạn nói ý chính.
- Viết số cụ thể thay vì tính từ: "ghi thẻ tối đa 310 ms (L8.3)" thay vì "thẻ đôi khi rất chậm".
- Tiếng Việt là chính. Thuật ngữ tiếng Anh giữ nguyên khi đó là tên chuẩn (DCMI, DMA, overrun), giải thích lần đầu xuất
  hiện, và đưa vào bảng thuật ngữ ở phụ lục (dùng lại `phase1/thuat_ngu.md`).
- Tránh chữ thừa: "rất", "cực kỳ", "hoàn toàn", "có thể nói rằng".
- Phân biệt rõ ba loại khẳng định:
  - **Đã đo**: "Dòng khi quay: 412 mA (L14.2, commit a1b2c3d)."
  - **Theo tài liệu**: "FMC hỗ trợ SDRAM 16 bit (RM0468 §x, tr. y)."
  - **Ước lượng**: "**ASSUME** hiệu suất buck-boost 88% (đồ thị DS tr. z ở 400 mA); sẽ đo ở L13.1."

## 2. Bảng

Dùng bảng cho dữ liệu nhiều mục; dùng đoạn văn cho lập luận. Mỗi bảng có:
- Tiêu đề nói kết luận ("Bảng 3 – Ghi 32 KB căn cluster nhanh hơn 512 B tới 9 lần"), không chỉ "Bảng 3 – Kết quả".
- Đơn vị trong tiêu đề cột.
- Một **cột so sánh với mốc** (baseline/cách đơn giản nhất) để thấy giá trị của từng cải tiến.
- Nguồn dữ liệu (file CSV / mục nhật ký) ở dưới bảng.

## 3. Hình

| Loại | Công cụ gợi ý | Ghi chú |
|---|---|---|
| Sơ đồ khối, statechart | draw.io (file `.drawio` lưu trong repo) | Xuất PNG/SVG, giữ file gốc |
| Đồ thị số liệu | Python matplotlib từ CSV | Script trong repo, vẽ lại bằng một lệnh |
| Ảnh logic analyzer | Chụp màn hình PulseView | Chú thích kênh và vạch đo |
| Ảnh board, ảnh chụp | Điện thoại / máy ảnh của dự án | Đủ sáng, có thước đo kích thước nếu cần |
| Schematic, layout | `kicad-cli` xuất PDF/SVG | Phiên bản khớp commit |
| Sơ đồ đơn giản trong văn bản | ASCII trong khối code (≤ 80 cột) | Như trong các tài liệu hướng dẫn |

Mỗi hình có chú thích nói **người đọc cần thấy gì** ("Hình 5 – SDCLK có ringing 0.6 V ở cạnh lên khi không có điện trở nối tiếp").

## 4. Số liệu sinh bằng script

**Vì sao:** số gõ tay sẽ lệch với số đo khi bạn đo lại; số do script sinh thì luôn khớp.

| Cách | Mô tả | Ưu | Nhược |
|---|---|---|---|
| A. Gõ tay | Copy số vào báo cáo | Nhanh lúc đầu | Lệch, không kiểm lại được |
| B. **Script sinh bảng Markdown** từ CSV, báo cáo `include` bảng đó | `make tables` | Luôn khớp, tái lập | Phải viết script |
| C. Notebook Jupyter xuất thành báo cáo | Số + giải thích chung | Hợp Phase 3 | Khó ghép vào báo cáo dài |
| D. Script sinh **cả** báo cáo từ dữ liệu thiết kế (như `design.py` ở đồng hồ sức khoẻ) | Mạnh nhất | Công sức lớn | Phần BOM, bảng linh kiện Phase 2 |

**Chọn B** (+ D cho bảng linh kiện/BOM Phase 2, + C cho Phase 3). Cách làm: script đọc CSV → ghi
`bao_cao/gen/<ten>.md` → báo cáo chính chèn nội dung file đó lúc build (bước ghép trong `md2docx.py` hoặc một script
`build_report.py` nhỏ).

## 5. Công thức

Viết công thức một lần, có đơn vị, rồi kết quả với số thật và nguồn:
`Buffer ≥ tốc độ × độ trễ tối đa = 4 MB/s × 0.31 s ≈ 1.24 MB (L8.3, L11.2)`.

## 6. Trích dẫn

- Tài liệu hãng: `RM0468 §<mục>, tr. <trang>` hoặc `DS STM32H723 Bảng <số>, tr. <trang>`. Trang phải là trang **bạn đã mở
  ra đọc**. Dùng skill `doc-reading` khi cần chắc chắn.
- Bài báo/sách: tác giả, tên, năm.
- Video: kênh, tên video, phút (dùng để giải thích, không làm chứng cứ cho thông số).
- Danh sách tài liệu đầy đủ ở phụ lục, có phiên bản tài liệu.

## 7. Thang kiểm chứng trong báo cáo

Mỗi khối/thuật toán có một bảng nhỏ:

| Bậc | Đã làm | Kết quả | Ghi chú |
|---|---|---|---|
| Tính toán | ✓ | Buffer 1.24 MB | `calc_report.md` |
| Review/ERC/unit test | ✓ | 0 lỗi | |
| Mô phỏng | ✓ | P(drop) < 10⁻⁶/h | L11.2 |
| Đo thực tế | ✗ | **Chưa đo trên PCB** | Chờ G5 |

## 8. Checklist trước khi coi báo cáo là xong

- [ ] Trang đầu đủ: mục tiêu, kết quả bằng số, trạng thái, rủi ro.
- [ ] Mọi yêu cầu có trạng thái + bằng chứng.
- [ ] Mọi con số có nguồn (đo/tài liệu/ASSUME).
- [ ] Mọi đồ thị vẽ lại được từ CSV trong repo.
- [ ] Mọi bảng quyết định có cột "khi nào cách khác tốt hơn".
- [ ] Có mục "chưa kiểm/chưa đo" trung thực.
- [ ] Thuật ngữ giải thích lần đầu; có phụ lục thuật ngữ.
- [ ] Không có ảnh/dữ liệu riêng tư, không có tài liệu có bản quyền bị chép nguyên (Ch.04).
- [ ] Đã đọc lại bản .docx/.pdf (bảng không vỡ, hình không mất).
- [ ] Đã nhờ một người khác (hoặc tôi) đọc và góp ý.

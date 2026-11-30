# Ch.04 – Xuất .docx/.pdf và công bố lên GitHub

## 1. Xuất file

Nguồn là Markdown; .docx sinh bằng công cụ của dự án:

```
cd ~/workspace/may_anh
~/tools/docvenv/bin/python tools/md2docx.py bao_cao/BaoCao_Phase1.docx \
    "Máy ảnh STM32H7" "Báo cáo Phase 1" bao_cao/phase1.md
```

PDF: mở .docx bằng LibreOffice → Export PDF, hoặc dòng lệnh:

```
flatpak run --filesystem=host org.libreoffice.LibreOffice --headless \
    --convert-to pdf --outdir bao_cao bao_cao/BaoCao_Phase1.docx
```

| Cách xuất | Ưu | Nhược |
|---|---|---|
| A. **Markdown → .docx (md2docx.py) → .pdf** | Một nguồn, đọc tốt trên GitHub và Word | Định dạng đơn giản |
| B. Viết thẳng trong Word | Định dạng tự do | Không diff được trong git, số liệu gõ tay |
| C. LaTeX | Công thức, trích dẫn đẹp | Học thêm; ít cần cho báo cáo kỹ thuật này |
| D. Trang web (GitHub Pages / MkDocs) | Đọc trên điện thoại, link chéo | Thêm bước dựng trang |

**Chọn A** (đã có công cụ). D là lựa chọn hay nếu muốn portfolio dạng web.

**Luôn mở và đọc bản .docx/.pdf** trước khi coi là xong: bảng rộng có thể vỡ, sơ đồ ASCII dài có thể bị thu nhỏ.

## 2. Những gì KHÔNG được đưa lên repo public

| Loại | Vì sao | Làm gì thay |
|---|---|---|
| PDF datasheet, reference manual, app note của hãng | Bản quyền của hãng | Bảng link tải + tên + phiên bản (như repo health-watch) |
| Firmware AF của OmniVision (blob) | Giấy phép không rõ | Hướng dẫn cách lấy |
| Ảnh có khuôn mặt người khác | Quyền riêng tư | Chỉ ảnh của bạn hoặc người đã đồng ý |
| Bộ dữ liệu có giấy phép cấm phân phối lại | Giấy phép | Script tải + link |
| **Khoá riêng ký firmware** | Bảo mật | Không bao giờ commit; dùng secret của CI |
| Email, số điện thoại, địa chỉ | Riêng tư | Dùng email noreply của GitHub cho commit |
| File cấu hình có mật khẩu/token | Bảo mật | `.gitignore`, kiểm trước khi push |

Trước khi chuyển repo sang public: tìm trong **toàn bộ lịch sử git** (không chỉ bản hiện tại), vì file đã xoá vẫn còn trong
lịch sử. Nếu có, phải làm sạch lịch sử hoặc tạo repo public mới chỉ chứa bản sạch (như cách làm ở health-watch).

## 3. Giấy phép (license)

| Phần | Gợi ý | Ghi chú |
|---|---|---|
| Firmware | MIT hoặc Apache-2.0 | Kiểm tương thích với thư viện dùng (FreeRTOS: MIT; FatFs: BSD-style; TinyUSB: MIT; HAL ST: BSD-3) |
| Phần cứng (KiCad) | CERN-OHL-P / -S / -W | Giấy phép dành cho phần cứng mở |
| Tài liệu, báo cáo | CC BY 4.0 | Người khác dùng lại phải ghi nguồn |

Đọc kỹ giấy phép của từng thư viện bên thứ ba bạn dùng và liệt kê trong `THIRD_PARTY.md`.

## 4. README của repo

Thứ tự gợi ý:
1. Một câu: dự án là gì. Một ảnh: máy ảnh + một tấm ảnh nó chụp.
2. Trạng thái (phase nào xong, phase nào đang làm).
3. Thông số chính (bảng ngắn có số).
4. Cấu trúc thư mục.
5. Cách build firmware, cách mở PCB, cách tái lập đồ thị.
6. Link báo cáo các phase (.pdf) và tài liệu hướng dẫn.
7. Giấy phép, lời cảm ơn, nguồn tham khảo chính.

## 5. Lab

### LB.5 – Kiểm "sạch" trước khi public
Script `check_public.sh`: tìm file `.pdf` của hãng, file khoá (`*.pem`, `*.key`), email, chuỗi dạng token trong toàn bộ lịch
sử git (`git log -p` hoặc công cụ như gitleaks). Kết quả phải rỗng.

### LB.6 – Phát hành
Tag `v1.0-phase1` khi báo cáo Phase 1 xong, đính kèm PDF báo cáo + file `.bin` firmware vào GitHub Release.

## 6. Tự kiểm tra
1. Bạn xoá `datasheets/*.pdf` ở commit mới nhất rồi chuyển repo sang public. Datasheet còn lộ không?
2. Vì sao phần cứng nên dùng giấy phép riêng (CERN-OHL) thay vì MIT?

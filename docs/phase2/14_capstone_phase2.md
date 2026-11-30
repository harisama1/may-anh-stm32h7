# Ch.14 – Bài tập lớn Phase 2: board máy ảnh rev A + thang kiểm chứng

> Toàn bộ Phase 2 là một bài tập lớn: bạn tự thiết kế board. Chương này gom tiêu chí đạt, thang kiểm chứng 4 bậc và
> những gì phải bàn giao. Tôi chỉ review, không vẽ thay.

## 1. Đặc tả board rev A

| ID | Yêu cầu | Kiểm chứng |
|---|---|---|
| B1 | Một board 4 lớp, STM32H723ZGT6 + SDRAM 16 bit, mọi khối của Phase 1 | Bring-up Ch.12 |
| B2 | Chạy từ LiPo 1S, sạc qua USB-C, có power-path, nút nguồn mềm | Ch.12 bước 5, 17 |
| B3 | Quay 720p30 MJPEG liên tục, drop < 0.1%/giờ (F2) | Test T5/T6 Phase 1 trên PCB |
| B4 | ≥ 2 h quay bằng pin (NF1) | Ch.13 L13.2 |
| B5 | Linh kiện mua được ở VN (trừ ngoại lệ có ghi lý do) | BOM Ch.07 L7.6 |
| B6 | Hàn tay được (không BGA, passive 0603 HandSolder) | Ch.11 |
| B7 | Mọi rail có test point và có cách cắt | Review |
| B8 | DRC 0/0/0, ERC 0 lỗi | Ch.07, Ch.10 |

## 2. Thang kiểm chứng 4 bậc

### Bậc 1 – Tính toán (trước layout)
| Mục | File | Đạt khi |
|---|---|---|
| Ngân sách dòng + pin | `power_budget.py` | Dung lượng pin chọn có biên ≥ 20% cho NF1 |
| Nguồn xung (L, C, ripple, I_peak) | `power_calc.py` | Mọi giá trị trong giới hạn datasheet có biên |
| Nhiệt IC sạc, LDO | `power_calc.py` | T_j < giới hạn − 20 °C ở 40 °C môi trường |
| Thạch anh | `xtal_calc.py` | Gain margin ≥ 5 |
| Mức logic camera | Ch.05 L5.2 | Biên ≥ 0.3 V, không vi phạm absolute max |
| Ràng buộc chiều dài SDRAM | Ch.04 L4.3 | Có số, có nguồn |

### Bậc 2 – ERC / review
| Mục | Đạt khi |
|---|---|
| ERC | 0 lỗi, cảnh báo có lý do |
| So net với pin map | 0 khác biệt |
| Checklist schematic | Không còn ✗ |
| Review chéo | Đã xử lý mọi góp ý |
| In 1:1 | Mọi đầu nối/khe vừa |

### Bậc 3 – Mô phỏng
| Mục | Công cụ | Đạt khi |
|---|---|---|
| Buck-boost bước tải | PSpice-for-TI / WEBENCH | Sụt áp không chạm BOR |
| Latch nút nguồn | KiCad ngspice | Đúng 3 kịch bản |
| Lọc nguồn camera | KiCad ngspice | Suy giảm ≥ mục tiêu ở tần số chuyển mạch |
| (Rộng) Ringing PCLK | KiCad ngspice | Có/không R nối tiếp, có kết luận |

### Bậc 4 – Đo trên board
Bảng bring-up Ch.12 (17 bước) + bảng tính vs đo Ch.13 + bảng test Phase 1 (T1–T17) chạy trên PCB.

## 3. Bàn giao
| Hạng mục | Nơi lưu |
|---|---|
| Project KiCad rev A (tag `p2-rev-a-order`) | `phase2_pcb/camera_main/` |
| PDF schematic, ảnh từng lớp, ảnh 3D | `phase2_pcb/docs/` |
| Các script tính toán + `calc_report.md` | `phase2_pcb/calc/` |
| Mô phỏng + ảnh kết quả | `phase2_pcb/sim/` |
| Checklist schematic/layout đã điền | `phase2_pcb/docs/` |
| BOM có link VN + giá | `phase2_pcb/bom/` |
| Bảng bring-up, errata rev A, bảng đo | `phase2_pcb/nhat_ky/` |
| Danh sách thay đổi rev B | `phase2_pcb/docs/revB_changes.md` |

## 4. Tự đánh giá sau Phase 2 (nguyên liệu cho báo cáo)
1. Ba quyết định thiết kế đúng nhờ có số đo Phase 1.
2. Ba lỗi của rev A: triệu chứng → nguyên nhân gốc → bậc kiểm chứng nào *lẽ ra* phải bắt được → sửa quy trình thế nào.
3. Công cụ tự động (kplace/kroute/kstitch) giúp được gì, không giúp được gì, ở board này.
4. Những khối nào tái dùng được cho Phase 4 (STM32N6)?

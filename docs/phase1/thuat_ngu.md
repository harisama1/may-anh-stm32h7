# Thuật ngữ (Anh → Việt)

Tài liệu giữ thuật ngữ tiếng Anh vì datasheet và reference manual viết bằng tiếng Anh, và bạn cần tra đúng từ. Bảng
này giải nghĩa từng từ bằng một câu. Gặp từ lạ trong chương nào thì tra ở đây trước.

## Lõi CPU và bộ nhớ
| Thuật ngữ | Nghĩa |
|---|---|
| Alignment (căn lề) | Dữ liệu nằm ở địa chỉ chia hết cho một số (4, 32…). Buffer DMA trên H7 cần căn 32 byte |
| AXI / AHB / APB | Các loại bus nối CPU với bộ nhớ và ngoại vi, từ nhanh nhất (AXI) đến chậm nhất (APB) |
| Barrier (DMB, DSB, ISB) | Lệnh bắt CPU hoàn tất các truy cập bộ nhớ trước khi làm tiếp |
| Bus matrix | "Ngã tư" nối các master (CPU, DMA) với các slave (RAM, flash, ngoại vi) |
| Cache line (dòng cache) | Đơn vị 32 byte mà cache đọc/ghi một lần |
| Clean (cache) | Đẩy dữ liệu đã sửa trong cache xuống RAM |
| Invalidate (cache) | Bỏ bản sao trong cache, lần đọc sau sẽ lấy từ RAM |
| Coherency (nhất quán) | CPU và DMA cùng thấy một giá trị cho cùng một ô nhớ |
| Domain (D1/D2/D3) | Các vùng của chip H7, mỗi vùng có bus, RAM, ngoại vi riêng |
| ECC | Mã sửa lỗi gắn với mỗi khối dữ liệu trong RAM/flash |
| Linker script | File mô tả bộ nhớ của chip và nơi đặt từng phần chương trình |
| Master / Slave | Bên chủ động truy cập (CPU, DMA) / bên bị truy cập (RAM, ngoại vi) |
| MPU | Bộ bảo vệ bộ nhớ: đặt quyền và kiểu cache cho từng vùng địa chỉ |
| Section (.text, .data, .bss) | Các phần của chương trình: code, biến có giá trị đầu, biến bằng 0 |
| Speculative read (đọc suy đoán) | CPU tự đọc trước dữ liệu mà nó đoán sắp cần |
| TCM (ITCM/DTCM) | RAM gắn sát lõi, nhanh nhất, không qua cache |
| VTOR | Thanh ghi chứa địa chỉ bảng vector ngắt |
| Write-back / Write-through | Cache ghi xuống RAM sau / ghi xuống RAM ngay |

## Ngắt, thời gian, phần mềm
| Thuật ngữ | Nghĩa |
|---|---|
| Atomic | Thao tác không thể bị ngắt chen vào giữa |
| Backpressure | Cơ chế báo cho bên gửi chậm lại khi bên nhận không kịp |
| Bounce (dội phím) | Tiếp điểm nút nảy nhiều lần khi bấm |
| Context switch | RTOS chuyển CPU từ task này sang task khác |
| Critical section | Đoạn code phải chạy không bị chen ngang |
| Deadlock | Hai task chờ nhau mãi |
| Fault (HardFault…) | Ngoại lệ khi CPU gặp lỗi: truy cập sai, lệnh sai |
| ISR | Hàm phục vụ ngắt |
| Jitter | Độ dao động của thời điểm một sự kiện so với lý tưởng |
| Latency (độ trễ) | Thời gian từ lúc yêu cầu đến lúc có kết quả |
| NVIC | Bộ điều khiển ngắt của Cortex-M |
| Overrun | Dữ liệu đến khi chỗ chứa còn đầy, nên dữ liệu bị mất |
| Preemptive | Task ưu tiên cao được cắt ngang task thấp |
| Priority inversion | Task cao bị task thấp gián tiếp chặn |
| Race condition | Kết quả sai vì hai luồng cùng truy cập một dữ liệu không có thứ tự |
| Ring buffer | Bộ đệm vòng: ghi tới cuối thì quay lại đầu |
| Run-to-completion | Mỗi sự kiện được xử lý xong mới lấy sự kiện tiếp theo |
| Active object | Khối phần mềm có hàng đợi sự kiện + máy trạng thái riêng |
| State machine / Statechart | Máy trạng thái / máy trạng thái phân cấp |
| Superloop | Vòng lặp `while(1)` gọi lần lượt các việc |
| Throughput | Lượng dữ liệu xử lý được mỗi giây |
| Watchdog | Bộ đếm reset chip nếu phần mềm không "báo còn sống" kịp |
| Zero-copy | Chuyển dữ liệu bằng cách đưa con trỏ, không chép |

## Ngoại vi và giao tiếp
| Thuật ngữ | Nghĩa |
|---|---|
| AF (alternate function) | Chức năng thay thế của chân GPIO (UART, SPI, DCMI…) |
| Burst | DMA truyền nhiều word liền nhau trong một lần chiếm bus |
| DCMI / DVP | Ngoại vi nhận ảnh song song của STM32 / chuẩn giao tiếp song song của cảm biến |
| DMA, stream, NDTR | Bộ chuyển dữ liệu không cần CPU; kênh của DMA; số phần tử còn phải chuyển |
| Double-buffer (DBM) | DMA luân phiên ghi hai buffer |
| FIFO | Hàng đợi phần cứng nhỏ: vào trước ra trước |
| FMC | Ngoại vi nối bộ nhớ ngoài (SRAM, SDRAM, LCD 8080) |
| HREF / HSYNC / VSYNC / PCLK | Tín hiệu dòng hợp lệ / đồng bộ dòng / đồng bộ frame / clock pixel |
| Kernel clock | Clock riêng cho phần lõi của một ngoại vi, khác clock bus |
| MCO | Chân xuất clock ra ngoài |
| MDMA | DMA chủ của H7, truy cập được TCM, có danh sách liên kết |
| PLL | Mạch nhân tần số từ thạch anh lên tần số cao |
| SCCB | Biến thể của I2C dùng cho cảm biến OmniVision |
| SDMMC / IDMA | Ngoại vi thẻ SD chế độ native / DMA riêng bên trong SDMMC |
| Strapping / BOOT0 | Chân chọn chế độ khởi động |
| TE (tearing effect) | Chân LCD báo đang quét màn hình, dùng chống rách hình |

## Ảnh, file, USB, bảo mật
| Thuật ngữ | Nghĩa |
|---|---|
| AE / AWB / AF | Tự động phơi sáng / cân bằng trắng / lấy nét |
| Bayer / demosaic | Lưới lọc màu trên cảm biến / nội suy ra màu đầy đủ |
| Binning / skipping | Gộp / bỏ bớt pixel để giảm độ phân giải, tăng fps |
| Container (AVI, MP4) | "Vỏ" chứa các frame video + thông tin thời gian |
| DCT / quantization / Huffman | Biến đổi tần số / làm tròn bỏ chi tiết / mã hoá nén trong JPEG |
| EXIF | Thông tin chụp (giờ, phơi sáng…) nhúng trong file JPEG |
| ISP | Bộ xử lý ảnh trong cảm biến |
| MJPEG | Video mà mỗi frame là một ảnh JPEG |
| Rolling shutter | Cảm biến đọc lần lượt từng dòng, không cùng lúc |
| Shutter lag | Độ trễ từ lúc bấm chụp đến lúc ảnh thật sự được ghi |
| Cluster / FAT | Đơn vị cấp phát của hệ thống file / bảng ghi chuỗi cluster |
| FTL / AU / garbage collection | Lớp ánh xạ trong thẻ SD / đơn vị quản lý của thẻ / dọn dẹp khối flash cũ |
| Enumeration | Quá trình máy tính nhận diện thiết bị USB |
| Descriptor / Endpoint | Bảng mô tả thiết bị USB / "cổng" dữ liệu của USB |
| CDC / MSC / DFU / UVC | Class USB: cổng COM ảo / ổ đĩa / nạp firmware / webcam |
| A/B slot, rollback | Hai vùng firmware luân phiên / quay về bản cũ khi bản mới lỗi |
| Anti-rollback | Chặn nạp lại bản firmware cũ hơn |
| RDP / WRP | Khoá đọc flash / khoá ghi flash bằng option byte |
| Signature (chữ ký số) | Chứng minh firmware do người giữ khoá riêng tạo ra |

## Kiểm thử
| Thuật ngữ | Nghĩa |
|---|---|
| Unit test | Kiểm từng hàm/module riêng, chạy trên PC |
| HIL (hardware-in-the-loop) | Kiểm tự động trên phần cứng thật, điều khiển bằng script |
| Fuzzing | Bơm dữ liệu ngẫu nhiên vào hàm để tìm lỗi crash |
| Soak test | Chạy liên tục nhiều giờ để tìm lỗi hiếm |
| Coverage | Tỉ lệ dòng code được test chạy qua |
| CI | Hệ thống tự build + test mỗi lần đẩy code lên GitHub |
| Bring-up | Lần đầu cho phần cứng/ngoại vi chạy |
| p50 / p99 / max | Giá trị mà 50% / 99% / 100% mẫu không vượt quá |

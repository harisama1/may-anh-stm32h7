# Môi trường làm Phase 1: danh sách bạn tự cài

Bạn tự cài và cấu hình (đây là một phần của bài học). Sau mỗi món, ghi phiên bản và đường dẫn vào bảng ở cuối file.

| Công cụ | Lấy ở đâu | Dùng cho | Kiểm tra đã cài đúng |
|---|---|---|---|
| Arm GNU Toolchain (`arm-none-eabi-gcc`, `gdb`, `objdump`, `size`) | developer.arm.com (bản x86_64 Linux, arm-none-eabi) hoặc trong STM32CubeCLT | Biên dịch, debug (Ch.01) | `arm-none-eabi-gcc --version` |
| STM32CubeCLT (có `STM32_Programmer_CLI`, ST-LINK GDB server) | st.com, cần tài khoản ST | Nạp/debug qua ST-Link, nạp qua UART/USB | `STM32_Programmer_CLI --version` |
| STM32CubeMX | st.com | Sinh code khởi tạo, chọn chân, clock | Mở được, chọn được STM32H723ZGTx |
| OpenOCD | xPack OpenOCD trên GitHub (`xpack-dev-tools/openocd-xpack`) | Nạp/debug thay cho công cụ của ST | `openocd --version`, có file `target/stm32h7x.cfg` |
| PulseView | sigrok.org (AppImage) hoặc `sudo apt install pulseview` | Logic analyzer (Ch.00 L0.4 trở đi) | Mở được, chọn driver `fx2lafw`, thấy 8 kênh |
| stm32flash | Mã nguồn trên SourceForge, tự build bằng `make` | Nạp qua ROM bootloader UART (Ch.13 cấp 1) | `stm32flash -h` |
| dfu-util | Đã có sẵn trong hệ thống (0.11) | Nạp qua ROM bootloader USB DFU | `dfu-util -V` |
| VS Code: CMake Tools (`ms-vscode.cmake-tools`) | Marketplace | Build project CMake | Có trong `code --list-extensions` |
| VS Code: Cortex-Debug và/hoặc STM32Cube for VS Code | Marketplace | Debug trong VS Code | Đặt được breakpoint ở `main` |
| Thư viện ST cho H7 | CubeMX tự tải, hoặc GitHub STMicroelectronics (`cmsis-device-h7`, `stm32h7xx-hal-driver`) + ARM-software `CMSIS_6` | Header `stm32h723xx.h`, HAL/LL | Biên dịch được một file có `#include "stm32h7xx.h"` với `-DSTM32H723xx` |

## Quyền USB (cần `sudo`)

Đọc một file luật udev có sẵn (ví dụ `contrib/60-openocd.rules` trong thư mục OpenOCD), tìm hiểu `ATTRS{idVendor}`,
`ATTRS{idProduct}`, `MODE`, `GROUP`, `TAG+="uaccess"`. Rồi tự viết luật cho:
- ST-Link (đã có trong file của OpenOCD),
- logic analyzer (xem VID:PID bằng `lsusb`, trước và sau khi PulseView nạp firmware),
- STM32 ở chế độ USB DFU (xem `lsusb` khi board đang ở ROM bootloader).

Copy vào `/etc/udev/rules.d/`, `sudo udevadm control --reload-rules && sudo udevadm trigger`, rút ra cắm lại.

## Bảng ghi lại (bạn điền)

| Công cụ | Phiên bản | Đường dẫn | Ngày cài | Ghi chú / lỗi gặp |
|---|---|---|---|---|
| Arm GNU Toolchain | 14.3.Rel1 | `~/tools/arm-gnu-toolchain-14.3.rel1-x86_64-arm-none-eabi/` (lối tắt trong `~/.local/bin`) | 2026-12-06 | Claude cài theo yêu cầu |
| OpenOCD (xPack) | 0.12.0-7 | `~/tools/xpack-openocd-0.12.0-7/` | 2026-12-06 | Claude cài theo yêu cầu |
| PulseView | 0.4.2 | `~/tools/pulseview/` | 2026-12-06 | AppImage giải nén; đã bỏ `libgmodule`, `libselinux` đi kèm (xung đột glib của Ubuntu 26.04) |
| stm32flash | bản git mới nhất | `~/tools/stm32flash-src/` | 2026-12-06 | Build bằng `make` |
| dfu-util | 0.11 | `/usr/bin/dfu-util` | có sẵn | Luật udev DFU có sẵn trong `/lib/udev/rules.d/60-dfu-util.rules` |
| VS Code CMake Tools, Cortex-Debug | 1.25.10, 1.12.1 | extension | 2026-12-06 | Claude cài theo yêu cầu |
| Luật udev ST-Link, logic analyzer | — | `/etc/udev/rules.d/60-openocd.rules`, `61-logic-analyzer-fx2.rules` | bạn cài | — |
| STM32CubeProgrammer | | | | **Chưa cài**: cần tài khoản ST |
| STM32CubeMX | | | | **Chưa cài**: cần tài khoản ST |

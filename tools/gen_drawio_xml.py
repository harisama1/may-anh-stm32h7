#!/usr/bin/env python3
"""Sinh các hình draw.io cần đặt chính xác (giản đồ thời gian, cấu trúc file, bố cục bộ nhớ).

Chạy: python3 tools/gen_drawio_xml.py docs/img/drawio
Mỗi hình ra một file .drawio; xuất PNG bằng draw.io CLI (xem tools/build_diagrams.sh).
"""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BLUE = "fillColor=#dae8fc;strokeColor=#6c8ebf;"
YEL = "fillColor=#fff2cc;strokeColor=#d6b656;"
GRN = "fillColor=#d5e8d4;strokeColor=#82b366;"
RED = "fillColor=#f8cecc;strokeColor=#b85450;"
GRY = "fillColor=#f5f5f5;strokeColor=#666666;"
TXT = "text;html=1;align=left;verticalAlign=middle;fontSize=13;"


class D:
    def __init__(self):
        self.cells, self.n = [], 2

    def _id(self):
        self.n += 1
        return f"c{self.n}"

    def box(self, x, y, w, h, label, style=BLUE, extra="rounded=0;whiteSpace=wrap;html=1;fontSize=13;"):
        i = self._id()
        self.cells.append(f'<mxCell id="{i}" value="{escape(label, {chr(34): "&quot;"})}" style="{extra}{style}" '
                          f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def text(self, x, y, w, h, label, style=TXT):
        return self.box(x, y, w, h, label, "", style)

    def line(self, pts, style="endArrow=none;html=1;strokeWidth=2;"):
        i = self._id()
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        mid = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
        self.cells.append(f'<mxCell id="{i}" style="{style}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                          f'<mxPoint x="{x0}" y="{y0}" as="sourcePoint"/><mxPoint x="{x1}" y="{y1}" as="targetPoint"/>'
                          f'<Array as="points">{mid}</Array></mxGeometry></mxCell>')

    def wave(self, x0, ytop, h, unit, levels):
        """levels: danh sách (số đơn vị thời gian, mức 0/1). Vẽ dạng sóng vuông."""
        pts, x = [], x0
        for k, (dur, lv) in enumerate(levels):
            y = ytop if lv else ytop + h
            if k == 0:
                pts.append((x, y))
            else:
                pts.append((x, pts[-1][1]))
                pts.append((x, y))
            x += dur * unit
        pts.append((x, pts[-1][1]))
        self.line(pts)
        return x

    def edge(self, src, tgt, label="", extra="", points=None):
        i = self._id()
        pts = "" if not points else ('<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points) + "</Array>")
        st = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;fontSize=12;endArrow=block;endFill=1;"
              "labelBackgroundColor=#ffffff;" + extra)
        self.cells.append(f'<mxCell id="{i}" value="{escape(label, {chr(34): "&quot;"})}" style="{st}" edge="1" '
                          f'parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')
        return i

    def node(self, x, y, label, style=BLUE, w=170, h=48):
        return self.box(x, y, w, h, label, style, "rounded=1;whiteSpace=wrap;html=1;fontSize=13;arcSize=12;")

    def dot(self, x, y):
        return self.box(x, y, 20, 20, "", "fillColor=#333333;strokeColor=#333333;", "ellipse;html=1;")

    def snake(self, items, per_row, x0=0, y0=0, dx=200, dy=90, w=170, h=48):
        """Đặt chuỗi theo hình rắn: hàng chẵn trái→phải, hàng lẻ phải→trái; nối tuần tự."""
        ids = []
        for k, (label, st) in enumerate(items):
            r, c = divmod(k, per_row)
            if r % 2:
                c = per_row - 1 - c
            shape = "rhombus;whiteSpace=wrap;html=1;fontSize=12;" if st == "GATE" else "rounded=1;whiteSpace=wrap;html=1;fontSize=13;arcSize=12;"
            ids.append(self.box(x0 + c * dx, y0 + r * dy, w, h, label, RED if st == "GATE" else st, shape))
        for a, b in zip(ids, ids[1:]):
            self.edge(a, b)
        return ids

    def save(self, name):
        xml = ('<mxGraphModel adaptiveColors="auto"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               + "".join(self.cells) + "</root></mxGraphModel>")
        open(f"{OUT}/{name}.drawio", "w", encoding="utf-8").write(xml)
        print("wrote", name)


def dvp_timing():
    d = D()
    u = 16
    d.text(0, 0, 700, 24, "<b>a) Mức frame</b> (cực tính VSYNC/HREF chọn trong cấu hình, kiểm bằng logic analyzer)")
    x0, y = 110, 40
    d.text(0, y, 100, 30, "VSYNC")
    d.wave(x0, y, 26, u, [(2, 0), (2, 1), (30, 0), (2, 1), (2, 0)])
    y += 50
    d.text(0, y, 100, 30, "HREF")
    lv = [(6, 0)]
    for _ in range(4):
        lv += [(4, 1), (2, 0)]
    lv += [(4, 0), (4, 1), (6, 0)]
    d.wave(x0, y, 26, u, lv)
    d.text(x0 + 6 * u, y + 32, 400, 22, "mỗi xung HREF = một dòng ảnh; giữa hai xung VSYNC = một frame", TXT + "fontSize=12;")
    d.text(x0 + 30 * u, y - 2, 40, 30, "...")
    # b) mức dòng
    y += 80
    d.text(0, y, 700, 24, "<b>b) Phóng to một dòng</b>: mỗi cạnh lấy mẫu của PCLK chốt một byte trên D[7:0]")
    y += 36
    d.text(0, y, 100, 30, "HREF")
    d.wave(x0, y, 26, u, [(2, 0), (30, 1), (4, 0)])
    y += 50
    d.text(0, y, 100, 30, "PCLK")
    d.wave(x0, y, 26, u, [(2, 0)] + [(1, 1), (1, 0)] * 17)
    y += 50
    d.text(0, y, 100, 30, "D[7:0]")
    labels = ["B0", "B1", "B2", "B3", "B4", "B5", "...", "Bn"]
    xs = x0 + 2 * u
    for k, lb in enumerate(labels):
        d.box(xs + k * 2 * u, y, 2 * u - 2, 26, lb, GRY if lb == "..." else BLUE)
    d.text(x0, y + 34, 640, 22, "RGB565: 2 byte = 1 pixel. Ở PCLK 24 MHz byte đến với tốc độ 24 MB/s trong lúc HREF hoạt động",
           TXT + "fontSize=12;")
    d.save("p1-dvp-timing")


def jpeg_struct():
    d = D()
    rows = [("FF D8", "SOI", "Bắt đầu ảnh", RED),
            ("FF E0 / FF E1", "APP0 / APP1", "JFIF, hoặc EXIF (cấu trúc TIFF bên trong)", YEL),
            ("FF DB", "DQT", "Bảng lượng tử hoá: 64 hệ số cho Y, 64 cho CbCr", BLUE),
            ("FF C0", "SOF0", "Baseline: cao, rộng, số thành phần, hệ số lấy mẫu (4:2:2, 4:2:0)", BLUE),
            ("FF C4", "DHT", "Bảng Huffman: DC/AC × Y/C", BLUE),
            ("FF DD", "DRI", "Restart interval (tuỳ chọn)", GRY),
            ("FF DA", "SOS", "Bắt đầu dữ liệu nén", BLUE),
            ("…", "Dữ liệu nén", "Byte FF trong dữ liệu được ghi thành FF 00", GRN),
            ("FF D9", "EOI", "Kết thúc ảnh", RED)]
    y = 0
    d.text(0, y, 160, 26, "<b>Mã marker</b>"); d.text(170, y, 140, 26, "<b>Tên</b>"); d.text(320, y, 420, 26, "<b>Ý nghĩa</b>")
    y += 30
    for code, name, desc, st in rows:
        h = 60 if name == "Dữ liệu nén" else 34
        d.box(0, y, 160, h, code, st)
        d.box(170, y, 140, h, f"<b>{name}</b>", st)
        d.box(320, y, 420, h, desc, "fillColor=#ffffff;strokeColor=#999999;", "rounded=0;whiteSpace=wrap;html=1;fontSize=13;align=left;spacingLeft=6;")
        y += h + 4
    d.save("p1-jpeg-cau-truc")


def avi_struct():
    d = D()
    d.box(0, 0, 640, 470, "", "fillColor=#ffffff;strokeColor=#333333;")
    d.text(10, 4, 600, 26, "<b>RIFF 'AVI '</b> (mọi chunk: 4 byte ID + 4 byte kích thước, little-endian, đệm cho chẵn)")
    d.box(20, 36, 600, 160, "", YEL)
    d.text(30, 40, 300, 24, "<b>LIST 'hdrl'</b>")
    d.box(40, 68, 560, 30, "'avih': µs/frame, tổng số frame, số stream, rộng, cao", "fillColor=#ffffff;strokeColor=#d6b656;")
    d.box(40, 106, 560, 80, "", "fillColor=#ffe6cc;strokeColor=#d79b00;")
    d.text(50, 108, 300, 22, "<b>LIST 'strl'</b>")
    d.box(60, 132, 260, 44, "'strh': 'vids', 'MJPG', fps, số frame", "fillColor=#ffffff;strokeColor=#d79b00;")
    d.box(330, 132, 260, 44, "'strf': BITMAPINFOHEADER (rộng, cao, 'MJPG')", "fillColor=#ffffff;strokeColor=#d79b00;")
    d.box(20, 206, 600, 190, "", BLUE)
    d.text(30, 210, 300, 24, "<b>LIST 'movi'</b> (dữ liệu video)")
    y = 238
    for lb in ["'00dc' + kích thước + frame JPEG 1", "'00dc' + kích thước + frame JPEG 2", "'00dc' + kích thước + frame JPEG 3"]:
        d.box(40, y, 560, 30, lb, "fillColor=#ffffff;strokeColor=#6c8ebf;")
        y += 36
    d.text(300, y - 2, 60, 30, "…")
    d.box(20, 406, 600, 54, "<b>'idx1'</b>: mỗi frame 16 byte ('00dc', cờ KEYFRAME, offset, kích thước). Ghi cuối cùng khi dừng quay", GRN)
    d.save("p1-avi-cau-truc")


def flash_layout():
    d = D()
    d.text(0, 0, 380, 24, "<b>Flash trong STM32H750</b> (128 KB = 1 sector)")
    d.text(0, 28, 110, 24, "0x0800 0000", TXT + "fontFamily=Courier New;fontSize=12;")
    d.box(120, 40, 260, 110, "<b>Bootloader</b><br>bật clock, bật QUADSPI memory-mapped,<br>kiểm tra image, nhảy sang app", RED)
    d.text(0, 138, 110, 24, "0x0802 0000", TXT + "fontFamily=Courier New;fontSize=12;")
    d.text(120, 160, 270, 60, "Chỉ 1 sector: cập nhật bootloader = xoá toàn bộ flash trong. Cứu bằng ROM bootloader (BOOT0)",
           TXT + "fontSize=11;whiteSpace=wrap;")
    x0 = 470
    d.text(x0, 0, 420, 24, "<b>Flash QSPI ngoài</b> (map vào 0x9000 0000, ví dụ 8 MB)")
    parts = [("0x9000 0000", "Slot A (app, chạy XIP)", BLUE, 3), ("0x9030 0000", "Slot B (app mới / staging)", GRN, 3),
             ("0x9060 0000", "Metadata (64 KB, ghi theo sector 4 KB)", YEL, 0.6), ("0x9061 0000", "Dữ liệu: font, icon, ...", GRY, 1.4)]
    y, unit = 40, 36
    for addr, name, st, n in parts:
        h = unit * n
        d.text(x0, y - 12, 110, 24, addr, TXT + "fontFamily=Courier New;fontSize=12;")
        d.box(x0 + 120, y, 260, h, f"<b>{name}</b>", st)
        y += h
    d.text(x0, y - 12, 110, 24, "0x9080 0000", TXT + "fontFamily=Courier New;fontSize=12;")
    d.text(x0 + 120, y + 12, 300, 40, "Dung lượng và địa chỉ là ví dụ [ASSUME]: theo chip flash thật trên board",
           TXT + "fontSize=11;")
    d.save("p1-bo-cuc-flash")

def struct_padding():
    d = D()
    d.text(0, 0, 520, 24, "<b>struct { uint8_t a; uint32_t b; }</b> trong bộ nhớ (căn lề 4 byte)",
           TXT + "fontFamily=Courier New;")
    cells = [("a", BLUE), ("đệm", GRY), ("đệm", GRY), ("đệm", GRY), ("b0", GRN), ("b1", GRN), ("b2", GRN), ("b3", GRN)]
    for k, (lb, st) in enumerate(cells):
        d.text(20 + k * 60, 30, 56, 20, f"+{k}", "text;html=1;align=center;fontSize=11;")
        d.box(20 + k * 60, 52, 56, 40, lb, st)
    d.text(20, 100, 520, 24, "sizeof = 8, không phải 5. Thứ tự byte b0..b3 là little-endian trên Cortex-M7", TXT + "fontSize=12;")
    d.save("p1-struct-padding")




def kien_truc():
    d = D()
    d.box(0, 0, 900, 210, "", "fillColor=#fffbe6;strokeColor=#d6b656;dashed=1;")
    d.text(10, 4, 300, 24, "<b>Nguồn điện</b>")
    usb = d.node(20, 50, "USB-C 5 V", YEL, 150)
    sac = d.node(240, 50, "Sạc LiPo + power-path", YEL, 190)
    bb = d.node(500, 50, "Buck-boost 3V3", YEL, 150)
    ldo = d.node(700, 50, "LDO 2.8 V và 1.5 V cho camera", YEL, 180, 56)
    pin = d.node(240, 140, "Pin LiPo 1S", YEL, 190)
    fg = d.node(20, 140, "Fuel gauge (I2C)", YEL, 150)
    d.edge(usb, sac); d.edge(sac, pin, "", "startArrow=block;startFill=1;"); d.edge(pin, fg, "", "endArrow=none;")
    d.edge(sac, bb); d.edge(bb, ldo)
    btn = d.node(20, 290, "5 nút bấm", BLUE, 150, 60)
    mcu = d.node(300, 280, "<b>STM32H7</b><br>dev: H750VBT6 (480 MHz, 128 KB flash)<br>PCB: chốt ở Phase 2", RED, 300, 80)
    cam = d.node(700, 290, "Camera OV5640<br>DCMI 8 bit + SCCB + XCLK", BLUE, 180, 60)
    d.edge(btn, mcu); d.edge(cam, mcu)
    d.edge(bb, mcu, "3V3", "dashed=1;exitX=0.5;exitY=1;entryX=0.75;entryY=0;")
    d.edge(ldo, cam, "AVDD, DVDD", "dashed=1;exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    xs = [0, 182, 364, 546, 728]
    labels = ["SDRAM 16 bit<br>(FMC)", "LCD 8080 8 bit<br>(FMC)", "Khe microSD<br>(SDMMC1 4 bit)", "USB-C dữ liệu<br>(USB OTG FS)", "Flash QSPI, tuỳ chọn<br>(OCTOSPI)"]
    for k, (x, lb) in enumerate(zip(xs, labels)):
        p = d.node(x, 450, lb, BLUE, 170, 56)
        both = "startArrow=block;startFill=1;" if k in (2, 3) else ""
        d.edge(mcu, p, "", both + f"exitX={0.1 + 0.2 * k:.1f};exitY=1;entryX=0.5;entryY=0;")
    d.save("yc-kien-truc")

def thu_tu_chuong():
    d = D()
    X = [0, 185, 370, 555, 740]
    W, H = 165, 44
    def n(c, r, lb, st):
        return d.node(X[c], r * 90, lb, st, W, H)
    c00 = n(0, 0, "00 Board, pin map", BLUE); c01 = n(1, 0, "01 Toolchain", BLUE); c01b = n(2, 0, "01b C cho embedded", BLUE)
    c02 = n(3, 0, "02 Bộ nhớ, cache, MPU", BLUE); c03 = n(4, 0, "03 Clock, debug, fault", BLUE)
    c05 = n(0, 1, "05 Cảm biến OV5640", YEL); c04 = n(2, 1, "04 GPIO, ngắt, nút", YEL); c08 = n(4, 1, "08 Thẻ SD, FatFs", YEL)
    c06 = n(0, 2, "06 DCMI + DMA", YEL); c09 = n(3, 2, "09 Kiến trúc phần mềm", GRN)
    c07 = n(0, 3, "07 Màn hình LCD", YEL); c14 = n(1, 3, "14 Năng lượng, đo dòng", GRN); c10 = n(2, 3, "10 Chụp ảnh JPEG", GRN)
    c12 = n(3, 3, "12 USB", GRN); c15 = n(4, 3, "15 Tin cậy, kiểm thử", GRN)
    c11 = n(2, 4, "11 Quay video AVI", GRN); c13 = n(3, 4, "13 Bootloader", GRN)
    c16 = d.node(X[2], 5 * 90, "<b>16 Bài tập lớn</b>", RED, W, H)
    for a, b in [(c00, c01), (c01, c01b), (c01b, c02), (c02, c03), (c03, c05), (c03, c04), (c03, c08), (c05, c06), (c06, c07),
                 (c06, c14), (c08, c14), (c04, c09), (c08, c09), (c09, c10), (c09, c12), (c09, c15), (c10, c11), (c12, c13),
                 (c11, c16), (c13, c16), (c14, c16), (c15, c16)]:
        d.edge(a, b)
    d.save("p1-thu-tu-chuong")


def chuoi_bien_dich():
    d = D()
    items = [("main.c", BLUE), ("main.i", BLUE), ("main.s<br>assembly Thumb-2", BLUE),
             ("main.o<br>ELF: section, symbol, relocation", BLUE)]
    labels = ["cpp: tiền xử lý (#include, #define)", "cc1: biên dịch", "as: hợp dịch"]
    ids = [d.node(0, k * 100, lb, st, 260, 52) for k, (lb, st) in enumerate(items)]
    for a, b, lb in zip(ids, ids[1:], labels):
        d.edge(a, b, lb)
    ld = d.box(0, 400, 260, 56, "<b>ld + linker script</b>", YEL, "rhombus;whiteSpace=wrap;html=1;fontSize=13;")
    lib = d.node(340, 402, "libc.a, libgcc.a, các .o khác", YEL, 230, 52)
    elf = d.node(0, 510, "firmware.elf<br>địa chỉ tuyệt đối", GRN, 260, 52)
    bin_ = d.node(0, 620, "firmware.bin / .hex<br>chỉ còn byte để nạp", GRN, 260, 52)
    d.edge(ids[-1], ld); d.edge(lib, ld); d.edge(ld, elf); d.edge(elf, bin_, "objcopy")
    d.save("p1-chuoi-bien-dich")


def su_kien_nut():
    d = D()
    s0 = d.dot(290, 0)
    idle = d.node(220, 60, "IDLE", BLUE, 160)
    pr = d.node(220, 190, "PRESSED", BLUE, 160)
    lg = d.node(0, 330, "LONG<br>(mỗi 150 ms phát REPEAT)", BLUE, 200, 56)
    w2 = d.node(440, 330, "WAIT_2ND", BLUE, 160)
    db = d.node(330, 480, "DOUBLE", GRN, 160)
    ck = d.node(560, 480, "CLICK", GRN, 160)
    d.edge(s0, idle)
    d.edge(idle, pr, "nhấn")
    d.edge(pr, lg, "giữ quá 800 ms", "exitX=0;exitY=0.5;entryX=0.5;entryY=0;")
    d.edge(lg, idle, "nhả", "exitX=0;exitY=0.5;entryX=0;entryY=0.5;")
    d.edge(pr, w2, "nhả trước 800 ms", "exitX=1;exitY=0.5;entryX=0.5;entryY=0;")
    d.edge(w2, db, "nhấn lại trong 300 ms", "exitX=0.25;exitY=1;entryX=0.5;entryY=0;")
    d.edge(w2, ck, "hết 300 ms", "exitX=0.75;exitY=1;entryX=0.5;entryY=0;")
    d.edge(db, idle, "nhả: phát DOUBLE", "exitX=0;exitY=0.5;entryX=0.25;entryY=1;")
    d.edge(ck, idle, "phát CLICK", "exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
    d.save("p1-su-kien-nut")

def isp_ov5640():
    d = D()
    items = [("RAW Bayer", BLUE), ("Black level", BLUE), ("Lens shading", BLUE), ("Gain cân bằng trắng", BLUE), ("Demosaic", BLUE),
             ("Ma trận màu", BLUE), ("Gamma", BLUE), ("Chuyển sang YUV", BLUE), ("Làm nét, khử nhiễu", BLUE), ("Scaler", BLUE)]
    ids = d.snake(items, 5, y0=130, dx=180, dy=100, w=150, h=48)
    out = d.node(0, 350, "Đầu ra: RAW / RGB565 / YUV422 / JPEG (bộ nén JPEG nằm trong cảm biến)", GRN, 500, 48)
    d.edge(ids[-1], out, "", "exitX=0.5;exitY=1;entryX=0.15;entryY=0;")
    s3a = d.node(300, 0, "Khối 3A: AEC/AGC, AWB, AF (MCU nội + firmware)<br>dùng thống kê ảnh để điều khiển", YEL, 420, 56)
    d.edge(s3a, ids[3], "điều khiển", "dashed=1;exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
    d.save("p1-isp-ov5640")

def statechart_shooting():
    d = D()
    d.box(0, 0, 780, 440, "", "fillColor=#f5f5f5;strokeColor=#666666;rounded=1;arcSize=4;")
    d.text(12, 4, 400, 26, "<b>Shooting</b> (trạng thái con)")
    s0 = d.dot(20, 84)
    pv = d.node(60, 70, "Preview", BLUE, 140)
    fo = d.node(330, 70, "Focusing", BLUE, 140)
    rd = d.node(600, 70, "Ready", BLUE, 140)
    cp = d.node(600, 200, "Capturing", GRN, 140)
    rc = d.node(60, 340, "Recording", RED, 140)
    fi = d.node(400, 340, "Finalizing", RED, 140)
    d.edge(s0, pv)
    d.edge(pv, fo, "S1 nửa nhấn"); d.edge(fo, rd, "lấy nét xong"); d.edge(rd, cp, "S2 nhấn hết")
    d.edge(cp, pv, "ghi xong", "exitX=0;exitY=0.5;entryX=0.8;entryY=1;", [(172, 224)])
    d.edge(pv, rc, "REC", "exitX=0.2;exitY=1;entryX=0.2;entryY=0;")
    d.edge(rc, fi, "REC, thẻ đầy, pin yếu")
    d.edge(fi, pv, "đóng file xong", "exitX=0.5;exitY=0;entryX=0.5;entryY=1;", [(470, 290), (130, 290)])
    d.save("p1-statechart-shooting")

def statechart_top():
    d = D()
    d.box(0, 0, 720, 360, "", "fillColor=#ffffff;strokeColor=#666666;rounded=1;arcSize=4;")
    d.text(12, 4, 300, 26, "<b>On</b>")
    s0 = d.dot(30, 70)
    sh = d.node(80, 50, "<b>Shooting</b><br>(xem hình chi tiết)", GRN, 200, 60)
    pb = d.node(500, 40, "Playback", BLUE, 160)
    me = d.node(500, 150, "Menu", BLUE, 160)
    us = d.node(60, 260, "UsbMode", YEL, 160)
    er = d.node(330, 260, "Error", RED, 160)
    d.edge(s0, sh)
    d.edge(sh, pb, "MODE", "exitX=1;exitY=0.3;entryX=0;entryY=0.5;")
    d.edge(pb, me, "MODE")
    d.edge(me, sh, "MODE", "exitX=0;exitY=0.5;entryX=1;entryY=0.8;")
    d.edge(sh, us, "cắm USB ↓ / rút USB ↑", "startArrow=block;startFill=1;exitX=0.3;exitY=1;entryX=0.5;entryY=0;")
    d.edge(sh, er, "lỗi thẻ, camera ↓ / hết lỗi ↑", "startArrow=block;startFill=1;exitX=0.8;exitY=1;entryX=0.5;entryY=0;")
    sl = d.node(260, 450, "Sleep", GRY, 200)
    a = d.box(260, 359, 200, 2, "", "strokeColor=none;fillColor=none;")
    d.edge(a, sl, "giữ nút nguồn", "exitX=0.15;exitY=1;entryX=0.15;entryY=0;")
    d.edge(sl, a, "nhấn nút nguồn", "exitX=0.85;exitY=0;entryX=0.85;entryY=1;")
    d.save("p1-statechart-tong")

def shutter_lag():
    d = D()
    items = [("Nhấn S2", RED), ("Chống dội (Ch.04)", BLUE), ("Sự kiện tới active object Camera (Ch.09)", BLUE),
             ("Đổi chế độ cảm biến: preview → capture", BLUE), ("Bỏ N frame đầu", BLUE), ("Chờ VSYNC", BLUE),
             ("Frame chụp bắt đầu", GRN)]
    ids = [d.node(0, k * 80, lb, st, 320, 46) for k, (lb, st) in enumerate(items)]
    for a, b in zip(ids, ids[1:]):
        d.edge(a, b)
    note = d.node(400, 200, "Đặt một GPIO ở mỗi mốc,<br>đo khoảng cách bằng logic analyzer", YEL, 250, 60)
    d.edge(note, ids[3], "", "dashed=1;endArrow=none;")
    d.save("p1-shutter-lag")


def p2_quy_trinh():
    d = D()
    items = [("Yêu cầu", BLUE), ("Sơ đồ khối + ngân sách", BLUE), ("Chọn linh kiện", BLUE), ("Schematic", BLUE),
             ("Kiểm chứng: tính, ERC, SPICE, review", BLUE), ("G3", "GATE"),
             ("Stackup + khung cơ khí", YEL), ("Floorplan khối", YEL), ("Đặt linh kiện", YEL), ("Đi dây", YEL),
             ("Làm sạch hình học", YEL), ("Stitching via", YEL),
             ("DRC 0/0/0 + review", YEL), ("File sản xuất", GRN), ("G4: đặt mạch", "GATE"), ("Lắp ráp", GRN),
             ("Bring-up", GRN), ("G5", "GATE"), ("Đo kiểm", GRN), ("Rev B", GRN)]
    d.snake(items, 4, dx=190, dy=95, w=160, h=56)
    d.save("p2-quy-trinh")


def p2_so_do_khoi():
    d = D()
    d.text(0, 0, 300, 24, "<b>a) Cây nguồn</b>")
    usb = d.node(0, 40, "USB-C 5 V", YEL, 140)
    bv = d.node(170, 40, "Bảo vệ VBUS<br>TVS, chống quá áp", YEL, 160, 52)
    sac = d.node(360, 40, "Sạc + power-path", YEL, 160)
    sys_ = d.node(550, 40, "SYS 3.4–5 V", YEL, 130)
    bb = d.node(710, 40, "Buck-boost 3V3", YEL, 150)
    pin = d.node(360, 130, "Pin LiPo 1S", YEL, 160)
    fg = d.node(170, 130, "Fuel gauge (I2C)", YEL, 160)
    for a, b in [(usb, bv), (bv, sac), (sac, sys_), (sys_, bb)]:
        d.edge(a, b)
    d.edge(sac, pin, "", "startArrow=block;startFill=1;"); d.edge(pin, fg, "", "endArrow=none;")
    outs = ["3V3: MCU, SDRAM, thẻ SD, logic LCD", "LDO 2.8 V: camera AVDD", "LDO 1.5 V: camera DVDD", "Load switch: SD, LCD, camera"]
    for k, lb in enumerate(outs):
        o = d.node(540, 130 + k * 62, lb, GRN, 290, 46)
        d.edge(bb, o, "", "exitX=1;exitY=0.5;entryX=1;entryY=0.5;")
    d.text(0, 400, 300, 24, "<b>b) Tín hiệu</b>")
    mcu = d.node(330, 510, "<b>STM32H723ZGT6</b>", RED, 220, 90)
    left = [(440, "SDRAM 16 bit (FMC)"), (530, "LCD 8080 (FMC)"), (620, "Flash, tuỳ chọn (OCTOSPI)")]
    right = [(440, "FPC camera (DCMI + I2C)"), (530, "Khe microSD (SDMMC1)"), (620, "USB D+/D− → ESD")]
    for k, (y, lb) in enumerate(left):
        p = d.node(0, y, lb, BLUE, 220, 46)
        d.edge(mcu, p, "", f"endArrow=none;exitX=0;exitY={0.2 + 0.3 * k:.1f};entryX=1;entryY=0.5;")
    for k, (y, lb) in enumerate(right):
        p = d.node(660, y, lb, BLUE, 220, 46)
        d.edge(mcu, p, "", f"endArrow=none;exitX=1;exitY={0.2 + 0.3 * k:.1f};entryX=0;entryY=0.5;")
    for k, (x, lb) in enumerate([(230, "Nút, LED"), (450, "SWD, UART debug")]):
        p = d.node(x, 700, lb, BLUE, 190, 46)
        d.edge(mcu, p, "", f"endArrow=none;exitX={0.3 + 0.4 * k:.1f};exitY=1;entryX=0.5;entryY=0;")
    d.save("p2-so-do-khoi")

def p2_gate():
    d = D()
    d.text(0, 0, 250, 24, "<b>Phase 1 – firmware</b>")
    d.text(420, 0, 300, 24, "<b>Phase 2 – PCB</b>")
    rows = ["Ch.01 chốt pin map LQFP144", "Ch.02–06 schematic từng khối", "Ch.07 kiểm chứng schematic (G3)",
            "Ch.08–11 layout, đặt mạch", "Ch.12 bring-up"]
    b = [d.node(420, 40 + k * 90, lb, GRN, 280, 48) for k, lb in enumerate(rows)]
    for x, y in zip(b, b[1:]):
        d.edge(x, y)
    src = {0: "Ch.00 pin map", 1: "Ch.08 độ trễ ghi thẻ<br>Ch.14 bảng dòng", 3: "Firmware nền ổn định", 4: "board.h cho PCB"}
    gate = {0: "G1", 1: "G2", 3: "G4", 4: "G5"}
    for k, lb in src.items():
        a = d.node(0, 40 + k * 90, lb, BLUE, 240, 48)
        d.edge(a, b[k], gate[k], "fontStyle=1;exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
    d.save("p2-gate")

def p3_isp():
    d = D()
    items = [("RAW Bayer", BLUE), ("Black level", BLUE), ("Lens shading", BLUE), ("White balance gain", BLUE), ("Demosaic", BLUE),
             ("CCM 3×3", BLUE), ("Gamma sRGB", BLUE), ("YCbCr, làm nét, khử nhiễu", BLUE), ("JPEG", GRN)]
    d.snake(items, 5, dx=180, dy=100, w=150, h=52)
    d.save("p3-isp")


def p3_quy_trinh():
    d = D()
    items = [("1. Hiểu nguyên lý: video + tài liệu", YEL), ("2. Bản tham chiếu Python/NumPy trên PC (chuẩn vàng)", YEL),
             ("3. Đánh giá trên bộ ảnh thử bằng thước đo khách quan", YEL), ("4. Viết bản C trên PC (có thể fixed-point)", BLUE),
             ("5. So khớp với bản Python bằng unit test", BLUE), ("6. Đưa lên STM32H7: đo thời gian (DWT) + bộ nhớ", BLUE),
             ("7. Tối ưu (Ch.06)", BLUE), ("8. Thử thực tế trên máy ảnh, ghi bảng kết quả", GRN)]
    ids = [d.node(0, k * 80, lb, st, 420, 48) for k, (lb, st) in enumerate(items)]
    for a, b in zip(ids, ids[1:]):
        d.edge(a, b)
    d.edge(ids[6], ids[4], "kiểm lại sau mỗi lần tối ưu", "exitX=1;exitY=0.5;entryX=1;entryY=0.5;dashed=1;")
    d.save("p3-quy-trinh")


for f in (dvp_timing, jpeg_struct, avi_struct, flash_layout, struct_padding, kien_truc, thu_tu_chuong, chuoi_bien_dich,
          su_kien_nut, isp_ov5640, statechart_shooting, statechart_top, shutter_lag, p2_quy_trinh, p2_so_do_khoi, p2_gate,
          p3_isp, p3_quy_trinh):
    f()

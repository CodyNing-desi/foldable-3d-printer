#!/usr/bin/env python3
"""Render high-resolution Manta M8P V2.0 full wiring map for Fold Mix R4.0 integration testing."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DIR = Path(__file__).resolve().parent
REF_IMG = DIR / "motor_bench_test" / "m8p_v20_wiring_ref" / "m8p_v2_0_interface.webp"
OUT_IMG = DIR / "2026-12-16_M8P_V2.0_总测全接线总图.png"

# Canvas layout constants (2560 x 1820)
CANVAS_W = 2560
CANVAS_H = 1820
BOARD_X = 615
BOARD_Y = 365
BOARD_W = 1329
BOARD_H = 839

# Colors
BG = "#F8FAFC"
CARD_BG = "#FFFFFF"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
BORDER_MUTED = "#CBD5E1"

C_POWER = "#DC2626"      # Red: 24V power & safety rules
C_HEAT = "#EA580C"       # Orange: heated bed & HE0
C_MOTOR = "#2563EB"      # Blue: motors & TMC2209
C_STOP = "#059669"       # Emerald: 4x endstops
C_FAN = "#7C3AED"        # Purple: VF0-3 & FAN0-3
C_TH = "#0D9488"         # Teal: THB & TH0 thermistors
C_GRAY = "#64748B"       # Gray: unused / reserved (CAN, Motor3B, Motor6-8)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/simhei.ttf", "C:/Windows/Fonts/msyh.ttc"]
        if bold
        else ["C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/simhei.ttf"]
    )
    for p in candidates:
        fp = Path(p)
        if fp.exists():
            return ImageFont.truetype(str(fp), size=size)
    return ImageFont.load_default()


F_TITLE = load_font(38, bold=True)
F_SUB = load_font(22, bold=False)
F_CARD_T = load_font(22, bold=True)
F_CARD_B = load_font(18, bold=False)
F_CARD_S = load_font(16, bold=False)
F_BADGE = load_font(17, bold=True)
F_MINI_T = load_font(22, bold=True)
F_MINI_B = load_font(17, bold=False)


def bx(x: int) -> int:
    return BOARD_X + x


def by(y: int) -> int:
    return BOARD_Y + y


def draw_round_box(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int, fill: str | None, outline: str, width: int = 3) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, num: str, color: str, r: int = 16) -> None:
    draw.ellipse((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), fill="#FFFFFF")
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    tb = draw.textbbox((0, 0), num, font=F_BADGE)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    draw.text((cx - tw / 2 - tb[0], cy - th / 2 - tb[1]), num, font=F_BADGE, fill="#FFFFFF")


def draw_card(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    num: str,
    title: str,
    lines: list[str],
    color: str,
    tint: str = "#FFFFFF",
) -> None:
    draw_round_box(draw, (x, y, x + w, y + h), radius=12, fill=tint, outline=color, width=3)
    draw.rounded_rectangle((x, y, x + w, y + 40), radius=12, fill=color)
    draw.rectangle((x, y + 24, x + w, y + 40), fill=color)
    draw_badge(draw, x + 24, y + 20, num, "#0F172A", r=14)
    draw.text((x + 48, y + 7), title, font=F_CARD_T, fill="#FFFFFF")
    cy = y + 48
    for line in lines:
        draw.text((x + 14, cy), line, font=F_CARD_B, fill=TEXT_DARK)
        cy += 26


def draw_connector(draw: ImageDraw.ImageDraw, pts: list[tuple[int, int]], color: str, width: int = 3) -> None:
    draw.line(pts, fill="#FFFFFF", width=width + 4, joint="curve")
    draw.line(pts, fill=color, width=width, joint="curve")
    ex, ey = pts[-1]
    draw.ellipse((ex - 5, ey - 5, ex + 5, ey + 5), fill=color, outline="#FFFFFF", width=2)


def draw_bottom_legends(draw: ImageDraw.ImageDraw) -> None:
    y0 = 1365
    h = 425
    # Panel A: TMC2209-LA Standalone jumper & direction
    ax, aw = 40, 810
    draw_round_box(draw, (ax, y0, ax + aw, y0 + h), 14, "#FFFFFF", C_MOTOR, 3)
    draw.rectangle((ax, y0, ax + aw, y0 + 44), fill=C_MOTOR)
    draw.text((ax + 18, y0 + 9), "防错放大图 A｜TMC2209-LA 紫板跳线与方向（M1~M5）", font=F_MINI_T, fill="#FFFFFF")

    # Draw single slot diagram
    sx, sy = ax + 36, y0 + 68
    draw_round_box(draw, (sx, sy, sx + 320, sy + 335), 10, "#F8FAFC", "#94A3B8", 2)
    draw.text((sx + 16, sy + 10), "槽位跳线（断电核对）", font=F_CARD_T, fill=TEXT_DARK)
    # HV VM VBB 3-pin
    draw.text((sx + 20, sy + 48), "上方 3 针：HV | VM | VBB", font=F_MINI_B, fill=TEXT_DARK)
    for i, lbl in enumerate(["HV", "VM", "VBB"]):
        px = sx + 45 + i * 68
        py = sy + 85
        draw.ellipse((px - 10, py - 10, px + 10, py + 10), fill="#E2E8F0", outline="#334155", width=2)
        draw.text((px - 14, py + 14), lbl, font=F_CARD_S, fill=TEXT_MUTED)
    draw_round_box(draw, (sx + 96, sy + 69, sx + 198, sy + 101), 8, None, "#16A34A", 4)
    draw.text((sx + 206, sy + 74), "短接右两针", font=F_CARD_S, fill="#15803D")
    # 4x3 UART/MS block
    draw.text((sx + 20, sy + 135), "电容下 4×3 排针（UART/MS）：", font=F_MINI_B, fill=C_POWER)
    for r in range(3):
        for c in range(4):
            px = sx + 52 + c * 42
            py = sy + 175 + r * 30
            draw.ellipse((px - 7, py - 7, px + 7, py + 7), fill="#E2E8F0", outline="#475569", width=2)
    draw_round_box(draw, (sx + 34, sy + 158, sx + 196, sy + 252), 8, None, C_POWER, 3)
    draw.line([(sx + 40, sy + 164), (sx + 190, sy + 246)], fill=C_POWER, width=4)
    draw.line([(sx + 190, sy + 164), (sx + 40, sy + 246)], fill=C_POWER, width=4)
    draw.text((sx + 206, sy + 185), "全部拔空！", font=F_CARD_B, fill=C_POWER)
    draw.text((sx + 206, sy + 212), "(禁插UART帽)", font=F_CARD_S, fill=C_POWER)
    draw.text((sx + 20, sy + 275), "右下 DIAG 2 针：留空不插", font=F_MINI_B, fill=TEXT_DARK)
    draw.text((sx + 20, sy + 302), "★ 禁插 D1/D3 故障片！", font=F_MINI_B, fill=C_POWER)

    # Driver orientation diagram
    dx, dy = ax + 382, y0 + 68
    draw_round_box(draw, (dx, dy, dx + 392, dy + 335), 10, "#F8FAFC", "#94A3B8", 2)
    draw.text((dx + 16, dy + 10), "紫板插向（只认丝印，不猜方向）", font=F_CARD_T, fill=TEXT_DARK)
    # Left red 8P, Right black 8P
    draw_round_box(draw, (dx + 32, dy + 56, dx + 68, dy + 240), 6, "#FEE2E2", "#DC2626", 3)
    draw_round_box(draw, (dx + 202, dy + 56, dx + 238, dy + 240), 6, "#E2E8F0", "#0F172A", 3)
    draw_round_box(draw, (dx + 76, dy + 68, dx + 194, dy + 228), 8, "#F3E8FF", "#7E22CE", 3)
    draw.text((dx + 88, dy + 115), "TMC2209\n紫板散热片\n贴正中", font=F_CARD_S, fill="#581C87")
    # Potentiometer warning top-right
    draw.ellipse((dx + 164, dy + 72, dx + 188, dy + 96), fill="#FDE047", outline="#B45309", width=2)
    draw.text((dx + 250, dy + 64), "电位器在右上角\n紧邻 24V VM 焊点\n严禁通电拿金属碰！", font=F_CARD_S, fill=C_POWER)
    draw.text((dx + 250, dy + 150), "左红座 配 绿排针\n(EN 到 DIR)", font=F_CARD_S, fill="#B91C1C")
    draw.text((dx + 250, dy + 202), "右黑座 配 黑排针\n(VM 到 GND)", font=F_CARD_S, fill=TEXT_DARK)
    draw.text((dx + 20, dy + 258), "D2=X  D4=Y(34mm)  D5=左Z  D6=右Z", font=F_MINI_B, fill=C_MOTOR)
    draw.text((dx + 20, dy + 292), "D7(借入)=Motor5 Sprite Pro E 轴", font=F_MINI_B, fill=C_MOTOR)

    # Panel B: M1~M4-STOP 3-pin anti-short
    bx0, bw = 875, 810
    draw_round_box(draw, (bx0, y0, bx0 + bw, y0 + h), 14, "#FFFFFF", C_STOP, 3)
    draw.rectangle((bx0, y0, bx0 + bw, y0 + 44), fill=C_STOP)
    draw.text((bx0 + 20, y0 + 8), "防错放大图 B｜M1~M4-STOP 限位 3 针防短路 + 4 路对号表", font=F_MINI_T, fill="#FFFFFF")

    # Good vs Bad boxes
    gx, gy = bx0 + 24, y0 + 64
    draw_round_box(draw, (gx, gy, gx + 368, gy + 185), 10, "#ECFDF5", "#15803D", 3)
    draw.text((gx + 18, gy + 10), "✓ 正确插法：只插 左1 + 中2", font=F_CARD_T, fill="#15803D")
    for idx, (lbl, fc) in enumerate([("SIG", "#15803D"), ("GND", "#0F172A"), ("+5V", "#CBD5E1")]):
        px = gx + 75 + idx * 105
        py = gy + 88
        draw.ellipse((px - 26, py - 26, px + 26, py + 26), fill=fc, outline="#334155", width=2)
        draw.text((px - 18, py - 11), lbl, font=F_CARD_B, fill="#FFFFFF" if idx < 2 else "#475569")
    draw_round_box(draw, (gx + 40, gy + 54, gx + 216, gy + 122), 10, None, "#15803D", 4)
    draw.text((gx + 34, gy + 142), "最右 +5V 针脚必须永远露空！", font=F_MINI_B, fill="#166534")

    rx = bx0 + 418
    draw_round_box(draw, (rx, gy, rx + 368, gy + 185), 10, "#FEF2F2", C_POWER, 3)
    draw.text((rx + 18, gy + 10), "✗ 致命插错：插了 中2 + 右3", font=F_CARD_T, fill=C_POWER)
    for idx, (lbl, fc) in enumerate([("SIG", "#CBD5E1"), ("GND", C_POWER), ("+5V", C_POWER)]):
        px = rx + 75 + idx * 105
        py = gy + 88
        draw.ellipse((px - 26, py - 26, px + 26, py + 26), fill=fc, outline="#334155", width=2)
        draw.text((px - 18, py - 11), lbl, font=F_CARD_B, fill="#475569" if idx == 0 else "#FFFFFF")
    draw_round_box(draw, (rx + 144, gy + 54, rx + 322, gy + 122), 10, None, C_POWER, 4)
    draw.text((rx + 30, gy + 142), "一按限位开关 = 5V 直接对地短路！", font=F_MINI_B, fill=C_POWER)

    # 4-channel mapping table
    ty = y0 + 264
    draw_round_box(draw, (bx0 + 24, ty, bx0 + bw - 24, y0 + h - 22), 10, "#F8FAFC", "#94A3B8", 2)
    rows = [
        "M1-STOP (PF4)  →  X-12  (X 梁左侧，冷态 NC 导通，须上电按压验跳变)",
        "M2-STOP (PF3)  →  Y-12  (右前方 Y_max 限位，冷态 NC 导通)",
        "M3-STOP (PF2)  →  Z-12L (左立柱上端，留 ~25 cm 折叠弯余量)",
        "M4-STOP (PF1)  →  Z-12R (右立柱上端，留 ~25 cm 折叠弯余量) · M5/M6-STOP 空",
    ]
    for i, rtxt in enumerate(rows):
        draw.text((bx0 + 42, ty + 12 + i * 31), rtxt, font=F_MINI_B, fill=TEXT_DARK)

    # Panel C: VF0~3 24V + FAN0~3 + Green terminals
    cx0, cw = 1710, 810
    draw_round_box(draw, (cx0, y0, cx0 + cw, y0 + h), 14, "#FFFFFF", C_FAN, 3)
    draw.rectangle((cx0, y0, cx0 + cw, y0 + 44), fill=C_FAN)
    draw.text((cx0 + 20, y0 + 8), "防错放大图 C｜VF0~3 24V 跳线 + 风扇极性 + 绿端子极性", font=F_MINI_T, fill="#FFFFFF")

    # Left sub-box: VF0~3 & FAN0~3
    fx, fy = cx0 + 24, y0 + 64
    draw_round_box(draw, (fx, fy, fx + 372, fy + 335), 10, "#F5F3FF", C_FAN, 2)
    draw.text((fx + 16, fy + 10), "VF0~VF3（2列×3行，共 4 组）", font=F_CARD_T, fill="#5B21B6")
    labels_vf = ["12V", "5V", "24V"]
    for r in range(3):
        draw.text((fx + 14, fy + 58 + r * 36), labels_vf[r], font=F_CARD_S, fill=C_FAN if r == 2 else TEXT_MUTED)
        for c in range(2):
            px = fx + 84 + c * 42
            py = fy + 68 + r * 36
            draw.ellipse((px - 8, py - 8, px + 8, py + 8), fill="#E2E8F0", outline="#475569", width=2)
    draw_round_box(draw, (fx + 66, fy + 125, fx + 144, fy + 155), 8, None, C_FAN, 4)
    draw.text((fx + 154, fy + 129), "全部横插最下行 VIN(24V)!", font=F_CARD_S, fill="#5B21B6")
    draw.text((fx + 16, fy + 175), "2P 风扇座极性：左红正 / 右黑负", font=F_MINI_B, fill=TEXT_DARK)
    draw.text((fx + 16, fy + 210), "• FAN0 (PF7): 盒后 4010 吹 TMC", font=F_CARD_S, fill=TEXT_DARK)
    draw.text((fx + 16, fy + 238), "• FAN1 (PF9): 盒前 4010 吹 CB1", font=F_CARD_S, fill=TEXT_DARK)
    draw.text((fx + 16, fy + 266), "• FAN2 (PF6): Sprite 喉管涡轮(≥50°C)", font=F_CARD_S, fill=TEXT_DARK)
    draw.text((fx + 16, fy + 294), "• FAN3 (PF8): Sprite 喷嘴吹料扇", font=F_CARD_S, fill=TEXT_DARK)

    # Right sub-box: 8-screw terminal block & pre-power checklist
    tx2 = cx0 + 414
    draw_round_box(draw, (tx2, fy, tx2 + 372, fy + 335), 10, "#FEF2F2", C_POWER, 2)
    draw.text((tx2 + 16, fy + 10), "左排 8 颗大绿端子：上(-) 下(+)", font=F_CARD_T, fill=C_POWER)
    terms = [
        ("1/2 Motor Power (-/+)", "留空不接 (48V 专用)", C_GRAY),
        ("3 POWER (-) / 4 (+)", "黑(-V) / 红(+V) 主板 24V", C_POWER),
        ("5 BED-Power (-) / 6 (+)", "黑(-V) / 红(+V) 热床 24V", C_POWER),
        ("7/8 BED-OUT (PF5)", "热床两粗线 (3.8Ω 限功 0.81)", C_HEAT),
    ]
    for i, (t1, t2, col) in enumerate(terms):
        ry = fy + 52 + i * 50
        draw_round_box(draw, (tx2 + 14, ry, tx2 + 358, ry + 42), 6, "#FFFFFF", col, 2)
        draw.text((tx2 + 24, ry + 3), t1, font=F_CARD_S, fill=col)
        draw.text((tx2 + 24, ry + 21), t2, font=F_CARD_S, fill=TEXT_DARK)
    draw.text((tx2 + 14, fy + 262), "上电前必核：", font=F_MINI_B, fill=C_POWER)
    draw.text((tx2 + 14, fy + 286), "1. VUSB帽+USB-C 已拔  2. TH0屏蔽包死", font=F_CARD_S, fill=TEXT_DARK)
    draw.text((tx2 + 14, fy + 308), "3. 旧蜡30W棒断连  4. 220V急停在手边", font=F_CARD_S, fill=TEXT_DARK)


def main() -> None:
    if not REF_IMG.exists():
        raise FileNotFoundError(f"Missing reference board image: {REF_IMG}")

    board = Image.open(REF_IMG).convert("RGBA")
    if board.size != (BOARD_W, BOARD_H):
        board = board.resize((BOARD_W, BOARD_H), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), BG)
    draw = ImageDraw.Draw(canvas)

    # Header bar
    draw.rectangle((0, 0, CANVAS_W, 108), fill="#0F172A")
    draw.text(
        (42, 16),
        "Fold Mix R4.0 总测｜Manta M8P V2.0 主控全接线总图（原版 06S + Sprite Pro 直连版）",
        font=F_TITLE,
        fill="#FFFFFF",
    )
    draw.text(
        (44, 66),
        "断电操作对照图 · 驱动全部 Standalone 16 细分 (D2/D4/D5/D6 + 借入 D7) · 不接 EBB36 蜡头 · 先过零运动门禁 (kinematics: none) 再进总测",
        font=F_SUB,
        fill="#CBD5E1",
    )

    # Subtle board backdrop frame
    draw_round_box(draw, (BOARD_X - 10, BOARD_Y - 10, BOARD_X + BOARD_W + 10, BOARD_Y + BOARD_H + 10), 16, "#FFFFFF", "#94A3B8", 2)
    canvas.paste(board, (BOARD_X, BOARD_Y), board)

    # Targets on board (coordinates relative to 1329x839 interface image)
    # 1..5 Top motors + Motor3B + Motor6-8
    targets = {
        "m1": (205, 50, 272, 86),
        "m2": (286, 50, 353, 86),
        "m3a": (367, 50, 434, 86),
        "m3b": (448, 50, 515, 86),
        "m4": (529, 50, 596, 86),
        "m5": (610, 50, 677, 86),
        "m68": (746, 50, 1006, 86),
        # Left green terminal block (8 screws)
        "p12": (68, 128, 178, 240),
        "p34": (68, 242, 178, 356),
        "p56": (68, 358, 178, 472),
        "p78": (68, 474, 178, 588),
        # Bottom-left VF0-3, FAN0-3, HE0
        "vf": (236, 494, 460, 548),
        "fan01": (236, 560, 348, 616),
        "fan23": (348, 560, 460, 616),
        "he0": (170, 624, 240, 696),
        # Endstops & CAN
        "stops": (256, 302, 532, 342),
        "can": (582, 510, 640, 562),
        # Right side: TH0, THB, VUSB + USB-C, CB1
        "th0": (674, 494, 716, 538),
        "thb": (674, 540, 716, 586),
        "vusb": (1050, 298, 1162, 390),
        "cb1": (818, 396, 1085, 610),
    }

    box_colors = {
        "m1": C_MOTOR, "m2": C_MOTOR, "m3a": C_MOTOR, "m3b": C_POWER,
        "m4": C_MOTOR, "m5": C_MOTOR, "m68": C_GRAY,
        "p12": C_GRAY, "p34": C_POWER, "p56": C_POWER, "p78": C_HEAT,
        "vf": C_FAN, "fan01": C_FAN, "fan23": C_FAN, "he0": C_HEAT,
        "stops": C_STOP, "can": C_GRAY,
        "th0": C_TH, "thb": C_TH, "vusb": C_POWER, "cb1": C_MOTOR,
    }

    for k, (x1, y1, x2, y2) in targets.items():
        draw_round_box(draw, (bx(x1), by(y1), bx(x2), by(y2)), 6, None, box_colors[k], 4)

    # Red X over Motor3B and VUSB
    x1, y1, x2, y2 = targets["m3b"]
    draw.line([(bx(x1 + 6), by(y1 + 6)), (bx(x2 - 6), by(y2 - 6))], fill=C_POWER, width=4)
    draw.line([(bx(x2 - 6), by(y1 + 6)), (bx(x1 + 6), by(y2 - 6))], fill=C_POWER, width=4)

    # Top cards (5 cards across y=126..270)
    top_cards = [
        (40, 126, 460, 148, "1", "Motor1 & Motor2（X / Y 轴）", [
            "• Motor1 (PE6/PE5): 23mm X 轴 + 好片 D2",
            "• Motor2 (PE2/PE1): 唯一 34mm Y 轴 (M04) + D4",
            "• 原版 06S 滑车：X dir_pin 不反转",
        ], C_MOTOR, "#EFF6FF"),
        (525, 126, 460, 148, "2", "Motor3A 接左 Z · Motor3B 必空！", [
            "• Motor3A (PB8/!PB7): 23mm 左 Z 轴 + D5",
            "• Motor3B：严禁插线！留空保持双 Z 独立",
            "• Z 丝杆实测 8 mm/rev，上限位对齐调平",
        ], C_MOTOR, "#EFF6FF"),
        (1010, 126, 460, 148, "3", "Motor4（右 Z）& Motor5（Sprite E）", [
            "• Motor4 (PB4/PB3): 23mm 右 Z 轴 + D6",
            "• Motor5 (PG13/PG12): Sprite 挤出 + 借入 D7",
            "• 12-14 已测 PG12 向下吃丝 (7.531)",
        ], C_MOTOR, "#EFF6FF"),
        (1495, 126, 510, 148, "4", "5 槽驱动跳线统一规则（M1~M5）", [
            "• 上方 3 针：短接右两针 VM + VBB (共 5 帽)",
            "• 下方 4×3 排针：全部拔空 (紫板禁插 UART)",
            "• 右下 DIAG 留空；绿针插左红座、黑针插右黑座",
        ], C_MOTOR, "#FFFFFF"),
        (2030, 126, 490, 148, "5", "Motor6~8 & MFAN0（全部留空）", [
            "• Motor6 / Motor7 / Motor8：本轮留空不插驱动",
            "• MFAN0 / Pi-FAN：本轮留空不用",
            "• 严禁插 D1 / D3 异常淘汰片上板",
        ], C_GRAY, "#F1F5F9"),
    ]
    for c in top_cards:
        draw_card(draw, *c)

    # Top connectors
    draw_connector(draw, [(270, 274), (270, 315), (bx(238), 315), (bx(238), by(50))], C_MOTOR)
    draw_connector(draw, [(360, 274), (360, 305), (bx(320), 305), (bx(320), by(50))], C_MOTOR)
    draw_connector(draw, [(755, 274), (755, 325), (bx(400), 325), (bx(400), by(50))], C_MOTOR)
    draw_connector(draw, [(830, 274), (830, 340), (bx(481), 340), (bx(481), by(50))], C_POWER)
    draw_connector(draw, [(1210, 274), (1210, 330), (bx(562), 330), (bx(562), by(50))], C_MOTOR)
    draw_connector(draw, [(1290, 274), (1290, 312), (bx(644), 312), (bx(644), by(50))], C_MOTOR)
    draw_connector(draw, [(2275, 274), (2275, 320), (bx(860), 320), (bx(860), by(50))], C_GRAY)

    # Left cards (4 cards along x=40..540)
    left_cards = [
        (40, 330, 500, 128, "6", "1/2 号 Motor Power（留空）", [
            "• 最上面两颗绿螺丝：留空不接",
            "• 仅用于 48V 外接高压驱动，本机全 24V",
        ], C_GRAY, "#F1F5F9"),
        (40, 480, 500, 154, "7", "3/4 号 POWER（主板 + 步进 24V）", [
            "• 3 号上 (-)：LRS-350-24 第 1 对黑线 (-V)",
            "• 4 号下 (+)：LRS-350-24 第 1 对红线 (+V)",
            "• 上游：220V 拨 230V + 接 PE + 串急停 + 30mA 漏保",
        ], C_POWER, "#FEF2F2"),
        (40, 656, 500, 154, "8", "5/6 号 BED-Power（热床 24V 电源轨）", [
            "• 5 号上 (-)：LRS-350-24 第 2 对黑线 (-V)",
            "• 6 号下 (+)：LRS-350-24 第 2 对红线 (+V)",
            "• 必须独立接 14AWG 线，不可省去否则热床无电",
        ], C_POWER, "#FEF2F2"),
        (40, 832, 500, 154, "9", "7/8 号 BED-OUT (PF5) → 热床加热线", [
            "• 接 180×180 热床两根粗加热线（不分正负）",
            "• 12-16 实测 3.8Ω / 双绝缘 OL PASS；拧紧扣红盖",
            "• Klipper 强制 max_power: 0.81 (122.8W ≤ 125W)",
        ], C_HEAT, "#FFF7ED"),
        (40, 1008, 500, 154, "10", "M1~M4-STOP（4 路限位 · 禁碰 +5V！）", [
            "• 只插 左 1 (SIG) + 中 2 (GND)，最右 +5V 全露空！",
            "• M1(PF4)=X-12 | M2(PF3)=Y-12 | M3/M4(PF2/PF1)=Z左/右",
            "• 冷态均测得 NC 常闭；上电先零运动按压验收",
        ], C_STOP, "#ECFDF5"),
    ]
    for c in left_cards:
        draw_card(draw, *c)

    draw_connector(draw, [(540, 394), (585, 394), (585, by(184)), (bx(68), by(184))], C_GRAY)
    draw_connector(draw, [(540, 556), (575, 556), (575, by(299)), (bx(68), by(299))], C_POWER)
    draw_connector(draw, [(540, 732), (565, 732), (565, by(415)), (bx(68), by(415))], C_POWER)
    draw_connector(draw, [(540, 908), (585, 908), (585, by(531)), (bx(68), by(531))], C_HEAT)
    draw_connector(draw, [(540, 1084), (585, 1084), (585, by(608)), (bx(195), by(608)), (bx(195), by(322)), (bx(256), by(322))], C_STOP)

    # Bottom middle cards (under board, y=1215..1345)
    # Wait: board ends at BOARD_Y + BOARD_H = 365 + 839 = 1204!
    # So y=1214..1348 has 134 px height for 4 compact horizontal cards!
    bot_cards = [
        (560, 1218, 410, 130, "11", "HE0 (PA0) → Sprite 加热棒", [
            "• 左下绿端子最左第 1 组 (HE1~3 空)",
            "• 实测 11.3Ω (24V 51W)，已过 200°C PID",
        ], C_HEAT, "#FFF7ED"),
        (990, 1218, 450, 130, "12", "VF0~3 跳线 + FAN0~1 (盒扇)", [
            "• VF0~3 全部横插最下行 VIN (24V)!",
            "• FAN0(PF7)=后扇吹TMC | FAN1(PF9)=前扇吹CB1",
        ], C_FAN, "#F5F3FF"),
        (1460, 1218, 450, 130, "13", "FAN2 / FAN3（Sprite 双扇）", [
            "• 左红正 / 右黑负（金属窗朝己红在右）",
            "• FAN2(PF6)=喉管(≥50°C) | FAN3(PF8)=吹料",
        ], C_FAN, "#F5F3FF"),
        (1930, 1218, 410, 130, "14", "CAN (PD1/PD0) 本轮留空", [
            "• 暂不接 EBB36 蜡头，旧 30W 棒隔离",
            "• 保留 120R 跳线，总测后期上蜡再接",
        ], C_GRAY, "#F1F5F9"),
    ]
    for c in bot_cards:
        draw_card(draw, *c)

    draw_connector(draw, [(765, 1218), (765, 1130), (bx(205), 1130), (bx(205), by(696))], C_HEAT)
    draw_connector(draw, [(1150, 1218), (1150, 1160), (bx(292), 1160), (bx(292), by(616))], C_FAN)
    draw_connector(draw, [(1620, 1218), (1620, 1145), (bx(404), 1145), (bx(404), by(616))], C_FAN)
    draw_connector(draw, [(2050, 1218), (2050, 1110), (bx(611), 1110), (bx(611), by(562))], C_GRAY)

    # Right cards (4 cards along x=2000..2520)
    right_cards = [
        (2000, 330, 520, 174, "15", "致命红线：VUSB 帽 + USB-C 必拔！", [
            "• 通 24V 前必须拔掉右侧 VUSB 黑跳线帽",
            "• 必须拔空 USB-Type-C 线，严禁双供电反灌",
            "• 一旦带 24V 插电脑 USB 极易烧板/烧口",
        ], C_POWER, "#FEF2F2"),
        (2000, 526, 520, 152, "16", "CB1 核心板 + SD 卡 + 天线", [
            "• 插稳已切回「你宁导开的网」的 MicroSD 卡",
            "• 拧紧 Wi-Fi 外置天线（本机同一 2.4G 热点）",
            "• 网口 / USB2.0 本轮总测可留空",
        ], C_MOTOR, "#EFF6FF"),
        (2000, 700, 520, 174, "17", "TH0 (PB0) → Sprite 热敏 NTC", [
            "• 中间黑排座从下往上第 2 格（无正负）",
            "• 实测 94.3kΩ (Generic 3950)",
            "• ★ 必核：根部银色屏蔽露丝用电工胶带包死",
        ], C_TH, "#F0FDFA"),
        (2000, 896, 520, 160, "18", "THB (PB1) → 热床 100K NTC", [
            "• 中间黑排座最底下第 1 格（无正负）",
            "• 实测 136.5kΩ，铝板对 NTC 绝缘 OL PASS",
            "• TH1 / TH2 / TH3 均留空不接",
        ], C_TH, "#F0FDFA"),
    ]
    for c in right_cards:
        draw_card(draw, *c)

    draw_connector(draw, [(2000, 416), (1965, 416), (1965, by(344)), (bx(1162), by(344))], C_POWER)
    draw_connector(draw, [(2000, 602), (1965, 602), (1965, by(500)), (bx(1085), by(500))], C_MOTOR)
    draw_connector(draw, [(2000, 786), (1955, 786), (1955, by(516)), (bx(716), by(516))], C_TH)
    draw_connector(draw, [(2000, 976), (1975, 976), (1975, by(563)), (bx(716), by(563))], C_TH)

    # Number badges on board highlights
    badges = [
        (238, 50, "1", C_MOTOR),
        (320, 50, "1", C_MOTOR),
        (400, 50, "2", C_MOTOR),
        (481, 50, "2", C_POWER),
        (562, 50, "3", C_MOTOR),
        (644, 50, "3", C_MOTOR),
        (860, 50, "5", C_GRAY),
        (68, 184, "6", C_GRAY),
        (68, 299, "7", C_POWER),
        (68, 415, "8", C_POWER),
        (68, 531, "9", C_HEAT),
        (394, 302, "10", C_STOP),
        (205, 696, "11", C_HEAT),
        (236, 494, "12", C_FAN),
        (460, 560, "13", C_FAN),
        (611, 510, "14", C_GRAY),
        (1106, 298, "15", C_POWER),
        (952, 396, "16", C_MOTOR),
        (716, 516, "17", C_TH),
        (716, 563, "18", C_TH),
    ]
    for x, y, n, col in badges:
        draw_badge(draw, bx(x), by(y), n, col, r=15)

    draw_bottom_legends(draw)

    canvas.convert("RGB").save(OUT_IMG, format="PNG", optimize=True)
    print(f"WROTE {OUT_IMG.name} ({OUT_IMG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()

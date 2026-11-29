"""X99-D8 메모리 배치 안내 그림: 지금(채널 둘에 두 개씩)과 바꾼 뒤(채널 넷에 하나씩)."""
import os
from PIL import Image, ImageDraw, ImageFont

HOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"   # host/ 폴더
SRC = HOST + "images/photos/photo07-board-shop-X99-D8.png"
OUT = HOST + "images/guides/x99-d8-memory-layout.png"
FONT = os.path.expanduser("~/.local/share/fonts/NotoSansKR.ttf")


def font(size, weight=500):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])   # 가변 글꼴이면 굵기를 정함
    except Exception:
        pass
    return f


board = Image.open(SRC).convert("RGB")
X0, Y0, X1, Y1 = 225, 80, 635, 425          # 슬롯과 CPU 가 들어가는 부분
S = 1.55                                     # 확대 배율
crop = board.crop((X0, Y0, X1, Y1)).resize((int((X1 - X0) * S), int((Y1 - Y0) * S)))
# 원본 사진에서 잰 슬롯 가운데의 x 좌표. L1, R1 이 CPU 에 가장 가까운 칸
SLOT = {"L4": 269, "L3": 286, "L2": 304, "L1": 320, "R1": 536, "R2": 555, "R3": 572, "R4": 589}
TOP, BOT = 100, 400

W, PW = 1500, crop.width
PH = crop.height
canvas = Image.new("RGB", (W, 260 + PH + 470), "white")
d = ImageDraw.Draw(canvas)
d.text((40, 28), "X99-D8 메모리 다시 꽂기: 채널마다 하나씩", fill="#111", font=font(44, 700))
d.text((40, 92), "지금은 두 채널에 두 개씩 몰려 있어서 채널 A 쪽 모듈에서 ECC 오류가 쏟아집니다. 네 채널에 하나씩 나눠 꽂으면 부하가 줄고 대역폭이 두 배가 됩니다.",
       fill="#333", font=font(21))

GAP = (W - 2 * PW) // 3
panels = [GAP, 2 * GAP + PW]
PY = 200


def sx(px, slot):          # 원본 x 좌표를 패널 안의 x 좌표로 바꿈
    return px + int((SLOT[slot] - X0) * S)


def sy(py, y):
    return py + int((y - Y0) * S)


def mark(px, slot, color, alpha=150, label=None):
    x0, x1 = sx(px, slot) - int(7 * S), sx(px, slot) + int(7 * S)
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle((x0, sy(PY, TOP), x1, sy(PY, BOT)), fill=color + (alpha,), outline=color + (255,), width=3)
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), ov).convert("RGB"))


for i, px in enumerate(panels):
    canvas.paste(crop, (px, PY))

# 패널 제목
d = ImageDraw.Draw(canvas)
d.text((panels[0], PY - 52), "지금: 두 채널에 두 개씩", fill="#b00020", font=font(30, 700))
d.text((panels[1], PY - 52), "바꾼 뒤: 네 채널에 하나씩", fill="#0a7d32", font=font(30, 700))

# 지금: 왼쪽 바깥 두 칸(새 모듈, 오류 채널), 오른쪽 CPU 쪽 두 칸(기존 모듈)
for s in ("L4", "L3"):
    mark(panels[0], s, (220, 30, 50))
for s in ("R1", "R2"):
    mark(panels[0], s, (240, 150, 20))
# 바꾼 뒤: L4, L2, R2, R4
for s in ("L4", "L2", "R2", "R4"):
    mark(panels[1], s, (20, 160, 70))

d = ImageDraw.Draw(canvas)
for px in panels:                           # 칸 이름
    for s in SLOT:
        d.text((sx(px, s), sy(PY, TOP) - 22), s, fill="#111", font=font(17, 700), anchor="mm")
    d.text((px + int((428 - X0) * S), sy(PY, 250)), "CPU", fill="white", font=font(30, 700), anchor="mm",
           stroke_width=3, stroke_fill="black")


def arrow(x0, x1, y, color):
    d.line((x0, y, x1, y), fill=color, width=6)
    s = 1 if x1 > x0 else -1
    d.polygon([(x1, y), (x1 - s * 18, y - 11), (x1 - s * 18, y + 11)], fill=color)


# 옮기는 두 개를 화살표로 보임
yA = sy(PY, 330)
arrow(sx(panels[1], "L3"), sx(panels[1], "L2"), yA, (20, 90, 200))
arrow(sx(panels[1], "R1"), sx(panels[1], "R4"), yA, (20, 90, 200))

# 범례
ly = PY + PH + 22
items = [((220, 30, 50), "새로 꽂은 두 개. 한 채널에 둘. 여기서 오류(채널 A)"),
         ((240, 150, 20), "원래 있던 두 개. 한 채널에 둘"),
         ((20, 160, 70), "바꾼 뒤 꽂을 칸. 채널마다 하나"),
         ((20, 90, 200), "옮길 모듈: L3 → L2, R1 → R4")]
for k, (c, t) in enumerate(items):
    x = 40 + (k % 2) * 720
    y = ly + (k // 2) * 40
    d.rectangle((x, y + 6, x + 28, y + 30), fill=c)
    d.text((x + 40, y + 2), t, fill="#222", font=font(22))

steps = [
    "1. VM 네 대와 호스트를 끄고, 전원 케이블을 뽑습니다.",
    "2. 왼쪽: L3 의 모듈을 L2 로 옮깁니다. L4 는 그대로 둡니다.",
    "3. 오른쪽: R1 의 모듈을 R4 로 옮깁니다. R2 는 그대로 둡니다.",
    "4. 양쪽 걸쇠가 딸깍 잠길 때까지 끝까지 눌러 꽂습니다.",
    "5. 부팅 메뉴에서 memtest86+ 를 한 바퀴 돌립니다(64GB 에 1~2시간).",
    "6. 부팅한 뒤 EDAC 에서 네 모듈이 서로 다른 채널에 잡히고 오류 수가 0 인지 확인합니다.",
    "    오류가 계속 나면 그 모듈만 다른 칸으로 옮겨 봅니다. 오류가 모듈을 따라가면 그 모듈을 바꿉니다.",
]
sy0 = ly + 100
for k, t in enumerate(steps):
    d.text((40, sy0 + k * 38), t, fill="#111", font=font(24, 500))
note = ("칸 이름 L1~L4, R1~R4 는 이 그림에서 붙인 이름입니다(1 이 CPU 쪽). 칸 선택은 EDAC 기록과 사진으로 추정했습니다. "
        "슬롯 끝에 A1, B1 처럼 '1'로 끝나는 이름이 인쇄돼 있으면 그 칸을 따르세요.")
d.text((40, sy0 + len(steps) * 38 + 14), note, fill="#666", font=font(18))
canvas.save(OUT)
print(OUT, canvas.size)

"""X99-D8 메모리 배치 안내 그림: 지금(채널 둘에 두 개씩)과 바꾼 뒤(채널 넷에 하나씩)."""
import os
from PIL import Image, ImageDraw, ImageFont

HOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"   # host/ 폴더
SRC = HOST + "images/photos/photo07-board-shop-X99-D8.png"
OUT = HOST + "images/guides/x99-d8-memory-layout-v3.png"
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
d.text((40, 28), "X99-D8 메모리 다시 꽂기: 모듈마다 CPU 쪽으로 한 칸씩", fill="#111", font=font(44, 700))
d.text((40, 92), "채널마다 CPU에 가까운 칸이 1번 칸입니다(왼쪽 맨 안쪽 칸에 DIMMA1 인쇄). 지금은 네 모듈이 모두 2번 칸에 있어서 FF 에서 멈춥니다.",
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
d.text((panels[0], PY - 52), "지금: 모두 2번 칸 (FF)", fill="#b00020", font=font(30, 700))
d.text((panels[1], PY - 52), "바꾼 뒤: 모두 1번 칸", fill="#0a7d32", font=font(30, 700))

# 지금: 왼쪽 바깥 두 칸(새 모듈, 오류 채널), 오른쪽 CPU 쪽 두 칸(기존 모듈)
for s in ("L4", "L2", "R2", "R4"):
    mark(panels[0], s, (240, 150, 20))
# 바꾼 뒤: L4, L2, R2, R4
for s in ("L3", "L1", "R1", "R3"):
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
for a, b in (("L4", "L3"), ("L2", "L1"), ("R2", "R1"), ("R4", "R3")):
    arrow(sx(panels[1], a), sx(panels[1], b), yA, (20, 90, 200))
for s, n in (("L1", "A1"), ("L3", "B1"), ("R1", "C1"), ("R3", "D1")):
    d.text((sx(panels[1], s), PY + PH + 16), n, fill=(20, 160, 70), font=font(24, 800), anchor="mm")

# 범례
ly = PY + PH + 48
items = [((240, 150, 20), "지금 꽂힌 칸 (L4, L2, R2, R4)"),
         ((20, 160, 70), "옮길 칸 (L3=B1, L1=A1, R1=C1, R3=D1)"),
         ((20, 90, 200), "모듈마다 CPU 쪽으로 한 칸"),
         ((255, 255, 255), "")]
for k, (c, t) in enumerate(items):
    x = 40 + (k % 2) * 720
    y = ly + (k // 2) * 40
    d.rectangle((x, y + 6, x + 28, y + 30), fill=c)
    d.text((x + 40, y + 2), t, fill="#222", font=font(22))

steps = [
    "1. 전원 케이블을 뽑습니다.",
    "2. 왼쪽 묶음: L2 의 모듈을 L1 으로, L4 의 모듈을 L3 로 옮깁니다(각각 CPU 쪽으로 한 칸).",
    "3. 오른쪽 묶음: R2 의 모듈을 R1 으로, R4 의 모듈을 R3 로 옮깁니다(각각 CPU 쪽으로 한 칸).",
    "4. 양쪽 걸쇠가 딸깍 잠길 때까지 끝까지 눌러 꽂습니다. 쿨러 옆 칸(L1, R1)은 특히 확인합니다.",
    "5. JCMOS 점퍼를 잠깐 잇거나 BAT1 전지를 1~2분 빼서 CMOS 를 초기화하고 켭니다. 첫 부팅은 2~3분 걸릴 수 있습니다.",
    "6. 그래도 FF 면 모듈 하나만 L1(A1)에 꽂아 켜 보고, R1 → L3 → R3 순서로 하나씩 늘립니다.",
    "    FF 가 다시 나오면 마지막에 넣은 모듈이나 칸이 문제입니다.",
]
sy0 = ly + 100
for k, t in enumerate(steps):
    d.text((40, sy0 + k * 38), t, fill="#111", font=font(24, 500))
note = ("L1~L4, R1~R4 는 이 그림에서 붙인 이름입니다(1 이 CPU 쪽). A1 과 C1 은 보드 인쇄로 확인했고, B1 과 D1 은 같은 규칙으로 추정했습니다.")
d.text((40, sy0 + len(steps) * 38 + 14), note, fill="#666", font=font(18))
canvas.save(OUT)
print(OUT, canvas.size)

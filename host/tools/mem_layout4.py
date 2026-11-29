"""X99-D8 메모리를 하나씩 늘려 가며 시험하는 순서(세 단계)를 처음 그림과 같은 방식으로 그림."""
import os
from PIL import Image, ImageDraw, ImageFont

HOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"   # host/ 폴더
SRC = HOST + "images/photos/photo07-board-shop-X99-D8.png"
OUT = HOST + "images/guides/x99-d8-memory-test-steps.png"
FONT = os.path.expanduser("~/.local/share/fonts/NotoSansKR.ttf")


def font(size, weight=500):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


board = Image.open(SRC).convert("RGB")
X0, Y0, X1, Y1 = 225, 80, 635, 425
S = 1.12
crop = board.crop((X0, Y0, X1, Y1)).resize((int((X1 - X0) * S), int((Y1 - Y0) * S)))
PW, PH = crop.size
SLOT = {"L4": 269, "L3": 286, "L2": 304, "L1": 320, "R1": 536, "R2": 555, "R3": 572, "R4": 589}
NAME = {"L1": "A1", "L3": "B1", "R1": "C1", "R3": "D1"}
TOP, BOT = 100, 400
OLD, NEW1, NEW2 = (30, 110, 230), (150, 60, 200), (220, 40, 120)
MOD = {"기존": OLD, "새①": NEW1, "새②": NEW2}
STEPS = [
    ("1단계: 기존 모듈 두 개만", {"L1": "기존", "R1": "기존"}, set()),
    ("2단계: 새① 하나 더하기", {"L1": "기존", "R1": "기존", "R3": "새①"}, {"R3"}),
    ("3단계: 새② 하나 더하기", {"L1": "기존", "R1": "기존", "R3": "새①", "L3": "새②"}, {"L3"}),
]

W = 1500
GAP = (W - 3 * PW) // 4
canvas = Image.new("RGB", (W, 1240), "white")
d = ImageDraw.Draw(canvas)
d.text((40, 24), "X99-D8 메모리 하나씩 늘려 가며 시험하기", fill="#111", font=font(42, 800))
d.text((40, 84), "모듈 네 개를 한꺼번에 꽂으면 어느 모듈이나 칸이 문제인지 알 수 없습니다. 오류가 없던 기존 모듈부터 꽂고, 새 모듈을 하나씩 더합니다.",
       fill="#333", font=font(20))

# 준비
d.rounded_rectangle((40, 128, W - 40, 236), radius=12, fill=(245, 247, 250), outline=(210, 215, 225))
d.text((60, 140), "준비", fill="#111", font=font(24, 800))
prep = [
    "지금 기존 모듈은 오른쪽 R1, R3 에, 새 모듈은 왼쪽 L1, L3 에 있습니다. 네 개를 모두 빼고 테이프로 '기존', '새①', '새②' 를 표시합니다.",
    "단계마다: 전원 케이블 뽑기 → 꽂기(걸쇠 양쪽 딸깍) → 켜고 5분 기다리기 → Claude 에게 \"떴는지 확인\" 이라고 말하기. 1단계 전에는 CMOS 를 초기화합니다.",
]
for k, t in enumerate(prep):
    d.text((130, 144 + k * 40), t, fill="#222", font=font(19))

PY = 330
for i, (title, fill, added) in enumerate(STEPS):
    px = GAP + i * (PW + GAP)
    d = ImageDraw.Draw(canvas)
    d.text((px, PY - 64), title, fill="#111", font=font(27, 800))
    canvas.paste(crop, (px, PY))
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for s, m in fill.items():
        cx = px + int((SLOT[s] - X0) * S)
        x0, x1 = cx - int(7 * S), cx + int(7 * S)
        c = MOD[m]
        od.rectangle((x0, PY + int((TOP - Y0) * S), x1, PY + int((BOT - Y0) * S)), fill=c + (170,), outline=c + (255,), width=3)
        if s in added:   # 이번 단계에 더하는 칸은 노란 테두리로 강조
            od.rectangle((x0 - 5, PY + int((TOP - Y0) * S) - 5, x1 + 5, PY + int((BOT - Y0) * S) + 5), outline=(255, 200, 0, 255), width=5)
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), ov).convert("RGB"))
    d = ImageDraw.Draw(canvas)
    for s in SLOT:
        d.text((px + int((SLOT[s] - X0) * S), PY - 14), s, fill="#555", font=font(14, 700), anchor="mm")
    d.text((px + int((428 - X0) * S), PY + int((250 - Y0) * S)), "CPU", fill="white", font=font(28, 800), anchor="mm",
           stroke_width=3, stroke_fill="black")
    for s, m in fill.items():
        cx = px + int((SLOT[s] - X0) * S)
        d.text((cx, PY + PH + 16), m, fill=MOD[m], font=font(17, 800), anchor="mm")
        d.text((cx, PY + PH + 38), NAME[s], fill="#333", font=font(16, 700), anchor="mm")
    mem = {0: "32GB", 1: "48GB", 2: "64GB"}[i]
    d.text((px, PY + PH + 58), f"합계 {mem}" + ("  · 이번에 더하는 칸: 노란 테두리" if added else "  · CMOS 초기화 후 켜기"), fill="#444", font=font(17))

# 막히면
by = PY + PH + 104
d.rounded_rectangle((40, by, W - 40, by + 300), radius=12, fill=(255, 248, 240), outline=(240, 200, 160))
d.text((60, by + 14), "안 뜨거나 오류가 나면", fill="#a04000", font=font(25, 800))
rules = [
    "• 1단계에서 안 뜨면: 기존 모듈 두 개를 원래 자리(오른쪽 CPU 쪽 두 칸, R1 과 R2)에 꽂습니다. 업그레이드 전에 쓰던 32GB 상태라 호스트는 뜹니다.",
    "• 2단계나 3단계에서 안 뜨거나, Claude 가 확인한 오류 수가 늘면: 방금 더한 새 모듈을 빼고, 다른 새 모듈을 같은 칸에 꽂아 봅니다.",
    "     - 두 새 모듈 모두 그 칸에서만 문제 → 칸(채널) 문제입니다. 그 칸을 비우고 모듈 세 개(48GB)로 씁니다.",
    "     - 한 모듈만 어느 칸에서나 문제 → 그 모듈의 불량입니다. 빼고 48GB 로 쓰다가 교환합니다.",
    "• 48GB 면 지금 VM 네 대의 메모리 합계(34.8GiB)가 들어갑니다. 32GB 인 1단계에서는 VM 이 모두 켜지면 빠듯하니, 뜨면 바로 알려 주세요.",
]
for k, t in enumerate(rules):
    d.text((70, by + 60 + k * 44), t, fill="#222", font=font(19))
d.text((40, by + 316), "L1~L4, R1~R4 는 그림에서 붙인 이름(1 이 CPU 쪽)입니다. A1, C1 은 보드 인쇄로 확인했고 B1, D1 은 같은 규칙으로 추정했습니다.",
       fill="#777", font=font(16))
canvas = canvas.crop((0, 0, W, by + 350))
canvas.save(OUT)
print(OUT, canvas.size)

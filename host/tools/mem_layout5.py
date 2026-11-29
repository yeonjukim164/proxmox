"""X99-D8 메모리를 하나씩 늘려 가며 시험하는 순서(세 단계)를 처음 그림과 같은 방식으로 그림."""
import os
from PIL import Image, ImageDraw, ImageFont

HOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"   # host/ 폴더
SRC = HOST + "images/photos/photo07-board-shop-X99-D8.png"
OUT = HOST + "images/guides/x99-d8-memory-right-bank.png"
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
NAME = {"R1": "C1", "R2": "C2", "R3": "D1", "R4": "D2"}
TOP, BOT = 100, 400
OLD, NEW1, NEW2 = (30, 110, 230), (150, 60, 200), (220, 40, 120)
MOD = {"기존": OLD, "받은①": NEW1, "받은②": NEW2}
STEPS = [
    ("1단계: 원래 배치 그대로", {"R1": "기존", "R2": "기존"}, set()),
    ("2단계: 받은① 더하기", {"R1": "기존", "R2": "기존", "R3": "받은①"}, {"R3"}),
    ("3단계: 받은② 더하기", {"R1": "기존", "R2": "기존", "R3": "받은①", "R4": "받은②"}, {"R4"}),
]

W = 1500
GAP = (W - 3 * PW) // 4
canvas = Image.new("RGB", (W, 1320), "white")
d = ImageDraw.Draw(canvas)
d.text((40, 24), "X99-D8 오른쪽 네 칸만으로 다시 시험하기", fill="#111", font=font(42, 800))
d.text((40, 84), "왼쪽 묶음의 CPU 쪽 칸(L1, L2)에 꽂은 배치는 모두 FF 나 60 에서 멈췄고, 오른쪽 R1, R2 에만 꽂던 원래 배치는 잘 떴습니다. 왼쪽 네 칸은 비우고 오른쪽만 씁니다.",
       fill="#333", font=font(20))

# 준비
d.rounded_rectangle((40, 128, W - 40, 236), radius=12, fill=(245, 247, 250), outline=(210, 215, 225))
d.text((60, 140), "준비", fill="#111", font=font(24, 800))
prep = [
    "네 개를 모두 빼고, 원래 R1, R2 에 쓰던 두 개는 '기존', 돌려받은 두 개는 '받은①', '받은②' 로 테이프 표시합니다. 왼쪽 네 칸은 모두 비웁니다.",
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
    mem = {0: "32GB", 1: "48GB", 2: "64GB"}[i]
    for k, s in enumerate(("R1", "R2", "R3", "R4")):
        y = PY + PH + 12 + k * 28
        m = fill.get(s)
        c = MOD[m] if m else (190, 190, 190)
        d.rectangle((px, y + 5, px + 18, y + 23), fill=c)
        t = f"{s} ({NAME[s]}): {m or '비움'}" + ("   ← 이번에 더함" if s in added else "")
        d.text((px + 28, y), t, fill="#222" if m else "#999", font=font(19, 800 if s in added else 500))
    d.text((px, PY + PH + 12 + 4 * 28 + 8), f"합계 {mem}" + ("" if added else "  · CMOS 초기화 후 켜기"), fill="#444", font=font(17))

# 막히면
by = PY + PH + 176
d.rounded_rectangle((40, by, W - 40, by + 300), radius=12, fill=(255, 248, 240), outline=(240, 200, 160))
d.text((60, by + 14), "안 뜨거나 오류가 나면", fill="#a04000", font=font(25, 800))
rules = [
    "• 1단계에서도 FF 면: 원래 배치인데 안 뜨는 것이라 모듈 탓이 아닙니다. CMOS 를 다시 초기화하고 기존 모듈 하나만 R1 에 꽂아 봅니다.",
    "     그래도 FF 면 CPU 보조 전원(ATXPWR2, 8핀)이 끝까지 꽂혔는지 보고, 쿨러를 풀어 CPU 를 다시 장착합니다(소켓 핀 접촉 확인).",
    "• 2단계나 3단계에서 FF 가 나오거나 Claude 가 오류 증가를 확인하면: 방금 더한 받은 모듈의 불량입니다. 빼고 쓰다가 교환합니다.",
    "• 3단계까지 오류 없이 뜨면: 받은 모듈은 정상이고 왼쪽 묶음(칸이나 CPU 소켓 접촉)이 문제였습니다. 오른쪽 네 칸으로 64GB 를 씁니다.",
    "     왼쪽은 나중에 쿨러와 CPU 를 다시 장착해 소켓 핀을 확인하면 되살릴 수 있습니다. 1단계(32GB)에서는 VM 이 빠듯하니 뜨면 바로 알려 주세요.",
]
for k, t in enumerate(rules):
    d.text((70, by + 60 + k * 44), t, fill="#222", font=font(19))
d.text((40, by + 316), "R1~R4 는 그림에서 붙인 이름(R1 이 CPU 쪽)입니다. C1, C2 는 보드 인쇄로 확인했고 D1, D2 는 같은 규칙으로 추정했습니다. 채널마다 1번 칸을 먼저 채웁니다.",
       fill="#777", font=font(16))
canvas = canvas.crop((0, 0, W, by + 350))
canvas.save(OUT)
print(OUT, canvas.size)

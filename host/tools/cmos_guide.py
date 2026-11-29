"""X99-D8 의 CMOS 초기화 방법(JCMOS 점퍼, 또는 BAT1 전지)을 사용자 사진 위에 표시함."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

HOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"   # host/ 폴더
IMG = HOST + "images/photos/"
OUT = HOST + "images/guides/x99-d8-cmos-reset.png"
FONT = os.path.expanduser("~/.local/share/fonts/NotoSansKR.ttf")


def font(size, weight=500):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


RED, GREY, GREEN, BLUE = (230, 40, 40), (150, 150, 150), (20, 160, 70), (30, 110, 230)
W = 1500
canvas = Image.new("RGB", (W, 1800), "white")
d = ImageDraw.Draw(canvas)
d.text((40, 24), "X99-D8 CMOS 초기화하기", fill="#111", font=font(42, 800))
d.text((40, 84), "디버그 코드 표시창(LED1) 오른쪽 아래의 JCMOS 점퍼를 씁니다. 옆에 NORMAL 1-2, CLEAR CMOS 2-3 이라고 인쇄돼 있습니다.",
       fill="#333", font=font(20))

# 1) 사진: LED1 주변 (사진 10), 3배 확대
X0, Y0, X1, Y1 = 560, 1110, 940, 1300
K = 3
photo = Image.open(IMG + "10.png").convert("RGB").crop((X0, Y0, X1, Y1))
photo = ImageOps.autocontrast(photo.resize((photo.width * K, photo.height * K), Image.LANCZOS))
PX, PY = 40, 140
canvas.paste(photo, (PX, PY))
d = ImageDraw.Draw(canvas)


def box(x0, y0, x1, y1, color, width=6):   # 사진 안 좌표(확대 후)로 상자를 그림
    d.rectangle((PX + x0, PY + y0, PX + x1, PY + y1), outline=color, width=width)


box(595, 335, 780, 460, RED)          # JCMOS
box(370, 345, 515, 465, GREY, 4)      # JPWR1
d.text((PX + 600, PY + 470), "JCMOS (이것)", fill=RED, font=font(26, 800), stroke_width=3, stroke_fill="white")
d.text((PX + 330, PY + 470), "JPWR1: 건드리지 않기", fill="#666", font=font(20, 700), stroke_width=3, stroke_fill="white")
d.text((PX + 175, PY - 2), "LED1 (코드 표시창)", fill="#fff", font=font(20, 700), stroke_width=3, stroke_fill="black")

# 2) 핀 그림: 평소와 초기화
gy = PY + photo.height + 30
d.text((40, gy), "JCMOS 핀 세 개 (사진 방향 그대로)", fill="#111", font=font(24, 800))


def pins(gx, y, cap, title, color):
    d.text((gx, y), title, fill=color, font=font(22, 800))
    cx0 = gx + 40
    xs = [cx0 + k * 70 for k in range(3)]
    for k, x in enumerate(xs):
        d.ellipse((x - 14, y + 70 - 14, x + 14, y + 70 + 14), fill=(200, 200, 200), outline="#555", width=2)
        d.text((x, y + 108), ("왼쪽", "가운데", "오른쪽")[k], fill="#444", font=font(17), anchor="mm")
    a, b = cap
    d.rounded_rectangle((xs[a] - 24, y + 70 - 22, xs[b] + 24, y + 70 + 22), radius=8, outline=color, width=6)


pins(60, gy + 50, (1, 2), "평소(NORMAL): 캡이 가운데 + 오른쪽, 왼쪽 핀은 빔", GREEN)
pins(760, gy + 50, (0, 1), "초기화(CLEAR): 캡을 빈 핀 쪽으로 한 칸, 10초", RED)

# 3) 순서
sy = gy + 230
d.text((40, sy), "순서", fill="#111", font=font(28, 800))
steps = [
    "1. 호스트를 끄고, 파워 서플라이 뒤의 스위치를 끈 다음 전원 케이블을 뽑습니다.",
    "2. 케이스 전원 버튼을 5~10초 눌러 남은 전기를 뺍니다.",
    "3. JCMOS 의 검은 캡을 뽑아, 캡이 덮지 않은 빈 핀 쪽으로 한 칸 옮겨 꽂습니다(사진에서는 왼쪽 + 가운데).",
    "4. 10~15초 기다립니다.",
    "5. 캡을 원래 자리(가운데 + 오른쪽)로 되돌립니다. 되돌리지 않으면 부팅되지 않습니다.",
    "6. 전원 케이블을 꽂고 켭니다. 첫 부팅은 오래 걸리고 한두 번 다시 켜질 수 있습니다. 5분 기다린 뒤 알려 주세요.",
]
for k, t in enumerate(steps):
    d.text((60, sy + 50 + k * 42), t, fill="#222", font=font(22))

# 4) 다른 방법: BAT1 전지
by = sy + 50 + len(steps) * 42 + 30
d.rounded_rectangle((40, by, W - 40, by + 250), radius=12, fill=(245, 247, 250), outline=(210, 215, 225))
bat = Image.open(IMG + "13.png").convert("RGB").crop((0, 1060, 200, 1240))
bat = ImageOps.autocontrast(bat.resize((bat.width * 1, bat.height * 1)))
canvas.paste(bat, (60, by + 35))
d = ImageDraw.Draw(canvas)
d.rectangle((60 + 5, by + 35 + 20, 60 + 125, by + 35 + 140), outline=BLUE, width=5)
d.text((290, by + 30), "점퍼가 잘 안 되면: BAT1 전지 빼기", fill="#111", font=font(24, 800))
alt = [
    "1~2 번은 같습니다(전원 케이블 뽑기, 전원 버튼 눌러 전기 빼기).",
    "그래픽 카드 슬롯 아래의 동그란 코인 전지(BAT1, CR2032)를 빼고 5분 기다린 뒤 다시 끼웁니다.",
    "점퍼보다 오래 걸리지만 결과는 같습니다.",
]
for k, t in enumerate(alt):
    d.text((290, by + 80 + k * 40), t, fill="#222", font=font(21))
d.text((40, by + 270), "초기화하면 BIOS 설정이 기본값으로 돌아갑니다. 호스트가 뜨면 Claude 가 가상화(VT-x) 설정 때문에 VM 이 못 켜지는지도 확인합니다.",
       fill="#666", font=font(18))
canvas = canvas.crop((0, 0, W, by + 310))
canvas.save(OUT)
print(OUT, canvas.size)

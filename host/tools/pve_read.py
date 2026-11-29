"""Proxmox API 를 GET 으로만 읽어 호스트와 VM 의 상태를 요약함. 토큰은 출력하지 않음."""
import json, os, ssl, sys, urllib.request

TOKEN = open(os.path.expanduser("~/.config/proxmox/api-token")).read().strip()
BASE = "https://192.168.0.13:8006/api2/json"
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE   # 홈랩의 자체 서명 인증서


def get(path):
    req = urllib.request.Request(BASE + path, headers={"Authorization": "PVEAPIToken=" + TOKEN})
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=30) as r:
            return json.load(r)["data"]
    except Exception as e:
        return {"error": str(e)[:200]}


gib = lambda b: round(b / 2**30, 1) if isinstance(b, (int, float)) else b
for path in sys.argv[1:]:
    d = get(path)
    print(f"== {path}")
    print(json.dumps(d, ensure_ascii=False, default=str)[:3000])

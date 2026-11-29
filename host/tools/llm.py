"""Ollama에 같은 질문을 보내 생성 속도(토큰/초)를 잼.
사용: kubectl -n kubeflow-user-example-com exec -i deploy/dakkabot -- python - < llm.py"""
import json
import urllib.request

URL = "http://ollama.llm.svc.cluster.local:11434/api/generate"
THREADS = 14  # 이 파드의 CPU 한도(16) 안쪽. 기본값(28)이면 한도에 걸려 멈추는 시간이 결과에 섞임


def gen():
    body = {"model": "llama3.2:latest", "prompt": "Explain how a CPU cache works, step by step.",
            "stream": False, "keep_alive": "30m",
            "options": {"temperature": 0, "seed": 1, "num_predict": 64, "num_thread": THREADS}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=300))
    return r["eval_count"] / r["eval_duration"] * 1e9, r["eval_count"]


gen()  # 모델을 이 스레드 수로 올려 두기 위함. 첫 호출은 재지 않음
runs = sorted(gen() for _ in range(3))
print(f"llama3.2 3B generate, num_thread {THREADS}: median {runs[1][0]:.2f} tok/s "
      f"(all {' '.join(f'{r:.2f}' for r, _ in runs)}; tokens {runs[1][1]})", flush=True)

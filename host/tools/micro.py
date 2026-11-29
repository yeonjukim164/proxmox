"""VM 안에서 커널과 VM 출입이 잦은 일의 속도를 잼: 프로세스 만들기, fdatasync, 짧은 잠.
사용: kubectl -n kubeflow-user-example-com exec -i deploy/dakkabot -- python - < micro.py"""
import os
import statistics
import subprocess
import tempfile
import time


def spawn_us():
    t = time.perf_counter()
    for _ in range(100):
        subprocess.run(["/usr/bin/true"])
    return (time.perf_counter() - t) / 100 * 1e6


def fsync_ms():
    fd, path = tempfile.mkstemp()
    lat = []
    try:
        for _ in range(300):
            t = time.perf_counter()
            os.pwrite(fd, b"x" * 4096, 0)
            os.fdatasync(fd)
            lat.append((time.perf_counter() - t) * 1e3)
    finally:
        os.close(fd)
        os.unlink(path)
    lat.sort()
    return lat[150], lat[296]  # p50, p99


def sleep_us(sec, n):
    t = time.perf_counter()
    for _ in range(n):
        time.sleep(sec)
    return (time.perf_counter() - t) / n * 1e6


# /tmp가 메모리(tmpfs)면 fdatasync 값이 디스크를 재지 않으므로 파일 시스템 종류를 같이 적음
mounts = [(l.split()[4], l.split(" - ")[1].split()[0]) for l in open("/proc/self/mountinfo")]
tmp_fs = max((m for m in mounts if "/tmp/".startswith(m[0].rstrip("/") + "/")), key=lambda m: len(m[0]))[1]

print(f"spawn /usr/bin/true: {statistics.median(spawn_us() for _ in range(5)):.0f} us", flush=True)
f = [fsync_ms() for _ in range(3)]
print(f"fdatasync 4K on /tmp ({tmp_fs}): p50 {statistics.median(x[0] for x in f):.2f} ms, "
      f"p99 {statistics.median(x[1] for x in f):.2f} ms", flush=True)
print(f"sleep(50us): {statistics.median(sleep_us(0.00005, 2000) for _ in range(5)):.1f} us", flush=True)
# 1ms는 KVM halt polling(200us)보다 길어서, 호스트 CPU가 깊은 절전 상태(C6)에 들어갔다가 깨어나는 시간이 섞임
print(f"sleep(1ms): {statistics.median(sleep_us(0.001, 300) for _ in range(3)):.1f} us", flush=True)

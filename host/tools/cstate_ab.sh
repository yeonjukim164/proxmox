#!/bin/bash
# 호스트의 C6를 켜고 끄며 재는 스크립트(켬, 끔, 끔, 켬 순서). 끝나면 C6는 켜진 상태로 돌아감.
# VM 쪽 측정에는 default 네임스페이스의 cstate-bench 파드(python:3.11-slim)를 씀.
set -u
T=$(cd "$(dirname "$0")" && pwd)
export KUBECONFIG=$HOME/.kube/homelab.conf
SSH=(ssh -i "$HOME/.ssh/proxmox_tofu_ed25519" -o ConnectTimeout=10 -o BatchMode=yes root@192.168.0.13)

# state4가 C6인 것은 2026-11-28에 CPU 28개 모두에서 확인함(intel_idle)
c6_disable() {
  "${SSH[@]}" "for f in /sys/devices/system/cpu/cpu*/cpuidle/state4/disable; do echo $1 > \$f; done; echo \"--- \$(date +%T) C6 disable=\$(cat /sys/devices/system/cpu/cpu*/cpuidle/state4/disable | sort -u)\""
}

phase() {
  echo "=== $1 $(date +%T)"
  "${SSH[@]}" 'r=/sys/class/powercap/intel-rapl:0; a=$(cat $r/energy_uj); sleep 20; b=$(cat $r/energy_uj); d=$((b - a)); [ $d -lt 0 ] && d=$((d + $(cat $r/max_energy_range_uj))); echo "CPU 패키지 전력(20초 평균): $(awk -v d=$d "BEGIN{printf \"%.1f\", d/20e6}") W, load1=$(cut -d" " -f1 /proc/loadavg)"
python3 -c "import time; n=500; t=time.perf_counter(); [time.sleep(0.001) for _ in range(n)]; print(f\"host sleep(1ms): {(time.perf_counter()-t)/n*1e6:.0f} us\")"'
  kubectl --request-timeout=30s -n default exec -i cstate-bench -- python - < "$T/micro.py"
}

phase A1-c6-on
c6_disable 1
phase B1-c6-off
phase B2-c6-off
c6_disable 0
phase A2-c6-on

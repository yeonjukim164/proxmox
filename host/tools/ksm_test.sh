#!/bin/bash
# KSM을 켜고 끄며 재는 스크립트. 사용: ksm_test.sh bench|start|sample <분>|revert
#   bench : 호스트 300MB 복사, ksm-bench 파드 안의 micro.py
#   start : ksmtuned를 멈추고 KSM을 ksmtuned의 최대 속도(1250쪽, 25ms)로 켬
#   sample: 30초마다 합친 메모리, ksmd CPU, 2MB 페이지(AnonHugePages), 남은 메모리를 적음
#   revert: 합친 페이지를 풀고(run=2) 원래 설정으로 돌린 뒤 ksmtuned를 다시 켬
set -u
T=$(cd "$(dirname "$0")" && pwd)
export KUBECONFIG=$HOME/.kube/homelab.conf
SSH=(ssh -i "$HOME/.ssh/proxmox_tofu_ed25519" -o ConnectTimeout=10 -o BatchMode=yes root@192.168.0.13)
K=/sys/kernel/mm/ksm

case "$1" in
bench)
  echo "=== bench $(date +%T)"
  "${SSH[@]}" "echo \"load1=\$(cut -d' ' -f1 /proc/loadavg) ksm_run=\$(cat $K/run)\"; for i in 1 2 3 4 5; do python3 -c 'import time; b=bytearray(300*2**20); t=time.perf_counter(); bytes(b); print(round(0.3145728/(time.perf_counter()-t), 2), end=\" \")'; done; echo 'GB/s (host 300MB copy x5)'"
  kubectl --request-timeout=30s -n default exec -i ksm-bench -- python - < "$T/micro.py"
  ;;
start)
  "${SSH[@]}" "systemctl stop ksmtuned; echo 1250 > $K/pages_to_scan; echo 25 > $K/sleep_millisecs; echo 1 > $K/run; echo \"--- \$(date +%T) ksmtuned=\$(systemctl is-active ksmtuned) run=\$(cat $K/run) pages_to_scan=\$(cat $K/pages_to_scan) sleep_ms=\$(cat $K/sleep_millisecs)\""
  ;;
sample)
  "${SSH[@]}" "p=\$(pgrep -x ksmd); prev=\$(awk '{print \$14+\$15}' /proc/\$p/stat)
for i in \$(seq 1 \$(( $2 * 2 ))); do sleep 30; now=\$(awk '{print \$14+\$15}' /proc/\$p/stat)
  echo \"\$(date +%T) 합친 메모리 \$(( \$(cat $K/pages_sharing) * 4 / 1024 ))MiB(공유 원본 \$(( \$(cat $K/pages_shared) * 4 / 1024 ))MiB) 전체훑기=\$(cat $K/full_scans) ksmd CPU \$(( (now - prev) * 100 / 3000 ))% 2MB페이지 \$(awk '/AnonHugePages/{printf \"%.1f\", \$2/1048576}' /proc/meminfo)GiB 남은메모리 \$(awk '/MemAvailable/{printf \"%.1f\", \$2/1048576}' /proc/meminfo)GiB load1=\$(cut -d' ' -f1 /proc/loadavg)\"; prev=\$now; done"
  ;;
revert)
  # 합친 페이지를 풀면 아낀 만큼 메모리가 다시 필요하므로, 여유가 모자라면 풀지 않고 멈추기만 함
  "${SSH[@]}" "saved=\$(( \$(cat $K/pages_sharing) * 4 / 1024 )); avail=\$(awk '/MemAvailable/{print int(\$2/1024)}' /proc/meminfo)
if [ \$avail -gt \$(( saved + 2048 )) ]; then echo 2 > $K/run; else echo 0 > $K/run; echo \"남은 메모리(\${avail}MiB)가 모자라서 합친 페이지는 풀지 않음\"; fi
while [ \"\$(cat $K/run)\" = 2 ] && [ \$(cat $K/pages_shared) -gt 0 ]; do sleep 2; done
echo 0 > $K/run; echo 100 > $K/pages_to_scan; echo 20 > $K/sleep_millisecs; systemctl start ksmtuned
echo \"--- \$(date +%T) 되돌림: run=\$(cat $K/run) sharing=\$(cat $K/pages_sharing) pages_to_scan=\$(cat $K/pages_to_scan) sleep_ms=\$(cat $K/sleep_millisecs) ksmtuned=\$(systemctl is-active ksmtuned) 2MB페이지 \$(awk '/AnonHugePages/{printf \"%.1f\", \$2/1048576}' /proc/meminfo)GiB\""
  ;;
esac

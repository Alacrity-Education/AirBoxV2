#!/bin/bash
# usage: MEM=22g [CPUS=0-7] tools/sim_capped.sh <tag> <variant> [sim_pi.py args...]
# Like tools/sim.sh, but with a hard container memory cap: if the model does not fit, only the simulation is killed
# (the OOM killer stays inside the container), not the desktop. Log: logs/sim_<variant>_<tag>.log
D="$(cd "$(dirname "$0")/.." && pwd)"; TAG=$1; V=${2%/}; shift 2
mkdir -p "$D/logs"; LOG="$D/logs/sim_${V}_$TAG.log"
echo "=== $(date) sim_pi.py $V $* (cpuset ${CPUS:-0-7}, memory cap ${MEM:-22g})" >> "$LOG"
docker run --rm --user "$(id -u):$(id -g)" --cpuset-cpus="${CPUS:-0-7}" --memory="${MEM:-22g}" --memory-swap="${MEM:-22g}" \
    -e HOME=/tmp -v "$D:/work" -w /work --entrypoint /home/docker/opt/openEMS/venv/bin/python gerber2ems sim_pi.py "$V" "$@" >> "$LOG" 2>&1
rc=$?; echo "=== exit $rc $(date)" >> "$LOG"; exit $rc

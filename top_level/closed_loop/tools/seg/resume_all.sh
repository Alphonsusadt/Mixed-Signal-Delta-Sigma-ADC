#!/bin/bash
# Resume every unfinished segmented job below a folder, each in the background.
# Use after starting the laptop / Docker again:
#   bash resume_all.sh /foss/designs/Portfolio_Mixed_repo/top_level/bias/sim_out/seg
# Then check with:  bash resume_all.sh <folder> --status
# A job already running (lock file with a live pid) is skipped by segrun.py itself.
ROOT=${1:?folder with job directories}
HERE=$(cd "$(dirname "$0")" && pwd)
export HOME=/foss/designs/Portfolio_Mixed_repo/top_level/xschem/sim_out/home_t2   # 2 threads per ngspice
for j in "$ROOT"/*/; do
  [ -f "$j/job.json" ] || continue
  if [ "$2" = "--status" ]; then
    printf "%-45s " "$(basename "$j")"; python3 "$HERE/segrun.py" --status "$j"; continue
  fi
  if grep -q '"status": "DONE"' "$j/job.json"; then echo "done     $(basename "$j")"; continue; fi
  setsid nohup python3 "$HERE/segrun.py" --resume "$j" >> "$j/resume.log" 2>&1 < /dev/null &
  echo "resumed  $(basename "$j")"
done

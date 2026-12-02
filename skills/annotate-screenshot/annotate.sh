#!/usr/bin/env bash
# Open Flameshot to capture and annotate a screenshot; print the saved PNG path.
# Flameshot opens on the monitor under the mouse cursor, so we move the cursor
# to the target monitor first, then restore it afterwards.
#
# Usage: annotate.sh [-m MONITOR_INDEX] [output.png]
#   -m N   target monitor index from `xrandr --listmonitors`
#          (default: first monitor that does NOT hold the cursor; falls back to the current one)
# Exit 1 if the user cancels.
set -u
mon=""
while getopts "m:" o; do case $o in m) mon="$OPTARG";; *) exit 2;; esac; done
shift $((OPTIND-1))
out="${1:-$(mktemp --suffix=.png /tmp/annotate-XXXXXX)}"

eval "$(xdotool getmouselocation --shell)"   # X, Y
ox=$X; oy=$Y

# geometry list: "idx x y w h"
mapfile -t mons < <(xrandr --listmonitors | awk 'NR>1{split($3,a,"[/x+]"); print $1+0, a[5], a[6], a[1], a[3]}')
# a[1]=w a[3]=h a[5]=x a[6]=y

target=""
cur=""
for m in "${mons[@]}"; do
  read -r i x y w h <<<"$m"
  if [ "$ox" -ge "$x" ] && [ "$ox" -lt $((x+w)) ] && [ "$oy" -ge "$y" ] && [ "$oy" -lt $((y+h)) ]; then cur="$m"; fi
  if [ -n "$mon" ] && [ "$i" = "$mon" ]; then target="$m"; fi
done
if [ -z "$mon" ]; then
  for m in "${mons[@]}"; do [ "$m" != "$cur" ] && { target="$m"; break; }; done
fi
[ -z "$target" ] && target="${cur:-}"

if [ -n "$target" ]; then
  read -r i x y w h <<<"$target"
  xdotool mousemove $((x+w/2)) $((y+h/2))
  sleep 0.3
fi

err=$(mktemp)
flameshot gui --raw > "$out" 2>"$err"
xdotool mousemove "$ox" "$oy"

if [ ! -s "$out" ]; then
  rm -f "$out"
  echo "cancelled or empty capture" >&2
  [ -s "$err" ] && { echo "flameshot stderr:" >&2; cat "$err" >&2; }
  rm -f "$err"
  exit 1
fi
rm -f "$err"
echo "$out"

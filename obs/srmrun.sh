#!/bin/sh
# run one search part, restarting past any walk that hangs the game (e.g. walking into the grotto)
p=$1; n=$2; start=${3:-0}
while :; do
  python3 srmsearch.py $p $n $start
  cur=$(cat $SP/srmsearch${SRMTAG}${WALKSET}_$p.cur 2>/dev/null)
  [ "$cur" = done ] && break
  echo "hang at walk $cur, skipping"; start=$((cur + 1))
done

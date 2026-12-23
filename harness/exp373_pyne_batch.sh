#!/bin/bash
export PYNE_NO_LOGO=1
cd /tmp/pyncore
run_one() {
  s="$1"
  out=$(timeout 120 uv run pyne run "$s" SPY_1D --security "1W=SPY_1W" --security "1M=SPY_1M" 2>&1)
  if [ $? -ne 0 ]; then
    reason=$(echo "$out" | grep -iE "error|missing|not found|no such" | head -1 | cut -c1-120)
    echo "FAIL|$s|$reason" >> /tmp/pyne_batch_status.txt
  else
    echo "OK|$s|" >> /tmp/pyne_batch_status.txt
  fi
}
export -f run_one
cat /tmp/pyne_all.txt | xargs -P 6 -I{} bash -c 'run_one {}'
echo DONE >> /tmp/pyne_batch_status.txt

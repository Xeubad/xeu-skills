#!/bin/bash
# timeout_run SECONDS COMMAND [ARG...]
# 142 = timeout; 其他非零 = 命令本身失败
timeout_run() {
  local sec="$1"; shift
  ( "$@" ) & local pid=$!
  ( sleep "$sec"; kill -TERM $pid 2>/dev/null ) & local killer=$!
  wait $pid 2>/dev/null; local ret=$?
  kill -TERM $killer 2>/dev/null; wait $killer 2>/dev/null
  if [ $ret -eq 143 ] || [ $ret -eq 124 ]; then
    echo "timeout after ${sec}s: $*" >&2
    return 142
  fi
  return $ret
}

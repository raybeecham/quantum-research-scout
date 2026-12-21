#!/usr/bin/env bash
# Fail closed on errors AND hangs; keep the exact-artifact checks and their logs.
set -euo pipefail

run_check() {
  local name="$1" budget="$2"
  shift 2
  mkdir -p site/verification/gate
  echo "::group::Release gate: $name (limit $budget)"
  local status=0
  # GNU timeout terminates the process group, including browser descendants.
  # SIGKILL bounds cleanup even if a browser ignores SIGTERM.
  timeout --kill-after=15s "$budget" "$@" 2>&1 | tee "site/verification/gate/$name.log" || status=$?
  echo "::endgroup::"
  if (( status != 0 )); then
    echo "::error::Release gate $name failed (exit $status; budget $budget). Publication blocked."
    return "$status"
  fi
}

browser_stalled() {
  # A Playwright action or wait that timed out is a stall, not a finding:
  # assertions (including expect() timeouts) raise AssertionError instead.
  local log="$1"
  grep -q '^playwright\._impl\._errors\.TimeoutError: ' "$log" && ! grep -q '^AssertionError' "$log"
}

run_check_retry_hang() {
  # Exactly one retry, and only for a stalled browser: a hang (exit 124) or a
  # Playwright action timeout with no finding. Any finding or other error still
  # blocks publication at once, and a second stall blocks it too.
  local name="$1" status=0
  local log="site/verification/gate/$name.log"
  run_check "$@" || status=$?
  if (( status == 124 )); then
    mv "$log" "site/verification/gate/$name-hang.log"
    echo "::warning::Release gate $name hung once; retrying it one time."
  elif (( status != 0 )) && browser_stalled "$log"; then
    mv "$log" "site/verification/gate/$name-stall.log"
    echo "::warning::Release gate $name stalled on a browser timeout once; retrying it one time."
  else
    return "$status"
  fi
  status=0
  run_check "$@" || status=$?
  return "$status"
}

main() {
  mkdir -p site/verification/gate
  python -u -m http.server 8765 --bind 127.0.0.1 --directory site >site/verification/gate/server.log 2>&1 &
  preview_pid=$!
  trap 'kill "$preview_pid" 2>/dev/null || true' EXIT
  # Rarely a browser stalls with no finding: accessibility after every Axe
  # audit passed (Dec 11 and 13), frontier_round2 mid-route (Dec 8 and 15).
  # A browser can also stall for 30s and time out one action: frontier_round2
  # waited on the Source health search box (Dec 18 and 20) on commits whose
  # earlier deploys had passed the same check.
  # A hang or stall alone earns one fresh attempt; any finding still blocks at once.
  for check in frontier_round2 lazy_data round4 hourly_news tab_cleanup conferences accessibility; do
    run_check_retry_hang "$check" 5m python -u "scripts/verify_${check}_browser.py" --channel chromium
  done
  run_check publication 10m xvfb-run -a python -u scripts/verify_publication_gate.py --channel chromium --headed
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  main "$@"
fi

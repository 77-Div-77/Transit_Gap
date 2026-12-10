#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  raw) bash scripts/run.sh; start=2 ;;
  prepared) start=2 ;;
  network) start=3 ;;
  *) echo 'Usage: run_reference.sh raw|prepared|network (use a working copy)' >&2; exit 2 ;;
esac
for ((n=start;n<=7;n++)); do
  printf 'Stage %d started %s\n' "$n" "$(date -u +%FT%TZ)"
  time bash "scripts/run_stage$n.sh"
done

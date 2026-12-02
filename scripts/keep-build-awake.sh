#!/bin/bash
# Reuse Caffeine's display assertion when the app is already active.
set -euo pipefail
: "${1:?Usage: keep-build-awake.sh command [args ...]}"

# Check the app's assertion, since the Caffeine app can be running while inactive.
if LC_ALL=C /usr/bin/pmset -g assertions | /usr/bin/grep -E \
    '^[[:space:]]*pid [0-9]+\(Caffeine\): .* PreventUserIdleDisplaySleep named:' >/dev/null; then
    exec /usr/bin/caffeinate -i "$@"
fi

exec /usr/bin/caffeinate -di "$@"

#!/usr/bin/env bash

set -euo pipefail

BAG_NAME="${1:-sentry_$(date +%Y%m%d_%H%M%S)}"

exec ros2 bag record \
    --storage mcap \
    --all \
    --exclude-regex '(^|/)(compressed[^/]*|theora[^/]*|zstd[^/]*|ffmpeg[^/]*|h264|h265)(/|$)' \
    --output "$BAG_NAME"
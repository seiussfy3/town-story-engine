#!/usr/bin/env bash
# Same as: python ezutachan/tools/make_clip.py <source dir> <clip name> [check|preview|final|fresh]
exec python "$(cd "$(dirname "$0")" && (pwd -W 2>/dev/null || pwd))/make_clip.py" "$@"

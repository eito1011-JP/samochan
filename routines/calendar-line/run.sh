#!/bin/bash
# .env を読み込んで notify.py を実行するだけのラッパー。
# 動作確認: ./run.sh --dry-run
set -euo pipefail
cd "$(dirname "$0")"

if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

exec python3 notify.py "$@"

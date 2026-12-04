#!/usr/bin/env bash
# 把 index.html 从本机上传到服务器。
# 用法：  ./deploy/deploy.sh 用户名@服务器地址 [服务器上的目录]
# 例子：  ./deploy/deploy.sh root@1.2.3.4
#         ./deploy/deploy.sh ubuntu@example.com /var/www/word-tug
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "用法: $0 用户名@服务器地址 [服务器上的目录，默认 /var/www/word-tug]" >&2
  exit 1
fi

HOST="$1"
DIR="${2:-/var/www/word-tug}"
SRC="$(cd "$(dirname "$0")/.." && pwd)/index.html"

ssh "$HOST" "mkdir -p '$DIR'"
# 先传成临时文件再改名，避免学生正好在上传中途打开到半个页面
scp "$SRC" "$HOST:$DIR/index.html.new"
ssh "$HOST" "mv '$DIR/index.html.new' '$DIR/index.html'"

echo "已上传到 $HOST:$DIR/index.html"

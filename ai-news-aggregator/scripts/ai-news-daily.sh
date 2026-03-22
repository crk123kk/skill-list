#!/bin/bash
# AI 新闻每日推送脚本
# 添加到 crontab: 0 9 * * * /path/to/ai-news-daily.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$WORKSPACE_DIR/logs"

# 创建日志目录
mkdir -p "$LOG_DIR"

echo "[$(date)] 开始执行 AI 新闻聚合..."

# 执行 Python 脚本
cd "$WORKSPACE_DIR"
python3 "$SCRIPT_DIR/ai-news-aggregator.py" 2>&1 | tee -a "$LOG_DIR/ai-news.log"

echo "[$(date)] AI 新闻聚合完成"

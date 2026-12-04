#!/usr/bin/env bash
# 每日实测 + 重建站点 + 推送到 GitHub（US cron 调用，用仓库级 token）
set -euo pipefail
DIR="/home/ubuntu/free-api-hub"
cd "$DIR"

# 1. 跑实测引擎 + 新资源发现 + 生成站点
python3 scripts/probe.py
python3 scripts/discover.py
python3 scripts/build_site.py

# 1.2 生成中文日报 + changes.json（唯一调度点：2026-12-03 起由本脚本接管，
#     原 Hermes cron 09:00 free_api_daily.sh 不再调用 daily_digest.py 以免双跑）。
#     写入面与 probe.py 不重叠：本步只写 reports/、changes.json、snapshots/(gitignored)。
#     失败不阻塞主流程，避免日报问题挡住实测推送。
python3 daily_digest.py || echo "daily_digest 失败，不阻塞主流程"

# 1.5 构建视频选题库（汇总 HF/GitHub 监控产出 + 本站发现）
python3 scripts/build_topic_bank.py || echo "选题库构建失败，不阻塞主流程"

# 1.6 多内存档硬件适配重算（hwfit 口径：真实权重字节 + base config 实算 KV）
#     只刷新判定列，不动模型类型/评分；HF 限流时会跳过（失败不阻塞）。
python3 scripts/backfill_hwfit.py --only-missing || echo "hwfit 回填失败，不阻塞主流程"

# 2. 同步 site -> docs（Pages 从 /docs 发布）
mkdir -p docs
cp site/index.html site/data.json docs/

# 3. 提交推送（credential helper 用 .git/.freehub-cred）
export GIT_TERMINAL_PROMPT=0
git config credential.helper 'store --file=.git/.freehub-cred'
git add data site docs video/topic_bank.json video/topic_bank.md changes.json reports/
if git diff --staged --quiet; then
  echo "$(date '+%F %T') 无变化"
  exit 0
fi
git -c user.name="kings84716-a11y" -c user.email="kings84716@gmail.com" \
    commit -m "chore: 每日实测 $(date -u +%F)"
git push origin main
echo "$(date '+%F %T') 已推送"

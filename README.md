# OpenClaw Skills Collection

可复用的 OpenClaw 技能集合。

## 📦 可用技能

### 📰 AI 新闻聚合推送 (ai-news-aggregator)

自动从多源抓取 AI 行业新闻，通过 LLM 智能筛选生成专业日报，定时推送到钉钉/飞书。

**功能特性**：
- ✅ 11 个权威 AI 信息源（中英文）
- ✅ LLM 智能筛选、去重、提炼趋势
- ✅ 投研快报风格，极度简洁
- ✅ 每天早上 9 点自动推送
- ✅ 支持钉钉 + 飞书双平台

**快速开始**：
```bash
cd ai-news-aggregator
cp .env.example .env
# 编辑 .env 填入 API Key 和 Webhook
python3 scripts/ai-news-aggregator.py
```

详细文档：[ai-news-aggregator/SKILL.md](./ai-news-aggregator/SKILL.md)

---

## 🚀 使用方式

1. 克隆或下载对应技能文件夹
2. 复制到你的 OpenClaw 工作区
3. 按照技能的 README 配置环境变量
4. 设置定时任务（如需要）

---

## 🤝 贡献

欢迎提交新的技能或改进建议！

**License**: MIT

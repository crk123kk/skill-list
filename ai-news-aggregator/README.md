# AI 新闻聚合推送 - 快速开始

## 🚀 5 分钟部署

### 1️⃣ 复制配置

```bash
cd /path/to/ai-news-aggregator
cp .env.example .env
```

### 2️⃣ 填写配置

编辑 `.env` 文件，填入：

```bash
# 通义千问 API Key（必需）
DASHSCOPE_API_KEY=sk-你的 API_KEY

# 飞书或钉钉 Webhook（至少一个）
FEISHU_WEBHOOK=你的飞书 webhook
DINGTALK_WEBHOOK=你的钉钉 webhook
```

### 3️⃣ 获取 Webhook

**飞书**：
- 飞书群 → 群设置 → 添加机器人 → 自定义机器人 → 复制 Webhook

**钉钉**：
- 钉钉群 → 智能群助手 → 添加机器人 → 自定义 → 安全设置填 `AI` → 复制 Webhook

### 4️⃣ 测试运行

```bash
python3 scripts/ai-news-aggregator.py
```

看到 `success` 即成功！

### 5️⃣ 设置定时任务

```bash
crontab -e
```

添加：

```
0 9 * * * /path/to/scripts/ai-news-daily.sh >> /path/to/logs/ai-news.log 2>&1
```

---

## ✅ 完成！

每天早上 9 点，AI 日报会自动推送到你的钉钉/飞书。

---

## 📋 信息源

- MIT Technology Review、TechCrunch、OpenAI、DeepMind
- Hugging Face、Hacker News、AWS ML、Papers with Code
- 量子位、36 氪 AI、百度研究院

共 11 个权威 AI 信息源。

---

## 🔧 常见问题

**Q: 收不到推送？**
- 检查 `.env` 配置
- 查看日志：`tail -f logs/ai-news.log`
- 测试 Webhook 是否有效

**Q: LLM 调用失败？**
- 检查 API Key 是否正确
- 确认账户有额度：https://dashscope.console.aliyun.com

**Q: 修改推送时间？**
- 编辑 crontab：`crontab -e`
- 修改时间：`0 8 * * *`（8 点推送）

---

**详细文档**：[SKILL.md](./SKILL.md)

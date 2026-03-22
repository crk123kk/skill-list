---
name: ai-news-aggregator
description: AI 行业日报自动聚合推送技能。从多源 RSS 抓取 AI 新闻，LLM 智能筛选生成日报，定时推送到钉钉/飞书。
author: OpenClaw User
version: 1.0.0
metadata: {"clawdbot":{"emoji":"📰","requires":{"bins":["python3"],"env":{"DASHSCOPE_API_KEY":{"description":"通义千问 API Key","required":true},"FEISHU_WEBHOOK":{"description":"飞书机器人 Webhook","required":false},"DINGTALK_WEBHOOK":{"description":"钉钉机器人 Webhook","required":false}}}}}
---

# AI 新闻聚合推送技能

自动从多源抓取 AI 行业新闻，通过 LLM 智能筛选生成专业日报，定时推送到钉钉/飞书。

---

## 📋 功能特性

- **多源聚合**：11 个权威 AI 信息源（中英文）
- **智能筛选**：LLM 过滤噪音、合并重复、提炼趋势
- **专业格式**：投研快报风格，极度简洁
- **定时推送**：每天早上 9 点自动推送
- **双平台支持**：钉钉 + 飞书

---

## 🚀 快速部署

### 1. 复制技能文件

```bash
cp -r ~/.openclaw/workspace/skills/ai-news-aggregator ~/你的项目目录/
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# 通义千问 API Key（必需）
# 获取：https://dashscope.console.aliyun.com/apiKey
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxx

# 飞书机器人 Webhook（可选，至少配置一个）
FEISHU_WEBHOOK=https://open.feishu.cn/open-apis/bot/v2/hook/xxxx

# 钉钉机器人 Webhook（可选，至少配置一个）
DINGTALK_WEBHOOK=https://oapi.dingtalk.com/robot/send?access_token=xxxx

# SearXNG 实例（可选，默认本地）
# SEARXNG_URL=http://localhost:8080
```

### 3. 获取 Webhook 地址

**飞书**：
1. 飞书群 → 群设置 → 添加机器人
2. 选择"自定义机器人"
3. 复制 Webhook 地址

**钉钉**：
1. 钉钉群 → 智能群助手 → 添加机器人
2. 选择"自定义"机器人
3. 安全设置：自定义关键词（填 `AI` 或 `日报`）
4. 复制 Webhook 地址

### 4. 设置定时任务

```bash
# 编辑 crontab
crontab -e

# 添加每日 9 点执行
0 9 * * * /path/to/ai-news-aggregator/scripts/ai-news-daily.sh >> /path/to/logs/ai-news.log 2>&1
```

### 5. 测试运行

```bash
cd /path/to/ai-news-aggregator
source .env
python3 scripts/ai-news-aggregator.py
```

---

## 📁 文件结构

```
ai-news-aggregator/
├── SKILL.md                      # 技能文档
├── scripts/
│   ├── ai-news-aggregator.py     # 主脚本
│   └── ai-news-daily.sh          # 定时任务入口
├── .env.example                  # 配置示例
└── logs/                         # 日志目录（自动创建）
```

---

## 📰 信息源列表

| 信息源 | 类型 | 语言 |
|--------|------|------|
| MIT Technology Review | 深度分析 | 英文 |
| TechCrunch AI | 创业/融资 | 英文 |
| OpenAI Blog | 官方发布 | 英文 |
| Google DeepMind | 研究进展 | 英文 |
| Hugging Face | 开源模型 | 英文 |
| Hacker News AI | 社区讨论 | 英文 |
| AWS ML Blog | 企业实践 | 英文 |
| Papers with Code | 论文/代码 | 英文 |
| 量子位 | 行业媒体 | 中文 |
| 36 氪 AI | 创业/融资 | 中文 |
| 百度研究院 | 研究进展 | 中文 |

---

## 📬 推送格式

```
AI 日报（2026-03-22）
══════════════════════

一、重要事件（0-5 条）
1、OpenAI 发布 GPT-5 模型
详细内容（2-3 句话，包含关键信息和影响）
2、Google 收购 AI 初创公司
详细内容

二、其他动态（0-5 条）
1、某 AI 公司完成 1 亿美元融资
详细内容

三、技术/开源（0-5 条）
1、新开源模型 X 发布
详细内容

══════════════════════
```

---

## ⚙️ 配置选项

### 环境变量

| 变量名 | 必需 | 说明 |
|--------|------|------|
| `DASHSCOPE_API_KEY` | ✅ | 通义千问 API Key |
| `FEISHU_WEBHOOK` | ⚠️ | 飞书 Webhook（与钉钉至少一个） |
| `DINGTALK_WEBHOOK` | ⚠️ | 钉钉 Webhook（与飞书至少一个） |
| `SEARXNG_URL` | ❌ | SearXNG 实例地址（默认本地） |

### 定时任务时间

编辑 `crontab` 修改推送时间：

```bash
# 每天早上 8 点
0 8 * * * /path/to/scripts/ai-news-daily.sh

# 每天下午 6 点
0 18 * * * /path/to/scripts/ai-news-daily.sh

# 工作日早上 9 点
0 9 * * 1-5 /path/to/scripts/ai-news-daily.sh
```

---

## 🔧 自定义扩展

### 添加新的信息源

编辑 `scripts/ai-news-aggregator.py` 中的 `rss_feeds` 列表：

```python
rss_feeds = [
    # ... 现有信息源
    'https://新信息源地址/feed',  # 新信息源
]
```

### 调整 LLM Prompt

编辑 `scripts/ai-news-aggregator.py` 中的 `prompt` 变量，修改：
- 内容准入规则
- 输出格式
- 筛选标准

### 修改推送频率

脚本中可调整：
- `max_items`：每类新闻最大条数
- `temperature`：LLM 创造性（0.3-0.9）
- `max_tokens`：报告最大长度

---

## 🐛 故障排查

### 收不到推送

1. 检查 `.env` 文件是否存在且配置正确
2. 查看日志：`tail -f logs/ai-news.log`
3. 测试 Webhook：
   ```bash
   curl -X POST "你的 webhook 地址" \
     -H "Content-Type: application/json" \
     -d '{"msg_type":"text","content":{"text":"测试"}}'
   ```

### LLM 调用失败

1. 检查 API Key 是否有效：https://dashscope.console.aliyun.com/apiKey
2. 确认账户有可用额度
3. 检查网络连接

### RSS 抓取失败

1. 检查 RSS 地址是否可访问
2. 某些源可能临时不可用（如 Hacker News 502）
3. 不影响其他源的正常工作

---

## 📊 成本估算

**通义千问 API**（qwen-plus）：
- 每次生成约 2000 tokens
- 约 0.004 元/次
- 每月约 0.12 元（每日 1 次）

**其他成本**：
- RSS 抓取：免费
- 推送消息：免费

---

## 📝 使用示例

### 场景 1：个人 AI 资讯助手

配置飞书/钉钉单人群，每天接收 AI 日报。

### 场景 2：团队信息共享

配置团队群，自动同步 AI 行业动态。

### 场景 3：多群推送

复制脚本，配置不同的 `.env` 和 Webhook，同时推送到多个群。

---

## 🔐 安全建议

1. **不要提交 `.env` 到版本控制**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **定期更新 API Key**
   
3. **Webhook 地址保密**
   - 钉钉：可设置 IP 白名单
   - 飞书：可设置签名验证

---

## 📚 相关资源

- [通义千问 API 文档](https://help.aliyun.com/zh/dashscope/)
- [飞书机器人文档](https://open.feishu.cn/document/ukTMukTMukTM/ucTM5YjL3ETO24yNxkjN)
- [钉钉机器人文档](https://open.dingtalk.com/document/robots/custom-robot-access)
- [OpenClaw 文档](https://docs.openclaw.ai)

---

## 🤝 贡献

欢迎提交新的信息源、功能改进或 Bug 报告！

---

**最后更新**：2026-03-22  
**版本**：1.0.0

#!/usr/bin/env python3
"""
AI 新闻聚合脚本
从多源 RSS 抓取 AI 新闻，LLM 智能筛选生成日报，推送到钉钉/飞书
"""

import os
import sys
import json
from datetime import datetime
from urllib.request import urlopen, Request
from urllib.error import URLError
from urllib.parse import quote
import re

# ========== 配置加载 ==========

def load_env():
    """加载 .env 文件"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(script_dir)
    env_path = os.path.join(workspace_dir, '.env')
    
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

load_env()

# 从环境变量读取配置
SEARXNG_URL = os.environ.get('SEARXNG_URL', 'http://localhost:8080').rstrip('/')
DASHSCOPE_API_KEY = os.environ.get('DASHSCOPE_API_KEY', '')
FEISHU_WEBHOOK = os.environ.get('FEISHU_WEBHOOK', '')
DINGTALK_WEBHOOK = os.environ.get('DINGTALK_WEBHOOK', '')

# ========== RSS 抓取 ==========

def fetch_rss(url):
    """抓取单个 RSS 源"""
    items = []
    try:
        req = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urlopen(req, timeout=10) as response:
            content = response.read().decode('utf-8')
            for item in re.findall(r'<item>(.*?)</item>', content, re.DOTALL):
                title = re.search(r'<title>(.*?)</title>', item)
                link = re.search(r'<link>(.*?)</link>', item)
                desc = re.search(r'<description>(.*?)</description>', item)
                pubdate = re.search(r'<pubDate>(.*?)</pubDate>', item)
                
                if title and link:
                    items.append({
                        'title': title.group(1).strip(),
                        'url': link.group(1).strip(),
                        'content': desc.group(1).strip() if desc else '',
                        'pubDate': pubdate.group(1).strip() if pubdate else ''
                    })
    except Exception as e:
        print(f"RSS 抓取失败 {url}: {e}", file=sys.stderr)
    return items

def fetch_news():
    """抓取所有信息源"""
    rss_feeds = [
        # 英文权威源
        'https://www.technologyreview.com/topic/artificial-intelligence/feed',
        'https://techcrunch.com/category/artificial-intelligence/feed/',
        'https://openai.com/blog/rss.xml',
        'https://deepmind.google/blog/rss.xml',
        'https://huggingface.co/blog/feed.xml',
        'https://hnrss.org/newest?q=%22LLM%22%20OR%20%22GPT%22%20OR%20%22AI%20model%22',
        'https://aws.amazon.com/blogs/machine-learning/feed/',
        'https://paperswithcode.com/rss',
        'https://research.baidu.com/Blog/rss.xml',
        # 中文优质源
        'https://www.qbitai.com/feed',
        'https://36kr.com/information/AI/rss',
    ]
    
    all_news = []
    for feed_url in rss_feeds:
        print(f"抓取：{feed_url[:50]}...")
        items = fetch_rss(feed_url)
        for item in items:
            item['source'] = feed_url
            all_news.append(item)
    
    print(f"共抓取 {len(all_news)} 条新闻")
    return all_news

def deduplicate(items):
    """去重（基于标题相似度）"""
    def similarity(s1, s2):
        set1 = set(s1.lower().split())
        set2 = set(s2.lower().split())
        if not set1 or not set2:
            return 0
        return len(set1 & set2) / len(set1 | set2)
    
    unique = []
    for item in items:
        is_dup = False
        for existing in unique:
            if similarity(item.get('title', ''), existing.get('title', '')) > 0.7:
                is_dup = True
                break
        if not is_dup:
            unique.append(item)
    
    print(f"去重后 {len(unique)} 条")
    return unique

# ========== LLM 报告生成 ==========

def generate_report(news_items):
    """调用 LLM 生成专业日报"""
    if not DASHSCOPE_API_KEY:
        print("未配置 DASHSCOPE_API_KEY，使用简化版报告", file=sys.stderr)
        return generate_simple_report(news_items)
    
    # 准备新闻数据（前 30 条）
    news_text = ""
    for i, item in enumerate(news_items[:30], 1):
        news_text += f"{i}. {item.get('title', '')}\n   {item.get('content', '')[:200]}\n   来源：{item.get('source', '')}\n\n"
    
    date_str = datetime.now().strftime('%Y-%m-%d')
    
    prompt = f"""你是 AI 行业信息筛选助手，请生成高质量「AI 日报」。

【素材】（共{len(news_items)}条）
{news_text}

【内容准入规则（必须严格执行）】
仅保留真正属于 AI 行业的信息：
- AI 技术 / 模型 / Agent / 多模态
- AI 公司（OpenAI、Google、Meta 等）
- AI 产品 / 工具
- AI 融资 / 政策 / 行业事件
- 技术来源（arXiv、GitHub、官方博客）

不符合以上条件 → 直接丢弃

【严格禁止】
- 不允许分析无关内容
- 不允许"凑趋势"
- 不允许硬凑条数

【输出结构】
AI 日报（{date_str}）
══════════════════════

一、重要事件（0-5 条）
1、标题
详细内容（2-3 句话，包含关键信息和影响）
2、标题
详细内容

二、其他动态（0-5 条）
1、标题
详细内容
2、标题
详细内容

三、技术/开源（0-5 条）
1、标题
详细内容
2、标题
详细内容

══════════════════════

【如果没有有效信息】
输出：
AI 日报（{date_str}）
══════════════════════
今日无重要 AI 行业动态

【格式要求】
- 不用 # 号标题
- 不用 - 或 • 符号
- 用 1、2、3、编号
- 用中文数字分章节（一、二、三）
- 用等号线分隔

【写作要求】
- 极度简洁，像投研快报
- 中文输出，客观准确
- 宁缺毋滥，不要硬凑
- 每条必须有实质信息"""

    # 调用通义千问 API
    try:
        import ssl
        context = ssl._create_unverified_context()
        
        req = Request(
            'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation',
            data=json.dumps({
                'model': 'qwen-plus',
                'input': {'messages': [{'role': 'user', 'content': prompt}]},
                'parameters': {'max_tokens': 2000, 'temperature': 0.7}
            }).encode('utf-8'),
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {DASHSCOPE_API_KEY}'
            }
        )
        with urlopen(req, timeout=60, context=context) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('output', {}).get('text', '')
    except Exception as e:
        print(f"LLM 调用失败：{e}", file=sys.stderr)
        return generate_simple_report(news_items)

def generate_simple_report(news_items):
    """简化版报告（无 LLM 降级方案）"""
    date_str = datetime.now().strftime('%Y-%m-%d')
    lines = [f"AI 日报（{date_str}）\n"]
    lines.append("═" * 40 + "\n")
    
    items = news_items[:15]
    for i, item in enumerate(items, 1):
        title = item.get('title', '无标题')
        content = re.sub(r'<[^>]+>', '', item.get('content', '')).strip()
        if len(content) > 150:
            content = content[:150] + "..."
        lines.append(f"{i}、{title}")
        lines.append(f"{content}\n")
    
    lines.append("═" * 40)
    return "\n".join(lines)

# ========== 消息推送 ==========

def send_feishu(message):
    """发送到飞书"""
    if not FEISHU_WEBHOOK:
        print("未配置 FEISHU_WEBHOOK", file=sys.stderr)
        return False
    
    data = {
        "msg_type": "text",
        "content": {"text": message}
    }
    
    try:
        req = Request(
            FEISHU_WEBHOOK,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('code', -1) == 0
    except Exception as e:
        print(f"飞书发送失败：{e}", file=sys.stderr)
        return False

def send_dingtalk(message):
    """发送到钉钉"""
    if not DINGTALK_WEBHOOK:
        print("未配置 DINGTALK_WEBHOOK", file=sys.stderr)
        return False
    
    data = {
        "msgtype": "text",
        "text": {"content": message}
    }
    
    try:
        req = Request(
            DINGTALK_WEBHOOK,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('errcode', -1) == 0
    except Exception as e:
        print(f"钉钉发送失败：{e}", file=sys.stderr)
        return False

# ========== 主函数 ==========

def main():
    date_str = datetime.now().strftime('%Y-%m-%d')
    print(f"开始抓取 {date_str} 的 AI 新闻...")
    
    # 抓取新闻
    all_news = fetch_news()
    
    # 去重
    unique_news = deduplicate(all_news)
    
    # 生成报告
    print("生成 AI 日报...")
    report = generate_report(unique_news)
    
    # 发送
    print("发送到飞书...")
    feishu_success = send_feishu(report)
    
    print("发送到钉钉...")
    dingtalk_success = send_dingtalk(report)
    
    # 输出结果
    result = {
        'date': date_str,
        'total_items': len(unique_news),
        'feishu': 'success' if feishu_success else 'failed',
        'dingtalk': 'success' if dingtalk_success else 'failed'
    }
    print(json.dumps(result, ensure_ascii=False))
    
    return 0 if (feishu_success or dingtalk_success) else 1

if __name__ == '__main__':
    sys.exit(main())

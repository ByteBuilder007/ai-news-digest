#!/usr/bin/env python3
"""Mock API server for frontend screenshot/demo purposes."""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import random
from datetime import datetime, timedelta

ARTICLES = [
    {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "title": "OpenAI 发布 GPT-5：推理能力大幅提升，可处理百万 token 上下文",
        "url": "https://example.com/openai-gpt5",
        "summary": "OpenAI 正式发布下一代大语言模型 GPT-5...",
        "content": "OpenAI 于今日正式发布 GPT-5，这是继 GPT-4 之后的重大升级。新模型在推理能力、代码生成和数学问题解决方面均有显著提升。最引人注目的是其百万级 token 的上下文窗口，这意味着它可以一次性处理整本书或大量代码库。",
        "author": "Tech Reporter",
        "published_at": (datetime.now() - timedelta(hours=2)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440010",
        "event_id": None,
        "ai_summary": "OpenAI 发布 GPT-5，推理能力提升 40%，支持 100 万 token 上下文。对 AI 行业格局产生重大影响，预计将推动企业级 AI 应用加速落地。竞争对手包括 Google 的 Gemini Ultra 和 Anthropic 的 Claude 3。",
        "ai_summary_short": "GPT-5 发布：推理能力提升 40%，支持百万 token 上下文",
        "importance_score": "S",
        "sentiment": "bullish_tech",
        "impact_analysis": "对 AI 行业：加速大模型竞争，推动应用层创新。对科技股：利好 NVIDIA、Microsoft 等 AI 基础设施供应商。对中国：促使国产大模型加快迭代。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": True,
        "language": "zh",
        "word_count": 1200,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "TechCrunch",
        "categories": [{"name": "AI", "slug": "ai"}, {"name": "科技", "slug": "tech"}],
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440002",
        "title": "美联储维持利率不变，暗示年内可能降息三次",
        "url": "https://example.com/fed-rates",
        "summary": "美联储在最新 FOMC 会议上决定维持基准利率在 5.25%-5.50%...",
        "content": "美联储在今日结束的 FOMC 会议上宣布维持基准利率不变，符合市场预期。但鲍威尔在新闻发布会上释放了更鸽派的信号，暗示如果通胀继续降温，年内可能启动降息周期。",
        "author": "Finance Desk",
        "published_at": (datetime.now() - timedelta(hours=5)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440011",
        "event_id": None,
        "ai_summary": "美联储维持利率不变，但鲍威尔释放鸽派信号，暗示年内可能降息三次。市场反应积极，美股三大指数集体上涨，黄金突破 2300 美元。",
        "ai_summary_short": "美联储维持利率不变，暗示年内降息三次",
        "importance_score": "S",
        "sentiment": "bullish_tech",
        "impact_analysis": "对全球经济：降息预期将缓解新兴市场债务压力，刺激全球资本流动。对 AI 行业：降低融资成本利好高估值科技股。对中国：人民币升值压力增加，出口面临挑战。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": True,
        "language": "zh",
        "word_count": 980,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "Bloomberg",
        "categories": [{"name": "金融", "slug": "finance"}, {"name": "美国", "slug": "us"}],
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440003",
        "title": "台积电宣布在美国追加 250 亿美元投资，建设第三座晶圆厂",
        "url": "https://example.com/tsmc-arizona",
        "summary": "台积电今日宣布将在美国亚利桑那州追加投资...",
        "content": "台积电今日宣布将在美国亚利桑那州追加 250 亿美元投资，建设第三座先进制程晶圆厂。这一决定将使台积电在美总投资达到 650 亿美元，成为美国历史上最大的外国直接投资之一。",
        "author": "Semiconductor Analyst",
        "published_at": (datetime.now() - timedelta(hours=8)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440012",
        "event_id": None,
        "ai_summary": "台积电追加 250 亿美元在美投资，总投资达 650 亿美元。此举响应美国芯片法案，但引发台湾本土产业空洞化担忧。",
        "ai_summary_short": "台积电追加 250 亿美元在美投资建第三座晶圆厂",
        "importance_score": "A",
        "sentiment": "high_risk",
        "impact_analysis": "对芯片行业：加剧全球晶圆代工竞争，三星、Intel 面临更大压力。对中国：进一步收紧先进制程获取渠道。地缘政治风险上升。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": False,
        "language": "zh",
        "word_count": 850,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "Reuters",
        "categories": [{"name": "科技", "slug": "tech"}, {"name": "地缘政治", "slug": "geopolitics"}],
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440004",
        "title": "比特币突破 72,000 美元，机构资金持续流入 ETF",
        "url": "https://example.com/bitcoin-72k",
        "summary": "比特币价格今日突破 72,000 美元大关...",
        "content": "比特币价格今日突破 72,000 美元大关，创下历史新高。现货比特币 ETF 自推出以来已吸引超过 120 亿美元资金流入，机构投资者参与度显著提升。",
        "author": "Crypto Desk",
        "published_at": (datetime.now() - timedelta(hours=12)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440013",
        "event_id": None,
        "ai_summary": "比特币突破 72,000 美元历史新高，机构 ETF 资金流入超 120 亿美元。市场情绪极度乐观，但需警惕短期回调风险。",
        "ai_summary_short": "比特币突破 72,000 美元，机构 ETF 吸金 120 亿",
        "importance_score": "A",
        "sentiment": "bullish_tech",
        "impact_analysis": "对加密货币：推动主流 adoption，吸引更多机构配置。对金融系统：央行数字货币研发可能加速。监管风险仍存。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": False,
        "language": "zh",
        "word_count": 720,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "CoinDesk",
        "categories": [{"name": "加密货币", "slug": "crypto"}, {"name": "金融", "slug": "finance"}],
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440005",
        "title": "欧盟通过《人工智能法案》最终版本，全球最严 AI 监管落地",
        "url": "https://example.com/eu-ai-act",
        "summary": "欧盟议会今日正式通过《人工智能法案》...",
        "content": "欧盟议会今日正式通过《人工智能法案》最终版本，这是全球首部全面规范 AI 的综合性法律。法案将 AI 系统按风险等级分类监管，对高风险 AI 应用实施严格限制。",
        "author": "Policy Reporter",
        "published_at": (datetime.now() - timedelta(hours=16)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440014",
        "event_id": None,
        "ai_summary": "欧盟《人工智能法案》正式通过，按风险等级分类监管 AI。对通用大模型实施透明度要求，禁止社交评分等高风险应用。",
        "ai_summary_short": "欧盟通过全球最严 AI 监管法案",
        "importance_score": "S",
        "sentiment": "high_risk",
        "impact_analysis": "对 AI 行业：增加合规成本，但提供法律确定性。对全球：可能成为全球 AI 监管模板。对中国：出口欧盟的 AI 产品需符合新标准。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": True,
        "language": "zh",
        "word_count": 1050,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "The Guardian",
        "categories": [{"name": "AI", "slug": "ai"}, {"name": "欧洲", "slug": "europe"}],
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440006",
        "title": "NVIDIA 股价突破 900 美元，市值超越沙特阿美",
        "url": "https://example.com/nvidia-900",
        "summary": "NVIDIA 股价今日盘中突破 900 美元...",
        "content": "NVIDIA 股价今日盘中突破 900 美元，市值达到 2.2 万亿美元，超越沙特阿美成为全球市值第三大公司。AI 芯片需求持续爆发是主要驱动力。",
        "author": "Market Watch",
        "published_at": (datetime.now() - timedelta(hours=20)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440015",
        "event_id": None,
        "ai_summary": "NVIDIA 股价突破 900 美元，市值达 2.2 万亿美元。AI 训练需求激增推动数据中心业务收入翻倍，但估值争议加大。",
        "ai_summary_short": "NVIDIA 市值超沙特阿美，股价突破 900 美元",
        "importance_score": "A",
        "sentiment": "bullish_tech",
        "impact_analysis": "对芯片行业：巩固 AI 芯片垄断地位，AMD、Intel 追赶难度加大。对科技股：带动 AI 概念股集体上涨。需关注反垄断调查风险。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": False,
        "language": "zh",
        "word_count": 680,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "Financial Times",
        "categories": [{"name": "科技", "slug": "tech"}, {"name": "金融", "slug": "finance"}],
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440007",
        "title": "中国发布《算力基础设施高质量发展行动计划》",
        "url": "https://example.com/china-compute",
        "summary": "工信部等六部门联合发布算力基础设施发展计划...",
        "content": "工信部等六部门联合发布《算力基础设施高质量发展行动计划》，提出到 2025 年算力规模超过 300 EFLOPS，智能算力占比达到 35%。",
        "author": "Tech Reporter",
        "published_at": (datetime.now() - timedelta(hours=24)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440016",
        "event_id": None,
        "ai_summary": "中国发布算力基础设施计划，目标 2025 年算力超 300 EFLOPS。推动国产 AI 芯片和智算中心建设，应对国际技术竞争。",
        "ai_summary_short": "中国发布算力发展计划，目标 300 EFLOPS",
        "importance_score": "A",
        "sentiment": "neutral",
        "impact_analysis": "对中国：推动国产替代加速，利好华为昇腾等本土芯片。对全球：可能加剧算力领域地缘政治竞争。对行业：刺激智算中心投资。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": False,
        "language": "zh",
        "word_count": 920,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "财新",
        "categories": [{"name": "中国", "slug": "china"}, {"name": "AI", "slug": "ai"}],
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440008",
        "title": "SpaceX 星舰第三次轨道试飞成功，助推器首次完成回收",
        "url": "https://example.com/spacex-starship",
        "summary": "SpaceX 今日成功完成星舰第三次轨道试飞...",
        "content": "SpaceX 今日成功完成星舰第三次轨道试飞，超重型助推器首次在发射塔完成'筷子'回收。这是人类航天史上的里程碑时刻。",
        "author": "Space Correspondent",
        "published_at": (datetime.now() - timedelta(hours=28)).isoformat(),
        "image_url": None,
        "source_id": "550e8400-e29b-41d4-a716-446655440017",
        "event_id": None,
        "ai_summary": "SpaceX 星舰第三次试飞成功，助推器完成塔架回收。验证全复用火箭技术路径，为火星任务奠定基础。",
        "ai_summary_short": "SpaceX 星舰试飞成功，助推器完成塔架回收",
        "importance_score": "A",
        "sentiment": "bullish_tech",
        "impact_analysis": "对航天业：验证全复用火箭路线，降低发射成本 90% 以上。对 NASA：加速阿尔忒弥斯登月计划。商业航天竞争格局将重塑。",
        "is_processed": True,
        "is_duplicate": False,
        "is_featured": False,
        "language": "zh",
        "word_count": 780,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "source_name": "BBC",
        "categories": [{"name": "科技", "slug": "tech"}, {"name": "创业", "slug": "startup"}],
    },
]

SOURCES = [
    {"id": "550e8400-e29b-41d4-a716-446655440010", "name": "TechCrunch", "slug": "techcrunch", "type": "rss", "is_active": True, "article_count": 342},
    {"id": "550e8400-e29b-41d4-a716-446655440011", "name": "Bloomberg", "slug": "bloomberg", "type": "api", "is_active": True, "article_count": 518},
    {"id": "550e8400-e29b-41d4-a716-446655440012", "name": "Reuters", "slug": "reuters", "type": "rss", "is_active": True, "article_count": 891},
    {"id": "550e8400-e29b-41d4-a716-446655440013", "name": "CoinDesk", "slug": "coindesk", "type": "rss", "is_active": True, "article_count": 203},
    {"id": "550e8400-e29b-41d4-a716-446655440014", "name": "The Guardian", "slug": "guardian", "type": "rss", "is_active": True, "article_count": 467},
    {"id": "550e8400-e29b-41d4-a716-446655440015", "name": "Financial Times", "slug": "ft", "type": "api", "is_active": True, "article_count": 325},
    {"id": "550e8400-e29b-41d4-a716-446655440016", "name": "财新", "slug": "caixin", "type": "rss", "is_active": True, "article_count": 156},
    {"id": "550e8400-e29b-41d4-a716-446655440017", "name": "BBC", "slug": "bbc", "type": "rss", "is_active": True, "article_count": 612},
    {"id": "550e8400-e29b-41d4-a716-446655440018", "name": "Hacker News", "slug": "hackernews", "type": "api", "is_active": True, "article_count": 278},
    {"id": "550e8400-e29b-41d4-a716-446655440019", "name": "AP News", "slug": "apnews", "type": "rss", "is_active": False, "article_count": 0},
]

DIGEST = {
    "id": "550e8400-e29b-41d4-a716-446655440020",
    "date": datetime.now().strftime("%Y-%m-%d"),
    "title": "今日全球重点新闻",
    "content": "# 今日全球重点新闻\n\n## S级重点\n\n### 1. OpenAI 发布 GPT-5\nGPT-5 正式发布，推理能力提升 40%，支持百万 token 上下文。对 AI 行业格局产生重大影响。\n\n### 2. 美联储维持利率不变\n美联储暗示年内可能降息三次，市场反应积极。\n\n### 3. 欧盟通过 AI 法案\n全球最严 AI 监管落地，按风险等级分类监管。",
    "s_count": 3,
    "a_count": 5,
    "total_count": 8,
}


class MockHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        path = self.path
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        if path.startswith("/api/v1/articles"):
            rest = path[len("/api/v1/articles"):]
            if rest.startswith("/") and len(rest) > 1 and "?" not in rest:
                article_id = rest[1:]
                article = next((a for a in ARTICLES if a["id"] == article_id), None)
                if article:
                    self.wfile.write(json.dumps(article).encode())
                else:
                    self.send_response(404)
                    self.end_headers()
            else:
                limit = 50
                if "limit=" in path:
                    try:
                        limit = int(path.split("limit=")[1].split("&")[0])
                    except:
                        pass
                importance = None
                if "importance=" in path:
                    try:
                        importance = path.split("importance=")[1].split("&")[0].upper()
                    except:
                        pass
                result = ARTICLES[:limit]
                if importance:
                    result = [a for a in result if a["importance_score"] == importance]
                self.wfile.write(json.dumps(result).encode())

        elif path == "/api/v1/digests/today":
            self.wfile.write(json.dumps(DIGEST).encode())

        elif path.startswith("/api/v1/digests/"):
            self.wfile.write(json.dumps(DIGEST).encode())

        elif path == "/api/v1/sources":
            self.wfile.write(json.dumps(SOURCES).encode())

        elif path == "/health":
            self.wfile.write(json.dumps({"status": "ok"}).encode())

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(json.dumps({"detail": "Not found"}).encode())


if __name__ == "__main__":
    server = HTTPServer(("localhost", 8000), MockHandler)
    print("Mock API server running on http://localhost:8000")
    server.serve_forever()

import json
from typing import Any

from backend.ai.client import AIClient
from backend.core.logging import get_logger

logger = get_logger(__name__)


class AIPipeline:
    """Pipeline for processing news articles with AI."""

    SYSTEM_PROMPT = """You are an expert international news editor with deep knowledge of global affairs, technology, finance, and geopolitics.

Your task is to analyze news articles and produce structured output. Be concise, accurate, and insightful.

Respond in the exact JSON format requested. Do not include markdown code blocks or extra text."""

    def __init__(self, provider: str | None = None):
        self.client = AIClient(provider)

    async def process(self, text: str) -> dict[str, Any]:
        """Run full AI pipeline on article text.

        Returns dict with: summary, summary_short, score, sentiment, impact, categories
        """
        # Truncate if too long
        text = text[:8000] if len(text) > 8000 else text

        prompt = f"""Analyze the following news article and respond with a JSON object.

Article text:
{text}

Return ONLY a JSON object with these exact keys:
- "summary_short": One-sentence summary in Chinese, max 50 characters
- "summary": Detailed summary in Chinese covering: what happened, why it matters, who is affected, and possible future developments (200-300 characters)
- "score": Importance rating: "S", "A", "B", or "C" (S = world-changing, A = significant, B = notable, C = minor)
- "sentiment": One of: "bullish_tech", "bearish_market", "neutral", "high_risk"
- "impact": Brief analysis of impact on AI industry, tech stocks, global economy, and China (in Chinese, 100-150 characters)
- "categories": Array of relevant categories from: ["AI", "科技", "金融", "地缘政治", "战争", "中国", "美国", "欧洲", "能源", "加密货币", "商业", "创业"]

Example response format:
{{
  "summary_short": "OpenAI发布GPT-5，性能大幅提升",
  "summary": "OpenAI发布了新一代大语言模型GPT-5，在推理能力和多模态处理上有重大突破。这将加速AI应用落地，影响全球科技竞争格局，NVIDIA等芯片股可能受益。未来几个月预计更多厂商跟进发布竞品。",
  "score": "S",
  "sentiment": "bullish_tech",
  "impact": "利好AI行业，推动科技股上涨，加剧中美AI竞争，中国厂商需加速追赶",
  "categories": ["AI", "科技", "美国"]
}}"""

        try:
            response = await self.client.complete(
                prompt=prompt,
                system_prompt=self.SYSTEM_PROMPT,
                temperature=0.3,
                max_tokens=1500,
                json_mode=True,
            )
            return self._parse_response(response)
        except Exception as e:
            logger.error("ai_pipeline_failed", error=str(e))
            return self._fallback_result()

    def _parse_response(self, response: str) -> dict[str, Any]:
        """Parse and validate AI response."""
        try:
            # Clean up response - remove markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()

            result = json.loads(cleaned)

            # Validate required fields
            required = ["summary_short", "summary", "score", "sentiment", "impact", "categories"]
            for field in required:
                if field not in result:
                    result[field] = self._fallback_result().get(field)

            # Normalize score
            score = result.get("score", "C")
            if score not in {"S", "A", "B", "C"}:
                score = "C"
            result["score"] = score

            # Normalize sentiment
            valid_sentiments = {"bullish_tech", "bearish_market", "neutral", "high_risk"}
            if result.get("sentiment") not in valid_sentiments:
                result["sentiment"] = "neutral"

            # Ensure categories is a list
            if not isinstance(result.get("categories"), list):
                result["categories"] = []

            return result

        except json.JSONDecodeError as e:
            logger.error("json_parse_failed", response=response[:500], error=str(e))
            return self._fallback_result()

    def _fallback_result(self) -> dict[str, Any]:
        """Return fallback result when AI processing fails."""
        return {
            "summary_short": "无法生成摘要",
            "summary": "AI处理失败，无法生成摘要",
            "score": "C",
            "sentiment": "neutral",
            "impact": "暂无影响分析",
            "categories": [],
        }

import httpx

from backend.config import settings
from backend.core.logging import get_logger
from backend.notifier.base import BaseNotifier

logger = get_logger(__name__)


class TelegramNotifier(BaseNotifier):
    """Telegram Bot notification channel."""

    API_BASE = "https://api.telegram.org/bot"

    def __init__(self):
        self.token = settings.telegram_bot_token
        self.enabled = bool(self.token)

    async def send(self, title: str, content: str, chat_id: str | None = None, **kwargs) -> bool:
        """Send message via Telegram Bot API.

        Args:
            title: Message title (used as first line)
            content: Message body in Markdown
            chat_id: Target chat ID. If None, uses default admin chat.
        """
        if not self.enabled:
            logger.warning("telegram_not_configured")
            return False

        if not chat_id:
            logger.warning("no_chat_id_provided")
            return False

        text = f"**{title}**\n\n{content}"
        chunks = self.split_message(text, max_length=4000)

        async with httpx.AsyncClient(timeout=30.0) as client:
            for i, chunk in enumerate(chunks):
                try:
                    response = await client.post(
                        f"{self.API_BASE}{self.token}/sendMessage",
                        json={
                            "chat_id": chat_id,
                            "text": chunk,
                            "parse_mode": "Markdown",
                            "disable_web_page_preview": True,
                        },
                    )
                    response.raise_for_status()
                    logger.info("telegram_message_sent", chat_id=chat_id, chunk=i + 1)
                except httpx.HTTPError as e:
                    logger.error("telegram_send_failed", chat_id=chat_id, error=str(e))
                    return False

        return True

    async def set_webhook(self, url: str | None = None) -> bool:
        """Set Telegram webhook for receiving updates."""
        if not self.enabled:
            return False

        webhook_url = url or settings.telegram_webhook_url
        if not webhook_url:
            return False

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.API_BASE}{self.token}/setWebhook",
                    json={"url": webhook_url},
                )
                response.raise_for_status()
                logger.info("telegram_webhook_set", url=webhook_url)
                return True
            except httpx.HTTPError as e:
                logger.error("telegram_webhook_failed", error=str(e))
                return False

from abc import ABC, abstractmethod

from backend.core.logging import get_logger

logger = get_logger(__name__)


class BaseNotifier(ABC):
    """Base class for notification channels."""

    @abstractmethod
    async def send(self, title: str, content: str, **kwargs) -> bool:
        """Send a notification.

        Args:
            title: Notification title
            content: Notification content (Markdown)
            **kwargs: Channel-specific options

        Returns:
            True if sent successfully
        """
        pass

    def split_message(self, text: str, max_length: int = 4000) -> list[str]:
        """Split long message into chunks.

        Telegram has a 4096 character limit for messages.
        """
        if len(text) <= max_length:
            return [text]

        chunks = []
        while text:
            if len(text) <= max_length:
                chunks.append(text)
                break

            # Find last newline before max_length
            split_at = text.rfind("\n", 0, max_length)
            if split_at == -1:
                split_at = max_length

            chunks.append(text[:split_at])
            text = text[split_at:].lstrip()

        return chunks

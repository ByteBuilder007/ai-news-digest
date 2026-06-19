import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from backend.config import settings
from backend.core.logging import get_logger

logger = get_logger(__name__)


class EmailNotifier:
    """Email notification via SMTP (QQ/163/Gmail/Outlook)."""

    def __init__(self):
        self.host = settings.smtp_host
        self.port = settings.smtp_port
        self.username = settings.smtp_username
        self.password = settings.smtp_password
        self.from_email = settings.smtp_from_email or settings.smtp_username
        self.use_ssl = settings.smtp_use_ssl
        self.enabled = bool(self.username and self.password)

    async def send(
        self, title: str, content: str, to_email: str | None = None, **kwargs
    ) -> bool:
        """Send email with digest content.

        Args:
            title: Email subject
            content: Email body (Markdown or HTML)
            to_email: Recipient address. Defaults to from_email.
        """
        if not self.enabled:
            logger.warning("email_not_configured")
            return False

        recipient = to_email or self.from_email
        if not recipient:
            logger.warning("no_recipient")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = title
            msg["From"] = self.from_email
            msg["To"] = recipient

            # Plain text version
            plain = self._strip_markdown(content)
            msg.attach(MIMEText(plain, "plain", "utf-8"))

            # HTML version
            html = self._markdown_to_html(content)
            msg.attach(MIMEText(html, "html", "utf-8"))

            if self.use_ssl:
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(self.host, self.port, context=context) as server:
                    server.login(self.username, self.password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(self.host, self.port) as server:
                    server.starttls()
                    server.login(self.username, self.password)
                    server.send_message(msg)

            logger.info("email_sent", to=recipient, subject=title)
            return True

        except Exception as e:
            logger.error("email_send_failed", error=str(e))
            return False

    def _strip_markdown(self, text: str) -> str:
        """Basic Markdown to plain text conversion."""
        import re

        # Remove headers markers, bold/italic
        text = re.sub(r"^#+\s+", "", text, flags=re.MULTILINE)
        text = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"[>\-]{2,}", "", text)
        text = re.sub(r"\|", " ", text)
        return text

    def _markdown_to_html(self, text: str) -> str:
        """Convert Markdown to HTML."""
        try:
            import markdown

            return markdown.markdown(text, extensions=["tables", "fenced_code"])
        except ImportError:
            # Fallback: wrap in <pre> with basic line breaks
            text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            text = text.replace("\n", "<br>\n")
            return f'<html><body style="font-family: sans-serif;">{text}</body></html>'


def send_daily_digest_email(to_email: str | None = None) -> dict:
    """Send today's digest via email. To be called from Celery task or CLI."""
    from backend.db import get_sync_db
    from backend.models.digest import Digest
    from sqlalchemy import desc, select
    from datetime import date

    notifier = EmailNotifier()
    if not notifier.enabled:
        return {"status": "email_not_configured"}

    with get_sync_db() as db:
        result = db.execute(
            select(Digest).order_by(desc(Digest.date)).limit(1)
        )
        digest = result.scalar_one_or_none()

        if not digest:
            return {"status": "no_digest_available"}

        subject = f"新闻日报 — {digest.date.strftime('%Y年%m月%d日')}"
        import asyncio

        success = asyncio.run(notifier.send(subject, digest.content, to_email=to_email))

        return {"status": "sent" if success else "failed", "date": str(digest.date)}

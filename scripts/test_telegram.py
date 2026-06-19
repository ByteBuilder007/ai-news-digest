#!/usr/bin/env python3
"""Test Telegram Bot notification.

Usage:
    python scripts/test_telegram.py [chat_id]

If chat_id is not provided, reads from TELEGRAM_CHAT_ID env var.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


async def test_telegram(chat_id: str | None = None):
    from backend.config import settings
    from backend.notifier.telegram import TelegramNotifier

    notifier = TelegramNotifier()

    print("=" * 50)
    print(" Telegram Bot Test")
    print("=" * 50)

    if not notifier.enabled:
        print("\n  ✗ TELEGRAM_BOT_TOKEN 未配置！")
        print("  请在 .env 中添加 TELEGRAM_BOT_TOKEN=你的token")
        return

    print(f"  Bot Token: {notifier.token[:12]}...{notifier.token[-4:]}")
    print(f"  Enabled: {notifier.enabled}")

    if not chat_id:
        chat_id = getattr(settings, "telegram_chat_id", None)

    if not chat_id:
        print("\n  请提供 chat_id 作为参数，或在 .env 中设置 TELEGRAM_CHAT_ID")
        print("  获取 chat_id: 向你的 Bot 发送一条消息，然后访问：")
        print(f"  https://api.telegram.org/bot{notifier.token}/getUpdates")
        return

    print(f"  Chat ID: {chat_id}")

    # Test 1: Simple message
    print("\n[Test 1] 发送测试消息...")
    success = await notifier.send(
        title="News Digest Bot 已就绪",
        content=(
            "您的新闻摘要机器人已配置成功！\n\n"
            "接下来您将收到每日重要新闻推送。\n\n"
            "时间：" + __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")
        ),
        chat_id=chat_id,
    )
    print(f"  {'✓ 发送成功' if success else '✗ 发送失败'}")

    # Test 2: Send latest digest if available
    print("\n[Test 2] 推送最新日报...")
    try:
        from backend.db import AsyncSessionLocal
        from backend.models.digest import Digest
        from sqlalchemy import desc, select

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(Digest).order_by(desc(Digest.date)).limit(1)
            )
            digest = result.scalar_one_or_none()

            if digest:
                # Telegram MarkdownV2: need to escape special chars
                text = digest.content[:3500]  # Telegram limit 4096
                success = await notifier.send(
                    title=f"今日全球重点新闻 — {digest.date}",
                    content=text,
                    chat_id=chat_id,
                )
                print(f"  {'✓ 日报推送成功' if success else '✗ 日报推送失败'}")
            else:
                print("  暂无日报数据")
    except Exception as e:
        print(f"  获取日报失败: {e}")


if __name__ == "__main__":
    chat_id = sys.argv[1] if len(sys.argv) > 1 else None
    asyncio.run(test_telegram(chat_id))

#!/usr/bin/env python3
"""Test email notification.

Usage:
    python scripts/test_email.py [to_email]

Requires SMTP config in .env:
    SMTP_HOST=smtp.qq.com
    SMTP_PORT=465
    SMTP_USERNAME=your-email@qq.com
    SMTP_PASSWORD=your-auth-code
    SMTP_FROM_EMAIL=your-email@qq.com
    SMTP_USE_SSL=true

For QQ mail: enable SMTP at https://mail.qq.com → Settings → Account → POP3/SMTP
    Use the authorization code (not your password!) as SMTP_PASSWORD.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.notifier.email import send_daily_digest_email

to_email = sys.argv[1] if len(sys.argv) > 1 else None
result = send_daily_digest_email(to_email=to_email)
print(f"Result: {result}")

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base


class User(Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    is_superuser: Mapped[bool] = mapped_column(default=False)

    # Preferences (JSON string for flexibility)
    preferences: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    # Notification settings
    telegram_chat_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    email_notifications: Mapped[bool] = mapped_column(default=False)

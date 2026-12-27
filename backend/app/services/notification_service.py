from app.models.notification import Notification
from app.models.user import User
from app.core.database import AsyncSessionLocal
from sqlalchemy import select
import uuid
from datetime import datetime, timezone


class NotificationService:
    def __init__(self, session: AsyncSessionLocal, bot=None):
        self.session = session
        self.bot = bot

    async def create(self, user_id: uuid.UUID, title: str, body: str, type: str = "info",
                     reference_type: str | None = None, reference_id: str | None = None, send_telegram: bool = True):
        n = Notification(
            user_id=user_id, title=title, body=body, type=type,
            reference_type=reference_type, reference_id=reference_id, send_telegram=send_telegram,
        )
        self.session.add(n)
        await self.session.flush()
        await self.session.refresh(n)
        if send_telegram and self.bot:
            result = await self.session.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            if user and user.telegram_id:
                try:
                    await self.bot.send_message(user.telegram_id, f"*{title}*\n{body}", parse_mode="Markdown")
                except Exception:
                    pass
        return n

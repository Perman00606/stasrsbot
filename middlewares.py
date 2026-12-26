from aiogram import BaseMiddleware

from config import ADMIN
from database.requests import is_banned


class BanMiddleware(BaseMiddleware):
    """Banlangan foydalanuvchining xabar va tugmalari e'tiborsiz qoladi"""

    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        if user and user.id != ADMIN and await is_banned(user.id):
            return None
        return await handler(event, data)

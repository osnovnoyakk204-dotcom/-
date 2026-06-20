from typing import Callable, Dict, Any, Awaitable, Set
from aiogram import types, BaseMiddleware as V3BaseMiddleware

from src.config import ADMIN_IDS
from src.services.db_instance import db


class ACLMiddleware(V3BaseMiddleware):
    def __init__(self, allowed_roles: Set[str] | None = None):
        super().__init__()
        self.allowed_roles = allowed_roles or set()

    async def __call__(
        self,
        handler: Callable[[types.TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: types.TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user_id = None
        chat = None
        if isinstance(event, (types.Message,)):
            user_id = event.from_user.id if event.from_user else None
            chat = event.chat
        elif isinstance(event, (types.CallbackQuery,)):
            user_id = event.from_user.id if event.from_user else None
            chat = event.message.chat if event.message else None
        else:
            return await handler(event, data)

        # Admin override via env ADMIN_IDS
        if user_id in ADMIN_IDS:
            return await handler(event, data)

        role = None
        try:
            role = await db.get_user_role(user_id)
        except Exception:
            # If DB not available, deny access to protected routes
            role = None

        if not self.allowed_roles or (role and role in self.allowed_roles):
            return await handler(event, data)

        # Deny access
        try:
            if isinstance(event, types.CallbackQuery):
                await event.answer("Недостаточно прав", show_alert=True)
            elif isinstance(event, types.Message):
                await event.answer("Недостаточно прав для выполнения команды")
        except Exception:
            pass
        return None

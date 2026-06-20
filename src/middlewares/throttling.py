from aiogram import types
from aiogram.dispatcher import Dispatcher
from aiogram.utils.exceptions import Throttled

class ThrottlingMiddleware:
    def __init__(self, rate_limit: int):
        self.rate_limit = rate_limit

    async def on_pre_process_message(self, message: types.Message, data: dict):
        user_id = message.from_user.id
        if user_id in data:
            data[user_id] += 1
        else:
            data[user_id] = 1

        if data[user_id] > self.rate_limit:
            raise Throttled()

    async def on_post_process_message(self, message: types.Message, data: dict):
        user_id = message.from_user.id
        if user_id in data:
            data[user_id] -= 1
            if data[user_id] <= 0:
                del data[user_id]
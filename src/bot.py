import os
import logging
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from src.config import BOT_TOKEN, USE_WEBHOOK, WEBHOOK_URL, WEBHOOK_SECRET, PORT, DEBUG
from src.handlers import admin
from src.handlers import start as start_handler
from src.handlers import games as games_handler
from src.handlers import registration as registration_handler
from src.handlers import seller as seller_handler
from src.handlers import payments_flow as payments_handler
from src.handlers import roles_profile_browse as roles_handler
from src.handlers import chat_contacts as chat_contacts_handler
from src.services.db_instance import db

storage = MemoryStorage()
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=storage)

# подключаем роутеры
dp.include_router(start_handler.router)
dp.include_router(games_handler.router)
dp.include_router(registration_handler.router)
dp.include_router(seller_handler.router)
dp.include_router(payments_handler.router)
dp.include_router(roles_handler.router)
dp.include_router(admin.router)
dp.include_router(chat_contacts_handler.router)

WEBHOOK_PATH = "/webhook"  # Use a fixed path instead of exposing the bot token

async def main():
    logging.basicConfig(level=logging.DEBUG if DEBUG else logging.INFO)
    if USE_WEBHOOK and WEBHOOK_URL:
        app = web.Application()

        async def on_startup(_app: web.Application):
            # DB connect and set webhook
            try:
                await db.connect()
                logging.info("DB connected")
            except Exception as e:
                logging.warning(f"DB connect failed: {e}")
            try:
                url = WEBHOOK_URL.rstrip('/') + WEBHOOK_PATH
                await bot.set_webhook(url=url, secret_token=WEBHOOK_SECRET, drop_pending_updates=True)
                logging.info("Webhook set successfully")
            except Exception as e:
                logging.error(f"Failed to set webhook: {e}")

        async def on_cleanup(_app: web.Application):
            try:
                await bot.delete_webhook(drop_pending_updates=True)
            except Exception:
                pass
            try:
                await db.close()
            except Exception:
                pass
            await bot.session.close()

        # Register webhook handler at a fixed path (secret_token validates authenticity)
        SimpleRequestHandler(dispatcher=dp, bot=bot, secret_token=WEBHOOK_SECRET).register(app, path=WEBHOOK_PATH)
        setup_application(app, dp, bot=bot)
        app.on_startup.append(on_startup)
        app.on_cleanup.append(on_cleanup)
        logging.info(f"Starting webhook server on 0.0.0.0:{PORT}")
        await web._run_app(app, host="0.0.0.0", port=PORT)
    else:
        # Polling fallback
        try:
            await db.connect()
            logging.info("DB connected")
        except Exception as e:
            logging.warning(f"DB connect failed: {e}")
        try:
            await dp.start_polling(bot)
        finally:
            try:
                await db.close()
            except Exception:
                pass
            await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
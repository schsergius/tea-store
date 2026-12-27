import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from app.core.config import settings
from app.bot.dispatcher import setup_dispatcher

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("tea-bot")


async def main():
    if not settings.TELEGRAM_BOT_TOKEN:
        log.error("TELEGRAM_BOT_TOKEN не задан. Бот не запущен.")
        return
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = setup_dispatcher(bot)

    if settings.USE_WEBHOOK and settings.WEBHOOK_HOST:
        await bot.set_webhook(f"{settings.WEBHOOK_HOST}{settings.WEBHOOK_PATH}", secret_token=settings.WEBHOOK_SECRET)
        log.info("Webhook установлен")
    else:
        await bot.delete_webhook(drop_pending_updates=True)
        log.info("Запуск long-polling...")
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

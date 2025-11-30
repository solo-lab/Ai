import asyncio
from aiogram import Bot, Dispatcher
from app import handlers # Імпорт роутера з обробниками

# Токен вашого бота з BotFather
BOT_TOKEN = '8254555498:AAHswUQ0ZQP16RHXcDheFRosMdTozO0HU6U' 

async def main():
    # Ініціалізація об'єктів Бота та Диспетчера
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Підключення роутера з обробниками повідомлень
    dp.include_router(handlers.router)
    
    # Видалення старих оновлень та запуск бота
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        print("Бот запущено!")
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот зупинено.")
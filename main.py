
#main.py

import asyncio
import logging
import os

import aiohttp

from loader import bot, dp
from kino import run_kino

from database.requests import create_table
from database.backup import restore_db, backup_db, backup_loop
from middlewares import BanMiddleware
from database.run_funk import order_updater
from avtopay import run_userbot
from handlers.admin import tolovtasdiqlash, user_control, panel
from handlers.user import start, buy_stars, buy_premium, kabinet, referal, hisobtoldirish, orders, sell_stars




dp.update.outer_middleware(BanMiddleware())

dp.include_router(panel.admin_router)
dp.include_router(tolovtasdiqlash.admin_router)
dp.include_router(user_control.admin_router)

dp.include_router(start.user_router)
dp.include_router(buy_stars.user_router)
dp.include_router(buy_premium.user_router)
dp.include_router(kabinet.user_router)
dp.include_router(referal.user_router)
dp.include_router(hisobtoldirish.user_router)
dp.include_router(orders.user_router)
dp.include_router(sell_stars.user_router)




async def keep_awake():
    # Render bepul tarifi 15 daqiqa tashqi so'rov bo'lmasa servisni uxlatadi
    url = os.getenv("RENDER_EXTERNAL_URL")
    if not url:
        return
    while True:
        await asyncio.sleep(600)
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
                async with session.get(url) as response:
                    await response.read()
        except Exception as e:
            logging.warning("keep_awake: %s", e)


async def main():
    await restore_db()
    await create_table()

    asyncio.create_task(backup_loop())

    asyncio.create_task(run_userbot())
    asyncio.create_task(order_updater())
    keeper = asyncio.create_task(keep_awake())
    kino_token = os.getenv("KINO_BOT_TOKEN")
    kino = asyncio.create_task(run_kino(kino_token)) if kino_token else None

    try:
        await dp.start_polling(bot, close_bot_session=False)
    finally:
        if kino:
            kino.cancel()
            await asyncio.gather(kino, return_exceptions=True)
        # qayta deploy oldidan oxirgi zaxira
        await backup_db()
        await bot.session.close()



if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Exit')


#main.py

import asyncio
import logging
import os

import aiohttp

from loader import bot, dp

from database.requests import create_table
from database.run_funk import order_updater
from avtopay import run_userbot
from handlers.admin import tolovtasdiqlash, user_control
from handlers.user import start, buy_stars, buy_premium, kabinet, referal, hisobtoldirish, orders, sell_stars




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
    await create_table()

    asyncio.create_task(run_userbot())
    asyncio.create_task(order_updater())
    keeper = asyncio.create_task(keep_awake())

    await dp.start_polling(bot)



if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Exit')

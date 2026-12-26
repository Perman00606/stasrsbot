#helper.py


import html
import logging
import sys
import traceback
from datetime import datetime, timedelta
from loader import bot
from config import error_channel_id, channel_id

    
    
async def send_error(error: Exception):
    tb = "".join(traceback.format_exception(*sys.exc_info()))[-2500:]  # qisqartirish
    message = html.escape(str(error)[:500])
    tb = html.escape(tb)
    text = (
        f"⚠️ <b>Xatolik yuz berdi!</b>\n\n"
        f"<b>Xatolik turi:</b> <code>{type(error).__name__}</code>\n"
        f"<b>Xabar:</b> <code>{message}</code>\n\n"
        f"<b>Traceback:</b>\n<code>{tb}</code>"
    )
    try:
        await bot.send_message(error_channel_id, text)
    except Exception as e:
        logging.error("❌ Xatolikni yuborishda muammo: %s", e)
        
        


async def is_subscribed(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
        return member.status not in ("left", "kicked")
    except Exception as e:
        await send_error(e)
        return False





def get_tashkent_time():
    return (datetime.utcnow() + timedelta(hours=5)).strftime("%Y-%m-%d %H:%M")


def translate_status(status: str) -> str:
    """
    Topsmm.uz statusini o'zbek tiliga aylantiradi
    """
    status_map = {
        "Completed": "✅ Bajarildi",
        "In progress": "🔄 Jarayonda",
        "Processing": "🔄 Jarayonda",
        "Pending": "⏳ Kutilmoqda",
        "Canceled": "❌ Bekor qilindi",
        "Partial": "⚠️ Qisman bajarildi",
        "Check": "🔎 Tekshirilmoqda"
    }
    return status_map.get(status.strip(), status)
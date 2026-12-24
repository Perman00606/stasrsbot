#handlers/user/referal.py

from aiogram import Router, F
from aiogram.types import CallbackQuery

from loader import bot
from database.requests import get_user
from texts.user import msg6
from keyboards.user import referal_kb
from helper import send_error

user_router = Router()


@user_router.callback_query(F.data == "referral")
async def main_menu(callback: CallbackQuery):
    try:
        user_id = callback.from_user.id
        user = await get_user(user_id)
        ref_count = len(user['ref_ids'])
        me = await bot.get_me()
        username = me.username  # ✅ to‘g‘ri
        
        reflink = f"https://t.me/{username}?start={user_id}"
        
        await callback.message.edit_text(
            msg6.format(reflink=reflink, ref_count=ref_count),
            disable_web_page_preview=True,
            reply_markup=referal_kb(reflink)
        )
    except Exception as e:
        await send_error(e)

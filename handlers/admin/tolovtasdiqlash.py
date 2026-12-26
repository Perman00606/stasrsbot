#handlers/admin/tolovtasdiqlash.py

from aiogram import F, Router
from aiogram.types import CallbackQuery
from loader import bot
from filters import AdminFilter
from database.requests import add_payment, claim_receipt
from texts.admin import text2, text3, text4, text5
from helper import send_error

admin_router = Router()
admin_router.callback_query.filter(AdminFilter())


@admin_router.callback_query(F.data.startswith("tolov_tasdiqla:"))
async def confirm_payment(callback: CallbackQuery):
    try:
        _, user_id, amount = callback.data.split(":")
        user_id, amount = int(user_id), int(amount)

        if not await claim_receipt(callback.message.chat.id, callback.message.message_id):
            await callback.answer("Bu chek allaqachon ko'rilgan", show_alert=True)
            return

        if not await add_payment(user_id, amount * 100):
            await callback.answer("Foydalanuvchi bazada yo'q, pul qo'shilmadi", show_alert=True)
            return

        await callback.message.edit_caption(
            caption=text2.format(user_id=user_id, amount=amount),
            reply_markup=None
        )

        await bot.send_message(user_id, text5.format(amount=amount))
        await callback.answer()

    except Exception as e:
        await send_error(e)


@admin_router.callback_query(F.data.startswith("tolov_bekor:"))
async def cancel_payment(callback: CallbackQuery):
    try:
        _, user_id, amount = callback.data.split(":")
        user_id, amount = int(user_id), int(amount)

        if not await claim_receipt(callback.message.chat.id, callback.message.message_id):
            await callback.answer("Bu chek allaqachon ko'rilgan", show_alert=True)
            return

        await callback.message.edit_caption(
            caption=text3.format(user_id=user_id, amount=amount),
            reply_markup=None
        )

        await bot.send_message(user_id, text4.format(amount=amount))
        await callback.answer()

    except Exception as e:
        await send_error(e)
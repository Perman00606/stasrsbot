#handlers/user/kabinet.py

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from database.requests import get_user
from texts.user import msg5
from keyboards.user import hisob_toldirish2_kb
from helper import send_error

user_router = Router()


@user_router.callback_query(F.data == "cabinet")
async def main_menu(callback: CallbackQuery):
    try:
        user_id = callback.from_user.id
        user = await get_user(user_id, orders_count=True, deposit=True)
        
        balance = user['balance'] / 100
        orders_count = user["orders_count"]
        deposit = user["payments_sum"] / 100
        stars_count = user['stars_count']
            
        await callback.message.edit_text(
            msg5.format(
                user_id=user_id,
                balance=balance,
                orders_count=orders_count,
                deposit=deposit,
                stars_count=stars_count
            ),
            reply_markup=hisob_toldirish2_kb()
        )
    except Exception as e:
        await send_error(e)
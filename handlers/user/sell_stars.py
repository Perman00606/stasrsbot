from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from api_requests import send_order
from texts.user import msg4
from keyboards.user import premiums_kb

user_router = Router()


@user_router.callback_query(F.data == "sell_stars")
async def sell_stars_def(callback: CallbackQuery):
    await callback.answer("Yaqinda qoshiladi", show_alert=True)

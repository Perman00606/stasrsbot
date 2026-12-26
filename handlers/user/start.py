#handlers/user/start.py

import html

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, CommandObject

from database.requests import add_user
from texts.user import msg1, msg2
from keyboards.user import main_menu_kb, subscribe_kb
from helper import is_subscribed, send_error

user_router = Router()

@user_router.message(CommandStart())
async def start(message: Message, command: CommandObject):
    try:
        user_id = message.from_user.id
        ref_id = command.args
        
        try:
            ref_id = int(ref_id)
        except Exception:
            ref_id = None
        
        await add_user(user_id, ref_id)
        
        subs = await is_subscribed(user_id)
        if subs:
            await message.answer(
                msg1.format(fullname=html.escape(message.from_user.full_name)),
                reply_markup=main_menu_kb()
            )
        else:
            await message.answer(msg2, reply_markup=subscribe_kb())

    except Exception as e:
        await send_error(e)


@user_router.callback_query(F.data == "main_menu")
async def main_menu(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            msg1.format(fullname=html.escape(callback.from_user.first_name)),
            reply_markup=main_menu_kb()
        )
    except Exception as e:
        await send_error(e)


@user_router.callback_query(F.data == "subscribed")
async def subscribeddef(callback: CallbackQuery):
    try:
        subs = await is_subscribed(callback.from_user.id)
        if subs:
            await callback.message.edit_text(
                msg1.format(fullname=html.escape(callback.from_user.first_name)),
                reply_markup=main_menu_kb()
            )
        else:
            await callback.answer("Kanalga azo bolmagansiz", show_alert=True)
    except Exception as e:
        await send_error(e)
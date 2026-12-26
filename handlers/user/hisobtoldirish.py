#handlers/user/hisobtoldirish.py


from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from texts.user import msg14, msg15, msg16, msg17, msg18, msg19, msg22
from texts.admin import text1
from keyboards.user import pay_methods_kb, tolov_qildim, back_kb, hisob_toldirish_kb, copy_text_kb
from keyboards.admin import tolov_tasdiqla

from loader import bot
from config import pay_methods, FIO, KARTA, VISA, min_pay, max_pay, payments_channel_id, waiting_payments
from helper import send_error

import time, random

user_router = Router()


class PayState(StatesGroup):
    amount = State()
    check = State()


@user_router.callback_query(F.data == "hisobtoldirish")
async def hisob_toldirish(callback: CallbackQuery, state: FSMContext):
    try:
        await state.clear()
        await callback.message.edit_text(msg14, reply_markup=hisob_toldirish_kb())
    except Exception as e:
        await send_error(e)


@user_router.callback_query(F.data == "admin_orqali_tolov")
async def hisob_toldirish4(callback: CallbackQuery, state: FSMContext):
    try:
        await state.clear()
        await callback.message.edit_text(msg15, reply_markup=pay_methods_kb())
    except Exception as e:
        await send_error(e)


@user_router.callback_query(F.data.startswith("pay_method:"))
async def pay_method(callback: CallbackQuery, state: FSMContext):
    try:
        await state.clear()
        method = callback.data.split(":")[1]
        await state.update_data(pay_method=method)
        await callback.message.edit_text(
            msg16.format(karta=KARTA, visa=VISA, FIO=FIO, min_pay=min_pay, max_pay=max_pay),
            reply_markup=tolov_qildim()
        )
        await callback.answer()
    except Exception as e:
        await send_error(e)


@user_router.callback_query(F.data == "tolov_qildim")
async def confirm_payment(callback: CallbackQuery, state: FSMContext):
    try:
        await callback.message.edit_text(msg17.format(min_pay=min_pay, max_pay=max_pay), reply_markup=back_kb())
        await state.set_state(PayState.amount)
        await callback.answer()
    except Exception as e:
        await send_error(e)


@user_router.message(PayState.amount, F.text)
async def amount_handler(message: Message, state: FSMContext):
    try:
        amount = int(message.text)
    except Exception as e:
        await send_error(e)
        await message.answer(msg17.format(min_pay=min_pay, max_pay=max_pay))
        return

    try:
        if amount < min_pay or amount > max_pay:
            await message.answer(msg17.format(min_pay=min_pay, max_pay=max_pay))
            return

        await state.update_data(amount=amount)
        await message.answer(msg18)
        await state.set_state(PayState.check)

    except Exception as e:
        await send_error(e)


@user_router.message(PayState.check, F.photo)
async def check_handler(message: Message, state: FSMContext):
    try:
        data = await state.get_data()
        method = data.get("pay_method")
        amount = data.get("amount")

        await message.answer(msg19)

        await bot.send_photo(
            payments_channel_id,
            message.photo[-1].file_id,
            caption=text1.format(
                user_id=message.from_user.id,
                amount=amount,
                pay_method=pay_methods[method]
            ),
            reply_markup=tolov_tasdiqla(message.from_user.id, amount)
        )

        await state.clear()

    except Exception as e:
        await send_error(e)


class AvtoPayState(StatesGroup):
    amount = State()


@user_router.callback_query(F.data == "avtotolov")
async def avtotolov_handler(callback: CallbackQuery, state: FSMContext):
    try:
        await callback.message.edit_text(
            msg17.format(min_pay=min_pay, max_pay=max_pay),
            reply_markup=back_kb()
        )
        await state.set_state(AvtoPayState.amount)
    except Exception as e:
        await send_error(e)


@user_router.message(AvtoPayState.amount, F.text)
async def avto_amount_handler(message: Message, state: FSMContext):
    try:
        amount_net = int(message.text) * 100
    except Exception as e:
        await send_error(e)
        await message.answer(msg17.format(min_pay=min_pay, max_pay=max_pay))
        return

    try:
        if amount_net < min_pay * 100 or amount_net > max_pay * 100:
            await message.answer(msg17.format(min_pay=min_pay, max_pay=max_pay))
            return

        komissiya = 0
        amount_gross = amount_net

        n = 50
        for _ in range(n):
            if amount_gross not in waiting_payments:
                break

            komissiya = random.randint(1, n) * 100
            amount_gross = amount_net + komissiya

        if amount_gross in waiting_payments:
            await message.answer("⏳ Hozir navbat band. 5 daqiqadan keyin urinib ko'ring.")
            return

        created_time = time.time()
        key = amount_gross

        waiting_payments[key] = {
            "user_id": message.from_user.id,
            "amount_net": amount_net,
            "created_time": created_time
        }

        if komissiya:
            komissiya_text = f"<b>➕ Qo‘shimcha summa:</b> {int(komissiya/100)} so‘m (to‘lovni tasdiqlash uchun)"
        else:
            komissiya_text = ""

        await message.answer(
            msg22.format(
                karta=KARTA,
                FIO=FIO,
                amount=int(amount_gross / 100),
                komissiya=komissiya_text,
            ),
            reply_markup=copy_text_kb(KARTA, int(amount_gross / 100))
        )

        await state.clear()

    except Exception as e:
        await send_error(e)
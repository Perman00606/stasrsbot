# aiogram
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# loyiha ichidan
from filters import AdminFilter
from database.requests import get_user, add_balance, sub_balance, toggle_ban
from keyboards.admin import user_control_kb
from texts.admin import text7
from helper import send_error




# ========================
# STATES
# ========================
class UserControlState(StatesGroup):
    user_id = State()

class UserEditBalanseState(StatesGroup):
    add_amount = State()
    sub_amount = State()


# ========================
# ROUTER
# ========================
admin_router = Router()
admin_router.message.filter(AdminFilter())
admin_router.callback_query.filter(AdminFilter())


@admin_router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Bekor qilindi. /admin")


@admin_router.callback_query(F.data.startswith("edit_user_ban:"))
async def edit_user_ban(callback: CallbackQuery):
    try:
        user_id = int(callback.data.split(":")[1])
        banned = await toggle_ban(user_id)
        await callback.message.edit_reply_markup(reply_markup=await user_control_kb(user_id))
        await callback.answer("🔔 Banlandi" if banned else "🔕 Bandan chiqarildi")
    except Exception as e:
        await send_error(e)


@admin_router.message(F.text == "🧑‍💻 Foydalanuvchini boshqarish", AdminFilter())
async def admin_user_control(message: Message, state: FSMContext):
    try:
        await state.clear()
        await message.answer("<b>🆔 Foydalanuvchining ID raqamini yuboring:</b>")
        await state.set_state(UserControlState.user_id)
    except Exception as e:
        await send_error(e)


@admin_router.message(UserControlState.user_id)
async def user_control(message: Message, state: FSMContext):
    try:
        try:
            user_id = int(message.text)
        except ValueError:
            await message.answer("❌ Foydalanuvchi ID raqamini raqamda kiriting!")
            return

        user = await get_user(user_id, orders_count=True, deposit=True)
        if not user:
            await message.answer("❌ Bunday foydalanuvchi topilmadi!")
            return

        # ============================
        balance = user['balance'] / 100
        orders_count = user["orders_count"]
        deposit = user["payments_sum"] / 100
        stars_count = user['stars_count']
        ref_count = len(user["ref_ids"])
        # ============================

        kb = await user_control_kb(user_id)

        await message.answer(text7.format(
            user_id=user_id,
            balance=balance,
            orders_count=orders_count,
            stars_count=stars_count,
            ref_count=ref_count,
            deposit=deposit
        ), reply_markup=kb)

        await state.clear()

    except Exception as e:
        await send_error(e)


@admin_router.callback_query(F.data.startswith("add_user_balance:"))
async def add_user_balance(callback: CallbackQuery, state: FSMContext):
    try:
        await state.clear()

        user_id = int(callback.data.split(":")[1])

        await callback.message.edit_text("<b>💰 Qo'shmoqchi bo'lgan summani kiriting:</b>")

        await state.update_data(user_id=user_id)
        await state.set_state(UserEditBalanseState.add_amount)

        await callback.answer()

    except Exception as e:
        await send_error(e)


@admin_router.message(UserEditBalanseState.add_amount)
async def add_user_balance_amount(message: Message, state: FSMContext):
    try:
        try:
            amount = int(message.text)
        except ValueError:
            await message.answer("❌ Summani raqamda kiriting!")
            return

        if amount <= 0:
            await message.answer("❌ Summa 0 dan katta bo'lsin!")
            return

        data = await state.get_data()
        user_id = data.get("user_id")

        await add_balance(user_id, amount * 100)

        await message.answer(f"✅ {amount} so'm foydalanuvchiga qo'shildi!")
        await state.clear()

    except Exception as e:
        await send_error(e)


@admin_router.callback_query(F.data.startswith("sub_user_balance:"))
async def sub_user_balance(callback: CallbackQuery, state: FSMContext):
    try:
        await state.clear()

        user_id = int(callback.data.split(":")[1])

        await callback.message.edit_text("<b>💰 Ayirmoqchi bo'lgan summani kiriting:</b>")

        await state.update_data(user_id=user_id)
        await state.set_state(UserEditBalanseState.sub_amount)

        await callback.answer()

    except Exception as e:
        await send_error(e)


@admin_router.message(UserEditBalanseState.sub_amount)
async def sub_user_balance_amount(message: Message, state: FSMContext):
    try:
        try:
            amount = int(message.text)
        except ValueError:
            await message.answer("❌ Summani raqamda kiriting!")
            return

        if amount <= 0:
            await message.answer("❌ Summa 0 dan katta bo'lsin!")
            return

        data = await state.get_data()
        user_id = data.get("user_id")

        if await sub_balance(user_id, amount * 100):
            await message.answer(f"✅ {amount} so'm foydalanuvchidan ayirildi!")
        else:
            await message.answer("❌ Balans yetarli emas, hech narsa ayirilmadi.")
        await state.clear()

    except Exception as e:
        await send_error(e)
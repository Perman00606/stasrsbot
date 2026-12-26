#handlers/user/buy_stars.py


from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from api_requests import send_order
from texts.user import msg3, msg7, msg8, msg10, msg11, msg12, msg13, msg25

from keyboards.user import stars_kb, star_kb, star_buy_confirm_kb, back_kb2
from database.requests import get_user, sub_balance, add_balance, add_order, set_status
from config import star_rate, min_star, max_star, ADMIN
from loader import bot
from avtopay import check_username
from helper import send_error

user_router = Router()


class Star(StatesGroup):
    star = State()
    username = State()
    confirm = State()


@user_router.callback_query(F.data == "buy_stars")
async def buy_stars_def(callback: CallbackQuery):
    try:
        await callback.message.edit_text(msg3, reply_markup=stars_kb())
    except Exception as e:
        await send_error(e)


@user_router.callback_query(F.data.startswith("stars:"))
async def buy_stars_def2(callback: CallbackQuery, state: FSMContext):
    try:
        star = int(callback.data.split(":")[1])
        if star < min_star or star > max_star:
            return
        price = f"{star_rate * star:_}".replace("_", " ")
        await callback.message.edit_text(msg7.format(star=star, price=price), reply_markup=star_kb())
        await state.update_data(star=star)
        await state.set_state(Star.username)
    except Exception as e:
        await send_error(e)


@user_router.callback_query(F.data == "other_stars_amount")
async def buy_stars_def3(callback: CallbackQuery, state: FSMContext):
    try:
        await callback.message.edit_text(msg10.format(min_star=min_star, max_star=max_star), reply_markup=star_kb(back=True))
        await state.set_state(Star.star)
    except Exception as e:
        await send_error(e)


@user_router.message(Star.star, F.text)
async def buy_stars_def4(message: Message, state: FSMContext):
    try:
        star = message.text
        try:
            star = int(star)
        except ValueError:
            await message.answer("Iltimos, faqat raqam kiriting!")
            return

        if star < min_star or star > max_star:
            await message.answer(msg11.format(min_star=min_star, max_star=max_star))
            return

        price = f"{star_rate * star:_}".replace("_", " ")
        await message.answer(msg7.format(star=star, price=price), reply_markup=star_kb())
        await state.update_data(star=star)
        await state.set_state(Star.username)

    except Exception as e:
        await send_error(e)


@user_router.message(Star.username, F.text)
async def buy_stars_def5(message: Message, state: FSMContext):
    try:
        username = message.text
        username = username.lstrip("@")
        data = await state.get_data()
        star = data.get('star')
        
        result, entity = await check_username(username)
        if not result:
            await message.answer(msg25, reply_markup=back_kb2(star))
            return
            
        
        price = f"{star_rate * star:_}".replace("_", " ")
        await state.update_data(username=username)
        await message.answer(
            msg8.format(star=star, price=price, username='@'+username),
            reply_markup=star_buy_confirm_kb(star)
        )
        await state.set_state(Star.confirm)
    except Exception as e:
        await send_error(e)


@user_router.callback_query(Star.username, F.data == "buystarme")
async def buy_stars_def6(callback: CallbackQuery, state: FSMContext):
    try:
        username = callback.from_user.username
        if not username:
            await callback.answer("🚫 Username yo'q. Qo'shib davom eting!", show_alert=True)
            return

        data = await state.get_data()
        star = data.get('star')
        price = f"{star_rate * star:_}".replace("_", " ")
        await state.update_data(username=username, star=star)

        await callback.message.edit_text(
            msg8.format(star=star, price=price, username='@'+username),
            reply_markup=star_buy_confirm_kb(star)
        )
        await state.set_state(Star.confirm)

    except Exception as e:
        await send_error(e)


@user_router.callback_query(Star.confirm, F.data == "confirmbuystar")
async def buy_stars_def7(callback: CallbackQuery, state: FSMContext):
    try:
        data = await state.get_data()
        star = data.get('star')
        price = star * star_rate
        username = data.get('username')
        user_id = callback.from_user.id
        # ikki marta bosilganda ikkinchi buyurtma ketmasin
        await state.set_state(None)

        user = await get_user(user_id)
        balance = user['balance'] / 100

        if balance < price:
            price_text = f"{star_rate * star:_}".replace("_", " ")
            await callback.answer(msg12.format(price=price_text, balance=balance), show_alert=True)
            return

        if not await sub_balance(user_id, price * 100):
            await callback.answer("Balans yetarli emas", show_alert=True)
            return

        result = await send_order(467, username, star)

        if "order" in result:
            smm_order_id = result["order"]
            order_id = await add_order(
                user_id,
                product='buy_star',
                order_id=smm_order_id,
                link=username,
                quantity=star,
                price=price * 100
            )

            await callback.message.edit_text(msg13.format(order_id=order_id))
            await state.clear()
        elif result.get("uncertain"):
            # buyurtma ketgan bo'lishi mumkin: pulni qaytarmasdan admin tekshiradi
            order_id = await add_order(
                user_id, product='buy_star', order_id=None,
                link=username, quantity=star, price=price * 100
            )
            await set_status(order_id, "Check")
            await callback.message.edit_text(
                f"⏳ Buyurtma #{order_id} tekshirilmoqda. Admin tez orada javob beradi."
            )
            await state.clear()
            await bot.send_message(
                ADMIN,
                f"⚠️ Buyurtma #{order_id}: API javobi noaniq. Admin panel → Tekshiruvdagilar."
            )
        else:
            await add_balance(user_id, price * 100)
            await callback.answer("Xatolik yuz berdi", show_alert=True)
            return

    except Exception as e:
        await send_error(e)

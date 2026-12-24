#handlers/user/orders.py

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.requests import get_user
from helper import translate_status, send_error
from keyboards.user import back_kb

user_router = Router()

PRODUCT_NAMES = {
    "buy_star": "⭐ Stars",
    "buy_premium": "💎 Premium",
}


@user_router.callback_query(F.data == "orders")
async def orders_def(callback: CallbackQuery):
    try:
        user = await get_user(callback.from_user.id)
        orders = user.get("orders", [])[-4:]

        if not orders:
            await callback.message.edit_text("❌ Sizda hali buyurtmalar mavjud emas.")
            await callback.answer()
            return

        text = "📋 <b>Buyurtmalaringiz</b>\n"

        for order in reversed(orders):
            product = PRODUCT_NAMES.get(order["product"], order["product"])
            status = translate_status(order["status"])
            price = order["price"] / 100

            text += f"\n━━━━━━━━━━━━━━━━━━━━━━━━\n🆔 <b>Buyurtma ID:</b> #{order['id']}\n<b>📦 Xizmat:</b> {product}\n<b>🛒 Miqdor:</b> {order['quantity']} ta\n<b>👤 Manzil:</b> {'@'+order['link']}\n<b>💵 Narx:</b> {price:,.0f} UZS\n<b>📅 Sana:</b> {order['created_at']}\n<b>✅ Holat:</b> {status}"

        await callback.message.edit_text(
            text,
            reply_markup=back_kb(),
            disable_web_page_preview=True
        )
        await callback.answer()

    except Exception as e:
        await send_error(e)

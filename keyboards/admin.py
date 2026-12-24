#keyboards/admin.py


from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.requests import get_user

def tolov_tasdiqla(user_id: int, amount: int):
   builder = InlineKeyboardBuilder()
   builder.row(InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"tolov_tasdiqla:{user_id}:{amount}"),
              InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"tolov_bekor:{user_id}:{amount}"))
   return builder.as_markup()


async def user_control_kb(user_id: int):
     builder = InlineKeyboardBuilder()
     user = await get_user(user_id)
     if user["banned"]:
          btn_msg = "🔕 Bandan chiqarish"
     else:
          btn_msg = "🔔 Banlash"
     builder.add(InlineKeyboardButton(text=btn_msg, callback_data=f"edit_user_ban:{user_id}"))
     builder.add(InlineKeyboardButton(text="➕ Pul qo'shish", callback_data=f"add_user_balance:{user_id}"))
     builder.add(InlineKeyboardButton(text="➖ Pul ayirish", callback_data=f"sub_user_balance:{user_id}"))
     builder.adjust(1, 2)
     return builder.as_markup()
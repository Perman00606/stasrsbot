#keyboards/user.py

from aiogram.types import InlineKeyboardButton, CopyTextButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


from config import channel_username, star_rate, stars, premiums, pay_methods, ADMIN_USERNAME


def main_menu_kb():
    builder = InlineKeyboardBuilder()

    # 1️⃣ Eng muhim xizmatlar (TOP)
    builder.row(
        InlineKeyboardButton(text="⭐ Stars olish", callback_data="buy_stars"),
        InlineKeyboardButton(text="💎 Premium olish", callback_data="buy_premium")
    )

    # 2️⃣ Qo‘shimcha xizmat
    builder.row(
        InlineKeyboardButton(text="💰 Stars sotish", callback_data="sell_stars")
    )

    # 3️⃣ Monetization trigger (yonma-yon)
    builder.row(
        InlineKeyboardButton(text="📱 Kabinet", callback_data="cabinet"),
        InlineKeyboardButton(text="💰 Hisob toʻldirish", callback_data="hisobtoldirish")
    )

    # 4️⃣ Growth (referral)
    builder.row(
        InlineKeyboardButton(text="🔍 Buyurtmalarim", callback_data="orders"),
        InlineKeyboardButton(text="🗣 Referal", callback_data="referral")
    )

    return builder.as_markup()

def subscribe_kb():
      builder = InlineKeyboardBuilder()
      builder.add(InlineKeyboardButton(text="➕️ Obuna bo'lish", url=f"https://t.me/{channel_username}"))
      builder.add(InlineKeyboardButton(text="✅ Tekshirish", callback_data="subscribed"))
      builder.adjust(1)
      return builder.as_markup()
      
def stars_kb():
      builder = InlineKeyboardBuilder()
      for star in stars:
          price = f"{star_rate * star:_}".replace("_", " ")
          builder.add(InlineKeyboardButton(text=f"⭐ {star} - {price} UZS", callback_data=f"stars:{star}"))
      builder.adjust(2)
      builder.row(InlineKeyboardButton(text="✍ Boshqa miqdorda olish", callback_data="other_stars_amount"))
      builder.row(InlineKeyboardButton(text="⏪ Orqaga", callback_data="main_menu"))
      return builder.as_markup()
      

def premiums_kb():
    builder = InlineKeyboardBuilder()
    
    for month, (code, price) in premiums.items():
        builder.add(
            InlineKeyboardButton(
                text=f"{month} oy - {price} UZS",
                callback_data=f"premium:{month}"
            )
        )
    
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="⏪ Orqaga", callback_data="main_menu"))
    
    return builder.as_markup()



      
      
def back_kb():
      builder = InlineKeyboardBuilder()
      builder.add(InlineKeyboardButton(text="⏪ Orqaga", callback_data="main_menu"))
      return builder.as_markup()
  
      
def back_kb2(star):
      builder = InlineKeyboardBuilder()
      builder.add(InlineKeyboardButton(text="⏪ Orqaga", callback_data=f"stars:{star}"))
      return builder.as_markup()
  
def referal_kb(reflink):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="↗️ Havolani ulashish", url=f"https://t.me/share/url?url={reflink}"))
    builder.add(InlineKeyboardButton(text="⏪ Orqaga", callback_data="main_menu"))
    builder.adjust(1)
    return builder.as_markup()
      
def star_kb(back=False):
      builder = InlineKeyboardBuilder()
      if back is not True:
          builder.add(InlineKeyboardButton(text="👤 O`zimga olish", callback_data=f"buystarme"))
      builder.add(InlineKeyboardButton(text="⏪ Orqaga", callback_data="buy_stars"))
      builder.adjust(1)
      return builder.as_markup()
  
def star_buy_confirm_kb(star):
      builder = InlineKeyboardBuilder()
      builder.add(InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirmbuystar"))
      builder.add(InlineKeyboardButton(text="⏪ Orqaga", callback_data=f"stars:{star}"))
      builder.adjust(1)
      return builder.as_markup()
      
def hisob_toldirish_kb():
      builder = InlineKeyboardBuilder()
      builder.add(InlineKeyboardButton(text="⚡ Avto to'lov (Tezkor)", callback_data="avtotolov"))
      builder.add(InlineKeyboardButton(text="💳 Karta (Admin tasdiqlaydi)", callback_data="admin_orqali_tolov"))
      builder.add(InlineKeyboardButton(text="👤 Admin bilan bog'lanish", url=f"https://t.me/{ADMIN_USERNAME}"))
      builder.add(InlineKeyboardButton(text="⏪ Orqaga", callback_data="main_menu"))
      builder.adjust(1)
      return builder.as_markup()

def hisob_toldirish2_kb():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="💰Hisob toʻldirish", callback_data="hisobtoldirish"))
    builder.add(InlineKeyboardButton(text="⏪ Orqaga", callback_data="main_menu"))
    builder.adjust(1)
    return builder.as_markup()
      
def pay_methods_kb():
     builder = InlineKeyboardBuilder()
     for key, value in pay_methods.items():
          builder.add(InlineKeyboardButton(text=value, callback_data=f"pay_method:{key}"))
     builder.row(InlineKeyboardButton(text="⏪ Orqaga", callback_data="hisobtoldirish"))    
     builder.adjust(2)
     return builder.as_markup()


def tolov_qildim():
     builder = InlineKeyboardBuilder()
     builder.add(InlineKeyboardButton(text="✅To'lov qildim", callback_data="tolov_qildim"))
     builder.adjust(1)
     return builder.as_markup()
     
def copy_text_kb(karta, amount):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="💳 " + karta, copy_text=CopyTextButton(text=str(karta))))
    builder.add(InlineKeyboardButton(text="💰 " + str(amount), copy_text=CopyTextButton(text=str(amount))))
    builder.adjust(1)
    return builder.as_markup()
     

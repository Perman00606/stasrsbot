#texts/user.py

msg1 = """<b>👋 Assalomu alaykum,{fullname}!

🚀 Telegram Stars & Premium xarid qilish botiga xush kelibsiz.

👇 Quyidagi menyudan kerakli bo‘limni tanlang:</b>"""


msg2 = """<b>❌ Kechirasiz, botimizdan foydalanish uchun ushbu kanallarga obuna bo'lishingiz kerak.</b>"""


msg3 = """<b>⭐️ Telegram Stars sotib olish

✅ Sotib olmoqchi bo'lgan stars miqdorini tanlang 👇</b>"""


msg4 = """<b>💎 Telegram Premium sotib olish

✅ Sotib olmoqchi bo'lgan premium muddatni tanlang 👇</b>"""

msg5 = """<b>📱 Shaxsiy kabinet

🆔 User ID: <code>{user_id}</code>
💰 Balans: {balance} UZS
🛒 Buyurtmalar soni: {orders_count} ta
⭐ Sotib olingan Stars: {stars_count} ta
💰 Kiritilgan summa: {deposit} UZS
</b>
<i>ℹ️ Balansingiz orqali Stars va Premium xizmatlarini xarid qilishingiz mumkin.</i>"""


msg6 = """<b>🗣 Referal tizimi

Do‘stlaringizni taklif qiling va daromad oling 💸

🔹 Agar referalingiz Stars sotib olsa — sizga 2.5% bonus beriladi
🔹 Agar Premium sotib qilsa — 5% bonus beriladi

🔗 Sizning referal havolangiz:
{reflink}

👥 Jami referallaringiz: {ref_count} ta</b>"""



msg7 = """<b>🛒 Buyurtma haqida ma’lumot

⭐ Miqdor: {star} ta
💰 Narx: {price} UZS

👤 Stars kimga olinadi?
Quyida profil username ni kiriting</b>
(<i>masalan:</i> <code>@username</code>)"""

msg8 = """<b>🛒 Buyurtma haqida ma’lumot

⭐ Miqdor: {star} ta
💰 Narx: {price} UZS
👤 Qabul qiluvchi: {username}</b>"""


msg9 = """<b>🆕 Stars xaridi amalga oshirildi

👤 Buyurtmachi: {name}
⭐ Miqdor: {star} ta
💰 Narx: {price} UZS
⏰ Sana: {sana} 

🆔 Buyurtma ID: <code>#{order_id}</code></b>

{refga_bonus}
"""

msg10 = """<b>⭐️ Sotib olmoqchi bo‘lgan Stars miqdorini kiriting:

▫️ Minimal: {min_star} ⭐️
▫️ Maksimal: {max_star} ⭐️

✏️ Miqdor kiriting:</b>"""

msg11 = """<b>❌ Stars miqdori noto‘g‘ri kiritildi!

▫️ Minimal: {min_star} ⭐️
▫️ Maksimal: {max_star} ⭐️

✏️ Iltimos, miqdorni qayta kiriting:</b>"""

msg12 = """🚫 Mablag‘ yetarli emas

💰 Kerak: {price} UZS
💳 Balansingiz: {balance} UZS

➕ Hisobni to‘ldirib davom eting"""

msg13 = """<b>✅ Buyurtmangiz 🆔 <code>{order_id}</code> raqami bilan ro'yhatdan otkazildi!</b>"""

msg14 = """<b>💳 To‘lov turini tanlang:</b>

<i>Quyida to‘lov usulini tanlang</i>"""

msg15 = """<b>💵To'lov turini tanlang!</b>"""

msg16 = """<b>⛔ Hisob karta raqamlari:</b>

💳 <b>Uzcard / Humo:</b>
<code>{karta}</code>

💳 <b>Visa:</b>
<code>{visa}</code>

👤 {FIO}

📆 To‘lov qiling, tekshiruvdan so‘ng 5 min ichida [💠Avto to‘ldiriladi].

⬇️ To‘lov summasi:
➡ Min: {min_pay}
🔄 Max: {max_pay}

💠 Summani to‘g‘ri yozing, aks holda pullar tushmasligi mumkin.

📨 Izohlarni o‘qing va
✅ 'To‘lov qildim' tugmasini bosing."""

msg17 = """<b>💰To'lov qilingan pul miqdorini kiriting!
🔽Min: {min_pay}
🔼Max: {max_pay} </b>"""

msg18 = """<b>✅Qabul qilindi. Endi to'lov chekini yuboring!

‼️To'lov chekini faqat rasm ko'rinishida yuboring hamda 1 ta chekni qayta-qayta yubormang!</b>"""

msg19 = """<b>✅To'lov cheki qabul qilindi. To'lov tekshirilgandan so'ng hisobingizga pul o'tkaziladi!</b>"""



msg20 = """✅ Buyurtmangiz bajarildi!

🆔 Buyurtma ID: #{order_id}
🔗 Link: {link}
👥 Miqdor: {quantity}"""

msg21 = """❌ Buyurtmangiz bekor qilindi!

🆔 Buyurtma ID: #{order_id}
🔗 Link: {link}
👥 Miqdor: {quantity}
💰 Hisobingizga qaytarildi: {paid_amount} so'm"""


msg22 = """<b>💳 Karta avto to‘lov

💳 Karta raqami: <code>{karta}</code>
👤 Karta egasi: {FIO}

💰 To'lov summa: <code>{amount}</code> so‘m
</b>
{komissiya}
<blockquote>⚠️ Diqqat:
⏱ To‘lovni amalga oshirish uchun 5 daqiqa vaqt beriladi.
❌ 5 daqiqadan keyin to‘lov qilsangiz, hisobingizga mablag‘ tushmaydi.</blockquote>"""

msg23 = """<b>✅ To'lovingiz tasdiqlandi.

📳 Hisobingizga {amount_net} so'm qo'shildi</b>"""


msg24 = """<b>❌ To‘lov kutish vaqti tugadi!</b>

Yangidan to‘lov yaratib, to‘lov qilishingiz mumkin."""


msg25 = """❌ Foydalanuvchi topilmadi

🔍 Kiritilgan username noto‘g‘ri yoki mavjud emas.
Iltimos, qayta urinib ko‘ring"""

msg26 = """<b>💎 Premium sotib olish

📆 Muddat: {month} oy
💰 Narx: {price} UZS

👤 Premium kimga olinadi?</b>
Quyida profil <b>username</b> ni kiriting
(masalan: <code>@username</b>)"""





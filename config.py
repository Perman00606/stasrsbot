import os
from dotenv import load_dotenv

# ================= ENV =================
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")

KARTA = os.getenv("KARTA")
FIO = os.getenv("FIO")
VISA = os.getenv("VISA")

# ================= TELETHON =================

bot_username = "HUMOcardbot"

# ================= DATABASE =================
DB_PATH = "database/data.db"

# ================= ADMIN =================
ADMIN = 7540705052
ADMIN_USERNAME = "Hamyon_Support"

# ================= PAYMENT =================


# ================= LIMITS =================
min_star = 50
max_star = 100000

min_pay = 1000
max_pay = 1000000

# ================= PAYMENT METHODS =================
pay_methods = {
    "click": "⚫ Click [ AVTO ]",
    "payme": "🔵 Payme [ AVTO ]",
    "paynet": "🟢 Paynet",
    "xazna": "🟡 Xazna",
    "uzum": "🟣 Uzum ",
    "apelsin": "🟠 Apelsin ",
    "tbc": "🔴 TBC ",
    "humo": "🟤 Humo ",
    "click_cashback": "⚫ Click [ CASHBACK ]",
    "hamkorbank": "🟦 Hamkorbank "
}

# ================= STAR SYSTEM =================
star_rate = 203
stars = [50, 75, 100, 150, 250, 500, 750, 1000, 1500, 2500, 5000, 7500, 10000]

premiums = {
    3: (468, 165000),
    6: (469, 224350),
    12: (470, 410000)
}

# ================= CHANNELS =================
channel_id = -1003818475590
channel_username = "hdjsbsbxbxbbx"

# Cheklar va xatoliklar faqat adminga (kanal obunachilari ko'rmasligi kerak)
payments_channel_id = ADMIN
error_channel_id = ADMIN
baza_channel_id = -1003818475590
orders_channel_id = -1003818475590

# ================= SYSTEM =================
waiting_payments = {}

update_status_time = 30
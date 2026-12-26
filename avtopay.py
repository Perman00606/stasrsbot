#avtopay.py

import os, re, time
import asyncio
from telethon import TelegramClient, events
from telethon.errors import UsernameNotOccupiedError, UsernameInvalidError
from telethon.tl.types import User
from telethon.sessions import StringSession
from loader import bot
from database.requests import add_payment
from texts.user import msg23, msg24
from config import waiting_payments, API_ID as api_id, API_HASH as api_hash, bot_username, KARTA
from helper import send_error


session_string = os.getenv("SESSION_STRING", "").strip()
client = TelegramClient(StringSession(session_string) if session_string else "session", api_id, api_hash)

# CHEK USERNAME



async def check_username(username: str):
    try:
        username = username.lstrip("@")

        entity = await client.get_entity(username)

        if isinstance(entity, User) and not entity.bot:
            return True, entity

        return False, None

    except (UsernameNotOccupiedError, UsernameInvalidError):
        return False, None
    except Exception:
        return False, None

# ================= AMOUNT =================

def extract_payment_amount(text: str) -> int:
    try:
        card_match = re.search(r"\b(\d{4})\b", text)

        if not card_match:
            return 0

        card_last4 = card_match.group(1)

        if card_last4 != re.sub(r"\D", "", KARTA or "")[-4:]:
            return 0

        match = re.search(r"➕\s*([\d.,]+)", text)

        if not match:
            return 0

        raw = match.group(1)
        raw = raw.replace(".", "").replace(",", ".")

        try:
            return int(float(raw) * 100)
        except Exception as e:
            asyncio.create_task(send_error(e))
            return 0

    except Exception as e:
        asyncio.create_task(send_error(e))
        return 0


@client.on(events.NewMessage(from_users=bot_username))
async def handler(event):
    try:
        text = event.raw_text

        amount_gross = extract_payment_amount(text)

        if amount_gross <= 0:
            return

        print("Detected:", amount_gross / 100)

        key = amount_gross

        if key in waiting_payments:
            # bir to'lov ikki marta yozilmasin
            data = waiting_payments.pop(key)

            user_id = data["user_id"]
            amount_net = data["amount_net"]

            try:
                if not await add_payment(user_id, amount_net):
                    raise RuntimeError(f"To'lov yozilmadi: {user_id}, {amount_net / 100} so'm")
            except Exception as e:
                await send_error(e)
                return

            try:
                await bot.send_message(
                    user_id,
                    msg23.format(amount_net=amount_net / 100)
                )
            except Exception as e:
                await send_error(e)

    except Exception as e:
        await send_error(e)


# ================= CLEANER =================
async def clean_expired_payments():
    while True:
        try:
            now = time.time()
            to_delete = []

            for key, data in list(waiting_payments.items()):
                try:
                    if data["created_time"] + 300 < now:
                        to_delete.append(key)

                        await bot.send_message(
                            data["user_id"],
                            msg24
                        )
                except Exception as e:
                    await send_error(e)

            for key in to_delete:
                try:
                    del waiting_payments[key]
                except Exception as e:
                    await send_error(e)

        except Exception as e:
            await send_error(e)

        await asyncio.sleep(5)


# ================= MAIN =================
async def run_userbot():
    try:
        # start() sessiya yo'q bo'lsa telefon raqam so'raydi, serverda esa kiritib bo'lmaydi
        await client.connect()
        if not await client.is_user_authorized():
            raise RuntimeError(
                "Userbot akkaunti ulanmagan: SESSION_STRING yoki session.session ni tekshiring"
            )
        await client.get_me()  # yangi xabarlar kela boshlashi uchun

        asyncio.create_task(clean_expired_payments())

        print("✅ Userbot ishlayapti")

        await asyncio.Event().wait()

    except Exception as e:
        await send_error(e)


"""Bazani adminning Telegram chatida saqlaydi.

Render bepul tarifida disk har restart/deployda o'chadi, shuning uchun
baza qadalgan (pinned) xabardagi fayldan tiklanadi.
"""
import asyncio
import hashlib
import logging
import os
import sqlite3

from aiogram.types import FSInputFile, InputMediaDocument

from config import ADMIN, DB_PATH
from loader import bot

FILE_NAME = "data.db"
CAPTION = "🗄 Baza zaxirasi. Bu xabarni o'chirmang va qadoqdan olmang."
COPY_PATH = DB_PATH + ".bak"

_last_hash = None
_lock = asyncio.Lock()


async def _pinned_backup():
    chat = await bot.get_chat(ADMIN)
    message = chat.pinned_message
    document = getattr(message, "document", None)
    if document and document.file_name == FILE_NAME:
        return message
    return None


async def restore_db():
    # Xato bo'lsa bot ishga tushmaydi: bo'sh baza yaxshi zaxirani bosib ketmasin
    if os.path.exists(DB_PATH):
        return
    message = await _pinned_backup()
    if message is None:
        logging.warning("Zaxira topilmadi, yangi baza yaratiladi")
        return
    await bot.download(message.document, destination=DB_PATH + ".tmp")
    os.replace(DB_PATH + ".tmp", DB_PATH)
    logging.info("Baza zaxiradan tiklandi")


def _snapshot():
    source = sqlite3.connect(DB_PATH)
    target = sqlite3.connect(COPY_PATH)
    try:
        source.backup(target)
        users = target.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        digest = hashlib.sha256("\n".join(target.iterdump()).encode()).hexdigest()
        return users, digest
    finally:
        source.close()
        target.close()


async def backup_db(force: bool = False):
    global _last_hash
    async with _lock:
        try:
            users, digest = _snapshot()
            if not users or (digest == _last_hash and not force):
                return False

            file = FSInputFile(COPY_PATH, filename=FILE_NAME)
            old = await _pinned_backup()
            if old:
                # yangi xabar yubormasdan o'sha faylni yangilaydi
                await bot.edit_message_media(
                    chat_id=ADMIN, message_id=old.message_id,
                    media=InputMediaDocument(media=file, caption=CAPTION)
                )
            else:
                sent = await bot.send_document(ADMIN, file, caption=CAPTION, disable_notification=True)
                await bot.pin_chat_message(ADMIN, sent.message_id, disable_notification=True)

            _last_hash = digest
            return True
        except Exception as e:
            if "message is not modified" in str(e):
                _last_hash = digest
                return True
            logging.error("Zaxira xatosi: %s", e)
            return False


async def backup_loop():
    while True:
        await asyncio.sleep(60)
        await backup_db()

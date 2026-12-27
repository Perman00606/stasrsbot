"""Kino bot: KINO_BOT_TOKEN berilsa starsbot bilan bitta servisda ishlaydi."""
import asyncio
import logging
import os
import sqlite3

from aiogram import Bot, Dispatcher, F, Router
from aiogram.exceptions import (TelegramBadRequest, TelegramForbiddenError,
                                TelegramRetryAfter)
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, FSInputFile, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from config import ADMIN

ADMINS = [ADMIN]
DB = "kino.db"
log = logging.getLogger("kino")
dirty = False
backup_lock = asyncio.Lock()


# ---------- baza ----------
def q(sql, *args):
    con = sqlite3.connect(DB)
    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()


def init_db():
    q("CREATE TABLE IF NOT EXISTS movies(code TEXT PRIMARY KEY, file_id TEXT,"
      " kind TEXT, title TEXT, views INTEGER DEFAULT 0)")
    q("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY)")
    q("CREATE TABLE IF NOT EXISTS channels(chat_id TEXT PRIMARY KEY, url TEXT)")
    q("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")


def next_code():
    return str(q("SELECT COALESCE(MAX(CAST(code AS INTEGER)),0)+1 FROM movies")[0][0])


# ---------- zaxira: baza admin chatiga yuborilib, pin qilinadi ----------
async def backup(bot: Bot):
    global dirty
    async with backup_lock:
        dirty = False
        try:
            old = q("SELECT v FROM meta WHERE k='backup'")
            msg = await bot.send_document(ADMINS[0], FSInputFile(DB, filename="kino.db"),
                                          caption="Zaxira. O'chirmang.",
                                          disable_notification=True)
            await bot.pin_chat_message(ADMINS[0], msg.message_id, disable_notification=True)
            q("INSERT OR REPLACE INTO meta VALUES('backup',?)", str(msg.message_id))
            if old:
                try:
                    await bot.delete_message(ADMINS[0], int(old[0][0]))
                except TelegramBadRequest:
                    pass
        except Exception:
            dirty = True
            log.exception("Zaxira yuborilmadi")


async def restore(bot: Bot):
    if os.path.exists(DB):
        return
    try:
        chat = await bot.get_chat(ADMINS[0])
    except TelegramBadRequest:
        return  # admin hali /start bosmagan
    pinned = chat.pinned_message
    doc = getattr(pinned, "document", None)
    if doc and doc.file_name == "kino.db":
        await bot.download(doc, destination=DB)
        init_db()
        q("INSERT OR REPLACE INTO meta VALUES('backup',?)", str(pinned.message_id))
        log.info("Baza zaxiradan tiklandi")


async def periodic(bot: Bot):
    while True:
        await asyncio.sleep(1800)
        if dirty:
            await backup(bot)


# ---------- admin ----------
admin = Router()
admin.message.filter(F.from_user.id.in_(ADMINS), F.chat.type == "private")
admin.callback_query.filter(F.from_user.id.in_(ADMINS))


class S(StatesGroup):
    video = State()
    code = State()
    title = State()
    delete = State()
    channel = State()
    del_channel = State()
    post = State()


def kb(*rows):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows])


MENU = kb([("➕ Kino qo'shish", "a:add"), ("🗑 Kino o'chirish", "a:del")],
          [("📋 Ro'yxat", "a:list"), ("📊 Statistika", "a:stat")],
          [("📢 Kanal qo'shish", "a:ch"), ("❌ Kanal o'chirish", "a:delch")],
          [("✉️ Xabar tarqatish", "a:post"), ("💾 Zaxira", "a:backup")])


@admin.message(Command("admin"))
async def panel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Admin panel. Bekor qilish: /cancel", reply_markup=MENU)


@admin.message(Command("cancel"))
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Bekor qilindi.", reply_markup=MENU)


@admin.callback_query(F.data.startswith("a:"))
async def menu(c: CallbackQuery, state: FSMContext, bot: Bot):
    await c.answer()
    await state.clear()
    act, m = c.data[2:], c.message
    if act == "add":
        await state.set_state(S.video)
        await m.answer("Kino videosini yuboring.")
    elif act == "del":
        await state.set_state(S.delete)
        await m.answer("O'chiriladigan kino kodini yuboring.")
    elif act == "list":
        rows = q("SELECT code,title,views FROM movies ORDER BY CAST(code AS INTEGER) DESC LIMIT 50")
        await m.answer("\n".join(f"{a} — {b[:50]} ({v})" for a, b, v in rows) or "Kino yo'q.")
    elif act == "stat":
        u = q("SELECT COUNT(*) FROM users")[0][0]
        n, v = q("SELECT COUNT(*), COALESCE(SUM(views),0) FROM movies")[0]
        await m.answer(f"Foydalanuvchilar: {u}\nKinolar: {n}\nKo'rishlar: {v}")
    elif act == "ch":
        await state.set_state(S.channel)
        await m.answer("Botni kanalga admin qiling, keyin yuboring:\n"
                       "ochiq kanal: @username\n"
                       "yopiq kanal: -100... https://t.me/+havola")
    elif act == "delch":
        rows = q("SELECT chat_id,url FROM channels")
        if not rows:
            await m.answer("Kanal yo'q.")
            return
        await state.set_state(S.del_channel)
        await m.answer("O'chirish uchun ID yuboring:\n" + "\n".join(f"{a}  {b}" for a, b in rows))
    elif act == "post":
        await state.set_state(S.post)
        await m.answer("Tarqatiladigan xabarni yuboring.")
    elif act == "backup":
        await backup(bot)


@admin.message(S.video, F.video | F.document)
async def got_video(m: Message, state: FSMContext):
    kind, f = ("video", m.video) if m.video else ("document", m.document)
    await state.update_data(kind=kind, file_id=f.file_id)
    await state.set_state(S.code)
    await m.answer(f"Kod yuboring (faqat raqam). Bo'sh kod: {next_code()}")


@admin.message(S.code, F.text.regexp(r"^\d{1,10}$"))
async def got_code(m: Message, state: FSMContext):
    if q("SELECT 1 FROM movies WHERE code=?", m.text):
        await m.answer("Bu kod band. Boshqasini yuboring.")
        return
    await state.update_data(code=m.text)
    await state.set_state(S.title)
    await m.answer("Kino nomi va tavsifini yuboring.")


@admin.message(S.title, F.text)
async def got_title(m: Message, state: FSMContext, bot: Bot):
    d = await state.get_data()
    await state.clear()
    q("INSERT OR REPLACE INTO movies(code,file_id,kind,title) VALUES(?,?,?,?)",
      d["code"], d["file_id"], d["kind"], m.text[:900])
    await m.answer(f"Saqlandi. Kod: {d['code']}", reply_markup=MENU)
    await backup(bot)


@admin.message(S.delete, F.text)
async def delete_movie(m: Message, state: FSMContext, bot: Bot):
    await state.clear()
    found = q("SELECT 1 FROM movies WHERE code=?", m.text)
    q("DELETE FROM movies WHERE code=?", m.text)
    await m.answer("O'chirildi." if found else "Bunday kod yo'q.", reply_markup=MENU)
    if found:
        await backup(bot)


@admin.message(S.channel, F.text)
async def add_channel(m: Message, state: FSMContext, bot: Bot):
    parts = m.text.split()
    if parts[0].startswith("@"):
        chat_id, url = parts[0], "https://t.me/" + parts[0][1:]
    elif len(parts) == 2 and parts[1].startswith("https://"):
        chat_id, url = parts
    else:
        await m.answer("Format noto'g'ri. /cancel")
        return
    try:
        me = await bot.get_chat_member(chat_id, bot.id)
        assert me.status == "administrator"
    except Exception:
        await m.answer("Bot bu kanalda admin emas yoki kanal topilmadi.")
        return
    q("INSERT OR REPLACE INTO channels VALUES(?,?)", chat_id, url)
    await state.clear()
    await m.answer("Kanal qo'shildi.", reply_markup=MENU)
    await backup(bot)


@admin.message(S.del_channel, F.text)
async def remove_channel(m: Message, state: FSMContext, bot: Bot):
    await state.clear()
    q("DELETE FROM channels WHERE chat_id=?", m.text.strip())
    await m.answer("Bajarildi.", reply_markup=MENU)
    await backup(bot)


@admin.message(S.post)
async def broadcast(m: Message, state: FSMContext):
    await state.clear()
    ok = fail = 0
    for (uid,) in q("SELECT id FROM users"):
        for _ in range(2):
            try:
                await m.copy_to(uid)
                ok += 1
                break
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after)
            except (TelegramForbiddenError, TelegramBadRequest):
                fail += 1
                break
        await asyncio.sleep(0.05)
    await m.answer(f"Yuborildi: {ok}, yetmadi: {fail}", reply_markup=MENU)


# ---------- foydalanuvchi ----------
user = Router()
user.message.filter(F.chat.type == "private")


def save_user(uid):
    global dirty
    if not q("SELECT 1 FROM users WHERE id=?", uid):
        q("INSERT OR IGNORE INTO users VALUES(?)", uid)
        dirty = True


async def missing(bot: Bot, uid):
    result = []
    for chat_id, url in q("SELECT chat_id,url FROM channels"):
        try:
            member = await bot.get_chat_member(chat_id, uid)
            if member.status in ("left", "kicked"):
                result.append(url)
        except Exception:
            log.exception("Obuna tekshirilmadi: %s", chat_id)
    return result


async def send_movie(bot: Bot, uid, code):
    global dirty
    urls = await missing(bot, uid)
    if urls:
        rows = [[InlineKeyboardButton(text=f"📢 Kanal {i}", url=u)] for i, u in enumerate(urls, 1)]
        rows.append([InlineKeyboardButton(text="✅ Tekshirish", callback_data=f"chk:{code}")])
        await bot.send_message(uid, "Avval kanallarga obuna bo'ling:",
                               reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        return
    row = q("SELECT file_id,kind,title FROM movies WHERE code=?", code)
    if not row:
        await bot.send_message(uid, "Bunday kodli kino topilmadi.")
        return
    file_id, kind, title = row[0]
    send = bot.send_video if kind == "video" else bot.send_document
    await send(uid, file_id, caption=f"{title}\n\nKod: {code}")
    q("UPDATE movies SET views=views+1 WHERE code=?", code)
    dirty = True


@user.message(CommandStart())
async def start(m: Message, command: CommandObject, bot: Bot):
    save_user(m.from_user.id)
    if command.args and command.args.isdigit():
        await send_movie(bot, m.from_user.id, command.args)
    else:
        await m.answer("Kino kodini yoki nomini yuboring.\nEng ko'p ko'rilganlar: /top")


@user.message(Command("top"))
async def top(m: Message):
    rows = q("SELECT code,title FROM movies ORDER BY views DESC LIMIT 10")
    await m.answer("\n".join(f"{c} — {t.splitlines()[0][:60]}" for c, t in rows) or "Hozircha kino yo'q.")


@user.message(F.text)
async def text(m: Message, bot: Bot):
    save_user(m.from_user.id)
    s = m.text.strip()
    if s.isdigit():
        await send_movie(bot, m.from_user.id, s)
        return
    # SQLite LIKE kirill harflarida registrni farqlaydi, shuning uchun Python'da qidiramiz
    found = [(c, t) for c, t in q("SELECT code,title FROM movies") if s.casefold() in t.casefold()][:10]
    await m.answer("\n".join(f"{c} — {t.splitlines()[0][:60]}" for c, t in found)
                   + "\n\nKodni yuboring." if found else "Topilmadi.")


@user.callback_query(F.data.startswith("chk:"))
async def check(c: CallbackQuery, bot: Bot):
    if await missing(bot, c.from_user.id):
        await c.answer("Hali obuna bo'lmagansiz.", show_alert=True)
        return
    await c.answer()
    await send_movie(bot, c.from_user.id, c.data[4:])


# ---------- ishga tushirish (starsbot jarayoni ichida) ----------
async def run_kino(token):
    bot = Bot(token)
    ready = False
    task = None
    try:
        while True:
            try:
                await restore(bot)  # tiklanmaguncha boshlamaydi: zaxira bosilib ketmasin
                init_db()
                ready = True
                dp = Dispatcher()
                dp.include_routers(admin, user)
                task = task or asyncio.create_task(periodic(bot))
                await dp.start_polling(bot, handle_signals=False, close_bot_session=False)
                return
            except asyncio.CancelledError:
                raise
            except Exception:
                # kino botdagi xato asosiy botni to'xtatmaydi
                log.exception("Kino bot xatosi, 30 soniyadan keyin qayta urinadi")
                if ready:
                    return
                await asyncio.sleep(30)
    finally:
        if task:
            task.cancel()
        if ready and dirty:
            await backup(bot)
        await bot.session.close()

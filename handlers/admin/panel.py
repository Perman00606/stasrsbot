#handlers/admin/panel.py

import asyncio
import html

from aiogram import Router, F
from aiogram.exceptions import TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from api_requests import get_balance
from database.backup import backup_db
from database.requests import get_stats, fetch, resolve_check_order
from filters import AdminFilter
from handlers.admin.user_control import UserControlState
from helper import send_error, translate_status
from loader import bot

admin_router = Router()
admin_router.message.filter(AdminFilter())
admin_router.callback_query.filter(AdminFilter())

_tasks = set()


class Broadcast(StatesGroup):
    message = State()
    confirm = State()


def kb(*rows):
    builder = InlineKeyboardBuilder()
    for row in rows:
        builder.row(*[InlineKeyboardButton(text=t, callback_data=d) for t, d in row])
    return builder.as_markup()


def panel_kb():
    return kb(
        [("📊 Statistika", "adm:stats"), ("💳 API balans", "adm:api")],
        [("🧑‍💻 Foydalanuvchi", "adm:user"), ("📣 Xabar yuborish", "adm:send")],
        [("🧾 Oxirgi buyurtmalar", "adm:orders"), ("🔎 Tekshiruvdagilar", "adm:check")],
        [("🗄 Zaxira olish", "adm:backup")],
    )


@admin_router.message(Command("admin"))
async def admin_panel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("<b>🛠 Admin panel</b>", reply_markup=panel_kb())


@admin_router.callback_query(F.data == "adm:stats")
async def stats(callback: CallbackQuery):
    try:
        s = await get_stats()
        await callback.message.answer(
            "<b>📊 Statistika</b>\n\n"
            f"👤 Foydalanuvchilar: {s['users']} (bugun +{s['users_today']})\n"
            f"🔕 Banlangan: {s['banned']}\n"
            f"💵 Balanslar jami: {s['balances'] / 100:,.0f} so'm\n"
            f"💰 To'lovlar bugun: {s['pay_today'] / 100:,.0f} so'm\n"
            f"💰 To'lovlar jami: {s['pay_all'] / 100:,.0f} so'm\n"
            f"🛒 Buyurtmalar: {s['orders_all']} (bugun {s['orders_today']})\n"
            f"🔎 Tekshiruvda: {s['check']}"
        )
        await callback.answer()
    except Exception as e:
        await send_error(e)


@admin_router.callback_query(F.data == "adm:api")
async def api_balance(callback: CallbackQuery):
    await callback.answer()
    result = await get_balance()
    if "balance" in result:
        text = f"💳 API balans: <b>{html.escape(str(result['balance']))} {html.escape(str(result.get('currency', '')))}</b>"
    else:
        text = f"❌ API javob bermadi: {html.escape(str(result.get('error', result))[:200])}"
    await callback.message.answer(text)


@admin_router.callback_query(F.data == "adm:user")
async def user_search(callback: CallbackQuery, state: FSMContext):
    await state.set_state(UserControlState.user_id)
    await callback.message.answer("<b>🆔 Foydalanuvchining ID raqamini yuboring:</b>\n/cancel")
    await callback.answer()


@admin_router.callback_query(F.data == "adm:orders")
async def last_orders(callback: CallbackQuery):
    rows = await fetch(
        "SELECT id, user_id, quantity, price, status, created_at FROM orders ORDER BY id DESC LIMIT 10"
    )
    text = "\n".join(
        f"#{i} | <code>{u}</code> | {q} ⭐ | {p / 100:,.0f} | {html.escape(translate_status(s))} | {d}"
        for i, u, q, p, s, d in rows
    )
    await callback.message.answer(text or "Buyurtma yo'q")
    await callback.answer()


@admin_router.callback_query(F.data == "adm:check")
async def check_orders(callback: CallbackQuery):
    rows = await fetch(
        "SELECT id, user_id, link, quantity, price FROM orders WHERE status = 'Check' LIMIT 10"
    )
    if not rows:
        await callback.answer("Tekshiruvda buyurtma yo'q", show_alert=True)
        return
    for i, user_id, link, quantity, price in rows:
        await callback.message.answer(
            f"#{i} | <code>{user_id}</code> | @{html.escape(link)} | {quantity} ⭐ | {price / 100:,.0f} so'm\n"
            "Avval API saytida tekshiring.",
            reply_markup=kb([("✅ Bajarilgan", f"adm:done:{i}"), ("↩️ Pulni qaytarish", f"adm:refund:{i}")])
        )
    await callback.answer()


@admin_router.callback_query(F.data.startswith("adm:done:") | F.data.startswith("adm:refund:"))
async def resolve(callback: CallbackQuery):
    try:
        _, action, order_id = callback.data.split(":")
        result = await resolve_check_order(int(order_id), refund=action == "refund")
        if not result:
            await callback.answer("Allaqachon yopilgan", show_alert=True)
            return
        user_id, price = result
        if action == "refund":
            text = f"↩️ Buyurtma #{order_id} bekor qilindi, {price / 100:,.0f} so'm balansga qaytarildi."
        else:
            text = f"✅ Buyurtma #{order_id} bajarildi."
        await callback.message.edit_text(text)
        await callback.answer()
        await bot.send_message(user_id, text)
    except Exception as e:
        await send_error(e)


@admin_router.callback_query(F.data == "adm:backup")
async def make_backup(callback: CallbackQuery):
    await callback.answer()
    ok = await backup_db(force=True)
    await callback.message.answer(
        "✅ Zaxira yangilandi (qadalgan xabar)." if ok else "❌ Zaxira olinmadi (baza bo'sh yoki xato)."
    )


@admin_router.callback_query(F.data == "adm:send")
async def broadcast_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Broadcast.message)
    await callback.message.answer("📣 Hammaga yuboriladigan xabarni yuboring.\n/cancel")
    await callback.answer()


@admin_router.message(Broadcast.message, ~F.text.startswith("/"))
async def broadcast_preview(message: Message, state: FSMContext):
    await state.update_data(message_id=message.message_id)
    await state.set_state(Broadcast.confirm)
    await message.reply(
        "Shu xabar yuborilsinmi?",
        reply_markup=kb([("✅ Yuborish", "adm:go"), ("❌ Bekor", "adm:stop")])
    )


@admin_router.callback_query(Broadcast.confirm, F.data == "adm:stop")
async def broadcast_stop(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Bekor qilindi.")


async def broadcast(chat_id: int, message_id: int):
    sent = failed = 0
    for (user_id,) in await fetch("SELECT user_id FROM users WHERE banned = 0"):
        try:
            try:
                await bot.copy_message(user_id, chat_id, message_id)
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after)
                await bot.copy_message(user_id, chat_id, message_id)
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)
    await bot.send_message(chat_id, f"📣 Yuborildi: {sent}, yetmadi: {failed}")


@admin_router.callback_query(Broadcast.confirm, F.data == "adm:go")
async def broadcast_go(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.clear()
    await callback.message.edit_text("⏳ Yuborilmoqda...")
    task = asyncio.create_task(broadcast(callback.message.chat.id, data["message_id"]))
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)

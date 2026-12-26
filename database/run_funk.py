import aiosqlite
import asyncio
import html

from api_requests import get_status
from helper import send_error, get_tashkent_time
from texts.user import msg20, msg21, msg9
from loader import bot
from config import update_status_time, DB_PATH, ADMIN, orders_channel_id


async def edit_order():
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute(
                """
                SELECT id, order_id, user_id, product, price, status, quantity, link 
                FROM orders 
                WHERE status IN ('Pending', 'Processing', 'In progress')
                """
            )
            orders = await cursor.fetchall()
            await cursor.close()

            if not orders:
                return False

            for order in orders:
                order_id, api_order_id, user_id, product, price, old_status, quantity, link = order

                status_data = await get_status(api_order_id)
                if not status_data or "error" in status_data:
                    continue

                new_status = status_data.get("status")
                if not new_status or new_status == old_status:
                    continue

                await db.execute(
                    "UPDATE orders SET status = ? WHERE id = ?",
                    (new_status, order_id)
                )

                if new_status == "Partial":
                    # bajarilmagan qism uchun pul qaytadi
                    try:
                        remains = max(0, min(int(float(status_data.get("remains", 0))), quantity))
                    except (TypeError, ValueError):
                        remains = 0
                    refund = price * remains // quantity if quantity else 0
                    await db.execute(
                        "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                        (refund, user_id)
                    )
                    await db.commit()
                    try:
                        await bot.send_message(
                            user_id,
                            f"⚠️ Buyurtma #{order_id} qisman bajarildi. Qaytarildi: {refund / 100:,.0f} so'm"
                        )
                    except Exception as e:
                        await send_error(e)

                elif new_status == "Completed":
                    try:
                        user = await bot.get_chat(user_id)
                        name = html.escape(user.first_name)

                        ref_cursor = await db.execute(
                            "SELECT ref_from_id FROM users WHERE user_id = ?", (user_id,)
                        )
                        ref_row = await ref_cursor.fetchone()
                        await ref_cursor.close()

                        refga_bonus = " "

                        if ref_row and ref_row[0]:
                            ref_from_id = ref_row[0]

                            if product == "buy_star":
                                bonus = int(price * 0.025)
                                foiz = 2.5
                            elif product == "buy_premium":
                                bonus = int(price * 0.05)
                                foiz = 5
                            else:
                                bonus = 0
                                foiz = 0

                            if bonus > 0:
                                ref = await bot.get_chat(ref_from_id)
                                ref_name = html.escape(ref.first_name)

                                await db.execute(
                                    "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                                    (bonus, ref_from_id)
                                )

                                await db.commit()

                                text1 = (
                                    f"🎁 Referal bonusi!\n"
                                    f"👤 Do'stingiz Stars xarid qildi\n"
                                    f"⭐ Miqdor: {quantity} ta\n"
                                    f"💰 Sizga bonus: {bonus / 100} UZS ({foiz}%)"
                                )

                                try:
                                    await bot.send_message(ref_from_id, text1)
                                except Exception as e:
                                    await send_error(e)

                                refga_bonus = (
                                    f"➖➖➖➖➖➖➖➖➖➖➖\n"
                                    f"🎁 Referal bonus berildi!\n"
                                    f"👤 Referal egasi: {ref_name}\n"
                                    f"💰 Bonus: {bonus / 100} UZS ({foiz}%)"
                                )

                        await db.commit()

                        # ✅ USERGA XABAR
                        try:
                            await bot.send_message(
                                user_id,
                                msg20.format(
                                    order_id=order_id,
                                    link=link,
                                    quantity=quantity,
                                    refga_bonus=refga_bonus
                                ),
                                disable_web_page_preview=True
                            )
                        except Exception as e:
                            await send_error(e)

                        sana = get_tashkent_time()

                        # ✅ KANALGA XABAR
                        if orders_channel_id:
                            try:
                                await bot.send_message(
                                    orders_channel_id,
                                    msg9.format(
                                        name=name,
                                        star=quantity,
                                        price=price / 100,
                                        order_id=order_id,
                                        sana=sana,
                                        refga_bonus=refga_bonus
                                    )
                                )
                            except Exception as e:
                                await send_error(e)

                    except Exception as e:
                        await send_error(e)

                elif new_status == "Canceled":
                    if price > 0:
                        await db.execute(
                            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                            (price, user_id)
                        )
                    await db.commit()

                    try:
                        try:
                            await bot.send_message(
                                user_id,
                                msg21.format(
                                    order_id=order_id,
                                    link=link,
                                    quantity=quantity,
                                    paid_amount=int(price / 100)
                                )
                            )
                        except Exception as e:
                            await send_error(e)

                    except Exception as e:
                        await send_error(e)

                await db.commit()
            return True

    except Exception as e:
        await send_error(e)
        try:
            safe_msg = f"edit_order xato: {type(e).__name__} → {str(e).replace('<', '&lt;').replace('>', '&gt;')}"
            await bot.send_message(ADMIN, safe_msg)
        except:
            pass
        return False


async def order_updater():
    while True:
        try:
            await edit_order()
        except Exception as e:
            await send_error(e)

        await asyncio.sleep(update_status_time)

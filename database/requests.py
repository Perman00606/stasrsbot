#database/requests.py

import aiosqlite
from config import DB_PATH

from loader import bot


# =======================
# 1️⃣ Create table
# =======================
async def create_table():
    async with aiosqlite.connect(DB_PATH) as db:
        # users
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            balance INTEGER DEFAULT 0,
            ref_from_id INTEGER,
            created_at DATETIME DEFAULT (datetime('now', '+5 hours')),
            banned INTEGER DEFAULT 0
        )""")
        # payments
        await db.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount INTEGER,
            created_at DATETIME DEFAULT (datetime('now', '+5 hours'))
        )""")

        # orders
        await db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product TEXT,
            order_id INTEGER,
            link TEXT,
            quantity INTEGER,
            price INTEGER,
            status TEXT DEFAULT 'Pending',
            created_at DATETIME DEFAULT (datetime('now', '+5 hours'))
        )""")
        # tasdiqlangan/bekor qilingan cheklar (ikki marta bosishdan himoya)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS receipts (
            chat_id INTEGER,
            message_id INTEGER,
            PRIMARY KEY (chat_id, message_id)
        )""")
        await db.commit()


# =======================
# 2️⃣ User bilan bog'liq
# =======================
async def add_user(user_id: int, ref_from_id: int = None):
    async with aiosqlite.connect(DB_PATH) as db:

        cursor = await db.execute("SELECT id FROM users WHERE user_id = ?", (user_id,))
        user = await cursor.fetchone()

        if user:
            return False

        # O'zini o'zi refer qilmasin
        if ref_from_id and ref_from_id == user_id:
            ref_from_id = None

        if ref_from_id:
            cursor = await db.execute("SELECT id FROM users WHERE user_id = ?", (ref_from_id,))
            ref_user = await cursor.fetchone()

            if ref_user:
                await db.execute("INSERT INTO users (user_id, ref_from_id) VALUES (?, ?)", (user_id, ref_from_id))
                try:
                    await bot.send_message(chat_id=ref_from_id, text=f'📳 Sizga yangi <a href="tg://user?id={user_id}">taklif</a> mavjud!')
                except Exception:
                    pass
            else:
                await db.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        else:
            await db.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))

        await db.commit()   # ✅ MUHIM
        return True


async def get_user(user_id: int, orders_count=False, deposit=False):
    async with aiosqlite.connect(DB_PATH) as db:
        # User asosiy ma'lumotlari
        cursor = await db.execute(
            "SELECT user_id, balance, ref_from_id, created_at, banned FROM users WHERE user_id = ?",
            (user_id,)
        )
        user = await cursor.fetchone()

        if not user:
            return None

        user_data = {
            "user_id": user[0],
            "balance": user[1],
            "ref_from_id": user[2],
            "created_at": user[3],
            "banned": user[4],
        }

        # Ref ostidagi userlar
        ref_cursor = await db.execute(
            "SELECT user_id FROM users WHERE ref_from_id = ?",
            (user_id,)
        )
        refs = await ref_cursor.fetchall()
        user_data["ref_ids"] = [r[0] for r in refs]

        # Orders — faqat orders_count=False bo'lsa to'liq list
        if orders_count:
            oc_cursor = await db.execute(
                """SELECT COUNT(*),
                   COALESCE(SUM(CASE WHEN product = 'star' THEN quantity ELSE 0 END), 0)
                   FROM orders WHERE user_id = ?""",
                (user_id,)
            )
            oc = await oc_cursor.fetchone()
            user_data["orders_count"] = oc[0]
            user_data["stars_count"] = oc[1]
        else:
            orders_cursor = await db.execute(
                "SELECT id, product, link, quantity, price, created_at, status FROM orders WHERE user_id = ?",
                (user_id,)
            )
            orders = await orders_cursor.fetchall()
            user_data["orders"] = [
                {
                    "id": o[0],
                    "product": o[1],
                    "link": o[2],
                    "quantity": o[3],
                    "price": o[4],
                    "created_at": o[5],
                    "status": o[6]
                }
                for o in orders
            ]

        # Payments — faqat deposit=False bo'lsa to'liq list
        if deposit:
            dep_cursor = await db.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE user_id = ?",
                (user_id,)
            )
            dep = await dep_cursor.fetchone()
            user_data["payments_sum"] = dep[0]
        else:
            payments_cursor = await db.execute(
                "SELECT id, amount, created_at FROM payments WHERE user_id = ?",
                (user_id,)
            )
            payments = await payments_cursor.fetchall()
            user_data["payments"] = [
                {
                    "id": p[0],
                    "amount": p[1],
                    "created_at": p[2],
                }
                for p in payments
            ]

        return user_data


async def add_balance(user_id: int, amount: int):
    async with aiosqlite.connect(DB_PATH) as db:
        # Foydalanuvchini tekshirish
        cursor = await db.execute(
            "SELECT id FROM users WHERE user_id = ?",
            (user_id,)
        )
        user = await cursor.fetchone()
        if not user:
            return False

        # Balansni yangilash
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, user_id)
        )
        await db.commit()  # O'zgartirishlarni saqlash

        return True


async def sub_balance(user_id: int, amount: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            UPDATE users
            SET balance = balance - ?
            WHERE user_id = ?
            AND balance >= ?
            """,
            (amount, user_id, amount)
        ) as cursor:
            await db.commit()
            if cursor.rowcount == 0:
                return False
            return True


async def add_payment(user_id: int, amount: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id FROM users WHERE user_id = ?", (user_id,))
        user = await cursor.fetchone()
        if user:
            await db.execute("INSERT INTO payments (user_id, amount) VALUES (?, ?)", (user_id, amount))
            await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
            await db.commit()
            return True
        return False


async def add_order(user_id: int, product: str, order_id, link: str, quantity: int, price: int):
    async with aiosqlite.connect(DB_PATH) as db:

        # User borligini tekshirish
        cursor = await db.execute(
            "SELECT 1 FROM users WHERE user_id = ?",
            (user_id,)
        )
        if not await cursor.fetchone():
            return None

        # Order qo'shish
        cursor = await db.execute(
            """
            INSERT INTO orders (user_id, product, order_id, link, quantity, price)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, product, order_id, link, quantity, price)
        )

        await db.commit()
        return cursor.lastrowid


async def get_order(order_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, user_id, product, order_id, link, quantity, price, status, created_at FROM orders WHERE id = ?",
            (order_id,)
        )
        order = await cursor.fetchone()

        if not order:
            return None

        return {
            "id": order[0],
            "user_id": order[1],
            "product": order[2],
            "order_id": order[3],
            "link": order[4],
            "quantity": order[5],
            "price": order[6],
            "status": order[7],
            "created_at": order[8],
        }
        
        
        
        


# =======================
# Admin panel
# =======================
async def fetch(sql: str, params: tuple = ()):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(sql, params)
        return await cursor.fetchall()


async def claim_receipt(chat_id: int, message_id: int) -> bool:
    """Chek birinchi marta ko'rilayotgan bo'lsa True"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "INSERT OR IGNORE INTO receipts (chat_id, message_id) VALUES (?, ?)",
            (chat_id, message_id)
        )
        await db.commit()
        return cursor.rowcount == 1


async def toggle_ban(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET banned = 1 - banned WHERE user_id = ?", (user_id,))
        await db.commit()
    rows = await fetch("SELECT banned FROM users WHERE user_id = ?", (user_id,))
    return rows[0][0] if rows else None


async def is_banned(user_id: int) -> bool:
    rows = await fetch("SELECT banned FROM users WHERE user_id = ?", (user_id,))
    return bool(rows and rows[0][0])


async def get_stats():
    today = "date('now', '+5 hours')"
    rows = await fetch(f"""SELECT
        (SELECT COUNT(*) FROM users),
        (SELECT COUNT(*) FROM users WHERE date(created_at) = {today}),
        (SELECT COUNT(*) FROM users WHERE banned = 1),
        (SELECT COALESCE(SUM(balance), 0) FROM users),
        (SELECT COALESCE(SUM(amount), 0) FROM payments WHERE date(created_at) = {today}),
        (SELECT COALESCE(SUM(amount), 0) FROM payments),
        (SELECT COUNT(*) FROM orders WHERE date(created_at) = {today}),
        (SELECT COUNT(*) FROM orders),
        (SELECT COUNT(*) FROM orders WHERE status = 'Check')""")
    keys = ("users", "users_today", "banned", "balances", "pay_today",
            "pay_all", "orders_today", "orders_all", "check")
    return dict(zip(keys, rows[0]))


async def resolve_check_order(order_id: int, refund: bool):
    """'Check' holatidagi buyurtmani yopadi. (user_id, price) yoki None qaytaradi"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "UPDATE orders SET status = ? WHERE id = ? AND status = 'Check'",
            ("Canceled" if refund else "Completed", order_id)
        )
        if cursor.rowcount != 1:
            return None
        cursor = await db.execute("SELECT user_id, price FROM orders WHERE id = ?", (order_id,))
        user_id, price = await cursor.fetchone()
        if refund:
            await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (price, user_id))
        await db.commit()
        return user_id, price


async def set_status(order_id: int, status: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        await db.commit()

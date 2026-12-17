"""All SQLite database work: items, stock, transactions."""
import sqlite3
from datetime import datetime
from config import DB_FILE

SAMPLE_ITEMS = [
    (1, "Coke", 1, 10),
    (2, "Chips", 20, 10),
    (3, "Chocolate", 25, 10),
]


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS items (
            item_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS transactions (
            tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            timestamp TEXT NOT NULL)""")
        if conn.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0:
            conn.executemany("INSERT INTO items VALUES (?,?,?,?)", SAMPLE_ITEMS)


def get_items():
    with connect() as conn:
        return conn.execute("SELECT * FROM items ORDER BY item_id").fetchall()


def get_item(item_id):
    with connect() as conn:
        return conn.execute("SELECT * FROM items WHERE item_id=?", (item_id,)).fetchone()


def complete_sale(cart):
    """Reduce stock and save the transaction AFTER payment is confirmed.
    cart = {item_id: count}. Returns the total, or None if stock is not enough."""
    with connect() as conn:
        total, names = 0, []
        for item_id, count in cart.items():
            row = conn.execute("SELECT * FROM items WHERE item_id=?", (item_id,)).fetchone()
            if row is None or row["stock"] < count:
                return None
            total += row["price"] * count
            names.append(f'{row["name"]} x{count}')
        for item_id, count in cart.items():
            conn.execute("UPDATE items SET stock = stock - ? WHERE item_id=?", (count, item_id))
        conn.execute("INSERT INTO transactions (items, total, timestamp) VALUES (?,?,?)",
                     (", ".join(names), total, datetime.now().isoformat(timespec="seconds")))
        return total

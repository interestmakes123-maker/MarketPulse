import sqlite3, json
from contextlib import contextmanager
from .config import settings

@contextmanager
def connect():
    con = sqlite3.connect(settings.database_path)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS portfolio(
            id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT NOT NULL,
            quantity REAL NOT NULL, avg_price REAL NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")

def portfolio_items():
    with connect() as c:
        return [dict(x) for x in c.execute("SELECT * FROM portfolio ORDER BY id DESC")]

def add_holding(symbol, quantity, avg_price):
    with connect() as c:
        c.execute("INSERT INTO portfolio(symbol,quantity,avg_price) VALUES(?,?,?)",
                  (symbol.upper(), quantity, avg_price))

def delete_holding(item_id):
    with connect() as c:
        c.execute("DELETE FROM portfolio WHERE id=?", (item_id,))

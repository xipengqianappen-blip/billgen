"""
billgen/db.py
SQLite 数据库初始化与连接管理
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "billgen.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS clients (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL UNIQUE,
            email       TEXT,
            address     TEXT,
            created_at  TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS bills (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id    INTEGER NOT NULL REFERENCES clients(id),
            bill_no      TEXT NOT NULL UNIQUE,
            issue_date   TEXT NOT NULL,
            due_date     TEXT NOT NULL,
            status       TEXT NOT NULL DEFAULT 'unpaid'
                             CHECK(status IN ('unpaid','paid','overdue')),
            note         TEXT,
            created_at   TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS bill_items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            bill_id     INTEGER NOT NULL REFERENCES bills(id),
            description TEXT NOT NULL,
            quantity    REAL NOT NULL DEFAULT 1,
            unit_price  REAL NOT NULL,
            amount      REAL NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_bills_client  ON bills(client_id);
        CREATE INDEX IF NOT EXISTS idx_items_bill    ON bill_items(bill_id);
    """)

    cur.executescript("""
        DELETE FROM bill_items;
        DELETE FROM bills;
        DELETE FROM clients;
    """)

    conn.commit()
    conn.close()
    print("✅ 数据库初始化完成。")

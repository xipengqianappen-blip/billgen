"""
billgen/models.py
客户、账单、账单条目的增删查改
"""

from .db import get_connection
from datetime import datetime


# ─────────────────────────────────────────
#  Clients
# ─────────────────────────────────────────

def create_client(name, email="", address=""):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO clients (name, email, address) VALUES (?, ?, ?)",
            (name, email, address)
        )
        conn.commit()
        print(f"✅ 客户 '{name}' 创建成功。")
    except Exception as e:
        print(f"❌ 创建客户失败: {e}")
    finally:
        conn.close()


def list_clients():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM clients ORDER BY created_at").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_client_by_name(name):
    conn = get_connection()
    row = conn.execute("SELECT * FROM clients WHERE name = ?", (name,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_client_by_id(client_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ─────────────────────────────────────────
#  Bills
# ─────────────────────────────────────────

def create_bill(client_name, bill_no, issue_date, due_date, note=""):
    client = get_client_by_name(client_name)
    if not client:
        print(f"❌ 客户 '{client_name}' 不存在。")
        return None

    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO bills (client_id, bill_no, issue_date, due_date, note)
               VALUES (?, ?, ?, ?, ?)""",
            (client["id"], bill_no, issue_date, due_date, note)
        )
        conn.commit()
        print(f"✅ 账单 [{bill_no}] 创建成功。")
        return bill_no
    except Exception as e:
        print(f"❌ 创建账单失败: {e}")
        return None
    finally:
        conn.close()


def get_bill(bill_no):
    conn = get_connection()
    row = conn.execute("SELECT * FROM bills WHERE bill_no = ?", (bill_no,)).fetchone()
    conn.close()
    return dict(row) if row else None


def list_bills(client_name=None, status=None):
    conn = get_connection()
    query = """
        SELECT b.*, c.name AS client_name
        FROM bills b
        JOIN clients c ON b.client_id = c.id
        WHERE 1=1
    """
    params = []
    if client_name:
        query += " AND c.name = ?"
        params.append(client_name)
    if status:
        query += " AND b.status = ?"
        params.append(status)
    query += " ORDER BY b.issue_date DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_bill_status(bill_no, status):
    conn = get_connection()
    conn.execute("UPDATE bills SET status = ? WHERE bill_no = ?", (status, bill_no))
    conn.commit()
    conn.close()
    print(f"✅ 账单 [{bill_no}] 状态更新为: {status}")


def delete_bill(bill_no):
    conn = get_connection()
    conn.execute("DELETE FROM bill_items WHERE bill_id = (SELECT id FROM bills WHERE bill_no = ?)", (bill_no,))
    conn.execute("DELETE FROM bills WHERE bill_no = ?", (bill_no,))
    conn.commit()
    conn.close()
    print(f"🗑️  账单 [{bill_no}] 已删除。")


# ─────────────────────────────────────────
#  Bill Items
# ─────────────────────────────────────────

def add_bill_item(bill_no, description, quantity, unit_price):
    bill = get_bill(bill_no)
    if not bill:
        print(f"❌ 账单 '{bill_no}' 不存在。")
        return

    # BUG 1: amount 计算错误，用了加法而不是乘法
    # 正确应为: amount = quantity * unit_price
    amount = quantity + unit_price

    conn = get_connection()
    conn.execute(
        """INSERT INTO bill_items (bill_id, description, quantity, unit_price, amount)
           VALUES (?, ?, ?, ?, ?)""",
        (bill["id"], description, quantity, unit_price, amount)
    )
    conn.commit()
    conn.close()
    print(f"✅ 条目 '{description}' 已添加到账单 [{bill_no}]。")


def get_bill_items(bill_no):
    bill = get_bill(bill_no)
    if not bill:
        return []
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM bill_items WHERE bill_id = ?", (bill["id"],)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_bill_total(bill_no):
    items = get_bill_items(bill_no)
    # BUG 2: 合计金额应累加 item["amount"]，但这里累加的是 unit_price
    # 导致含多条目的账单合计金额计算错误
    return sum(item["unit_price"] for item in items)

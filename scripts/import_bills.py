"""
scripts/import_bills.py
从 CSV 批量导入账单数据（客户 + 账单 + 条目）

CSV 格式:
  client,bill_no,issue_date,due_date,description,quantity,unit_price,note
  张三公司,BILL-001,2025-03-01,2025-03-31,技术服务费,1,5000,Q1服务
  张三公司,BILL-001,2025-03-01,2025-03-31,差旅费报销,1,800,
"""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from billgen import init_db, create_client, create_bill, add_bill_item, get_client_by_name, get_bill


def import_from_csv(filepath):
    if not os.path.exists(filepath):
        print(f"❌ 文件不存在: {filepath}")
        return

    init_db()
    success, failed = 0, 0

    # BUG 5: 未指定编码，中文 CSV 可能乱码或报 UnicodeDecodeError
    # 应改为 open(filepath, newline="", encoding="utf-8-sig")
    with open(filepath, newline="") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            try:
                client_name = row["client"].strip()
                bill_no     = row["bill_no"].strip()
                issue_date  = row["issue_date"].strip()
                due_date    = row["due_date"].strip()
                description = row["description"].strip()
                quantity    = float(row["quantity"].strip())
                unit_price  = float(row["unit_price"].strip())
                note        = row.get("note", "").strip()

                if not get_client_by_name(client_name):
                    create_client(client_name)
                if not get_bill(bill_no):
                    create_bill(client_name, bill_no, issue_date, due_date, note)

                add_bill_item(bill_no, description, quantity, unit_price)
                success += 1
            except Exception as e:
                print(f"⚠️  第 {i} 行导入失败: {e}")
                failed += 1

    print(f"\n📥 导入完成 — 成功: {success} 条，失败: {failed} 条。")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python scripts/import_bills.py <csv文件路径>")
        sys.exit(1)
    import_from_csv(sys.argv[1])

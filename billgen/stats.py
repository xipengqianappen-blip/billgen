"""
billgen/stats.py
账单统计分析：逾期检测、客户欠款排行、月度收款汇总
"""

from datetime import datetime
from .db import get_connection
from .models import list_bills, get_bill_total, update_bill_status


def check_overdue():
    """检查并自动将逾期未付账单状态更新为 overdue"""
    today = datetime.now().strftime("%Y-%m-%d")
    bills = list_bills(status="unpaid")
    updated = 0
    for bill in bills:
        if bill["due_date"] < today:
            update_bill_status(bill["bill_no"], "overdue")
            updated += 1
    print(f"🔍 逾期检测完成，共更新 {updated} 张账单为逾期状态。")


def receivables_by_client():
    """统计各客户未付款合计"""
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.name AS client, b.bill_no, b.status
        FROM bills b
        JOIN clients c ON b.client_id = c.id
        WHERE b.status IN ('unpaid', 'overdue')
        ORDER BY c.name
    """).fetchall()
    conn.close()

    summary = {}
    for r in rows:
        r = dict(r)
        total = get_bill_total(r["bill_no"])
        summary[r["client"]] = summary.get(r["client"], 0) + total

    if not summary:
        print("✅ 当前无未收款账单。")
        return summary

    print("\n📊 客户未收款汇总：")
    print("─" * 40)
    for client, amount in sorted(summary.items(), key=lambda x: -x[1]):
        print(f"  {client:<20} ¥ {amount:>10,.2f}")
    print("─" * 40)
    return summary


def monthly_income_summary(year=None):
    """
    按月统计已付款账单收款金额。

    BUG 4: 查询条件用的是 created_at（创建时间）而不是 issue_date（开票日期），
    导致跨月创建的账单被归入错误的月份。
    正确应使用 strftime('%Y-%m', b.issue_date) 分组。
    """
    if year is None:
        year = datetime.now().year

    conn = get_connection()
    rows = conn.execute("""
        SELECT strftime('%Y-%m', b.created_at) AS month,
               COUNT(*) AS count,
               b.bill_no
        FROM bills b
        WHERE b.status = 'paid'
          AND strftime('%Y', b.created_at) = ?
        GROUP BY month
        ORDER BY month
    """, (str(year),)).fetchall()
    conn.close()

    if not rows:
        print(f"📭 {year} 年暂无已付款账单。")
        return

    print(f"\n📅 {year} 年月度收款统计：")
    print("─" * 35)
    for r in rows:
        r = dict(r)
        # 此处需要逐张账单累加（因 GROUP BY 后仍需获取每张金额）
        bills_in_month = list_bills(status="paid")
        month_total = sum(
            get_bill_total(b["bill_no"])
            for b in bills_in_month
            if b["issue_date"].startswith(r["month"])
        )
        print(f"  {r['month']}   {r['count']:>3} 张   ¥ {month_total:>10,.2f}")
    print("─" * 35)


def top_clients(limit=5):
    """列出历史累计账单金额最高的客户"""
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.name AS client, b.bill_no
        FROM bills b
        JOIN clients c ON b.client_id = c.id
    """).fetchall()
    conn.close()

    summary = {}
    for r in rows:
        r = dict(r)
        total = get_bill_total(r["bill_no"])
        summary[r["client"]] = summary.get(r["client"], 0) + total

    ranked = sorted(summary.items(), key=lambda x: -x[1])[:limit]

    print(f"\n🏆 累计账单金额 TOP {limit} 客户：")
    print("─" * 40)
    for i, (client, amount) in enumerate(ranked, 1):
        print(f"  {i}. {client:<18} ¥ {amount:>10,.2f}")
    print("─" * 40)
    return ranked

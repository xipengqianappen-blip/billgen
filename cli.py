"""
cli.py — BillGen 命令行入口
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from billgen import (
    init_db,
    create_client, list_clients,
    create_bill, list_bills, update_bill_status, delete_bill,
    add_bill_item, get_bill_items, get_bill_total,
    export_bill_docx, export_summary_docx,
    check_overdue, receivables_by_client, monthly_income_summary, top_clients,
)

HELP = """
╔══════════════════════════════════════════════════════╗
║           BillGen — 财务对账单生成器                 ║
╚══════════════════════════════════════════════════════╝

用法: python cli.py <命令> [参数]

初始化:
  init                              初始化数据库

客户管理:
  client add <名称> [邮箱] [地址]
  client list

账单管理:
  bill add <客户名> <账单号> <开票日期> <到期日期> [备注]
  bill list [客户名] [状态: unpaid/paid/overdue]
  bill status <账单号> <状态>
  bill delete <账单号>

条目管理:
  item add <账单号> <描述> <数量> <单价>
  item list <账单号>

导出:
  export bill <账单号>              导出单张对账单 DOCX
  export summary [客户名] [状态]    导出汇总报告 DOCX

统计:
  stats overdue                     检测并更新逾期账单
  stats receivables                 客户未收款汇总
  stats monthly [年份]              月度收款统计
  stats top [数量]                  累计金额 TOP 客户
"""


def cmd_client(args):
    if not args:
        print("❌ 缺少子命令: add / list"); return
    sub = args[0]
    if sub == "add":
        if len(args) < 2:
            print("用法: client add <名称> [邮箱] [地址]"); return
        create_client(args[1], args[2] if len(args) > 2 else "", args[3] if len(args) > 3 else "")
    elif sub == "list":
        clients = list_clients()
        if not clients:
            print("📭 暂无客户。"); return
        print(f"\n  {'ID':<5} {'名称':<16} {'邮箱':<24} 地址")
        print("  " + "─" * 60)
        for c in clients:
            print(f"  {c['id']:<5} {c['name']:<16} {c['email'] or '—':<24} {c['address'] or '—'}")
    else:
        print(f"❌ 未知子命令: {sub}")


def cmd_bill(args):
    if not args:
        print("❌ 缺少子命令: add / list / status / delete"); return
    sub = args[0]
    if sub == "add":
        if len(args) < 5:
            print("用法: bill add <客户名> <账单号> <开票日期> <到期日期> [备注]"); return
        create_bill(args[1], args[2], args[3], args[4], args[5] if len(args) > 5 else "")
    elif sub == "list":
        client = args[1] if len(args) > 1 else None
        status = args[2] if len(args) > 2 else None
        bills = list_bills(client, status)
        if not bills:
            print("📭 无账单。"); return
        print(f"\n  {'账单号':<14} {'客户':<14} {'开票日期':<12} {'到期日期':<12} {'状态':<10} {'合计':>10}")
        print("  " + "─" * 74)
        for b in bills:
            total = get_bill_total(b["bill_no"])
            print(f"  {b['bill_no']:<14} {b['client_name']:<14} {b['issue_date']:<12} {b['due_date']:<12} {b['status']:<10} {total:>10,.2f}")
    elif sub == "status":
        if len(args) < 3:
            print("用法: bill status <账单号> <状态>"); return
        update_bill_status(args[1], args[2])
    elif sub == "delete":
        if len(args) < 2:
            print("用法: bill delete <账单号>"); return
        delete_bill(args[1])
    else:
        print(f"❌ 未知子命令: {sub}")


def cmd_item(args):
    if not args:
        print("❌ 缺少子命令: add / list"); return
    sub = args[0]
    if sub == "add":
        if len(args) < 5:
            print("用法: item add <账单号> <描述> <数量> <单价>"); return
        add_bill_item(args[1], args[2], float(args[3]), float(args[4]))
    elif sub == "list":
        if len(args) < 2:
            print("用法: item list <账单号>"); return
        items = get_bill_items(args[1])
        if not items:
            print("📭 该账单暂无条目。"); return
        print(f"\n  {'描述':<20} {'数量':>6} {'单价':>10} {'小计':>10}")
        print("  " + "─" * 50)
        for it in items:
            print(f"  {it['description']:<20} {it['quantity']:>6} {it['unit_price']:>10.2f} {it['amount']:>10.2f}")
        print("  " + "─" * 50)
        print(f"  {'合计':<20} {'':>6} {'':>10} {get_bill_total(args[1]):>10.2f}")
    else:
        print(f"❌ 未知子命令: {sub}")


def cmd_export(args):
    if not args:
        print("❌ 缺少子命令: bill / summary"); return
    sub = args[0]
    if sub == "bill":
        if len(args) < 2:
            print("用法: export bill <账单号>"); return
        export_bill_docx(args[1])
    elif sub == "summary":
        client = args[1] if len(args) > 1 else None
        status = args[2] if len(args) > 2 else None
        export_summary_docx(client, status)
    else:
        print(f"❌ 未知子命令: {sub}")


def cmd_stats(args):
    if not args:
        print("❌ 缺少子命令: overdue / receivables / monthly / top"); return
    sub = args[0]
    if sub == "overdue":
        check_overdue()
    elif sub == "receivables":
        receivables_by_client()
    elif sub == "monthly":
        year = int(args[1]) if len(args) > 1 else None
        monthly_income_summary(year)
    elif sub == "top":
        limit = int(args[1]) if len(args) > 1 else 5
        top_clients(limit)
    else:
        print(f"❌ 未知子命令: {sub}")


def main():
    if len(sys.argv) < 2:
        print(HELP); return
    cmd = sys.argv[1]
    args = sys.argv[2:]
    if cmd == "init":           init_db()
    elif cmd == "client":       cmd_client(args)
    elif cmd == "bill":         cmd_bill(args)
    elif cmd == "item":         cmd_item(args)
    elif cmd == "export":       cmd_export(args)
    elif cmd == "stats":        cmd_stats(args)
    else:
        print(f"❌ 未知命令: {cmd}")
        print(HELP)


if __name__ == "__main__":
    main()

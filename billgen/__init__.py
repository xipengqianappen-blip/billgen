"""
BillGen — 财务对账单生成器
"""
from .db import init_db
from .models import (
    create_client, list_clients, get_client_by_name, get_client_by_id,
    create_bill, get_bill, list_bills, update_bill_status, delete_bill,
    add_bill_item, get_bill_items, get_bill_total,
)
from .exporter import export_bill_docx, export_summary_docx
from .stats import check_overdue, receivables_by_client, monthly_income_summary, top_clients

__all__ = [
    "init_db",
    "create_client", "list_clients", "get_client_by_name", "get_client_by_id",
    "create_bill", "get_bill", "list_bills", "update_bill_status", "delete_bill",
    "add_bill_item", "get_bill_items", "get_bill_total",
    "export_bill_docx", "export_summary_docx",
    "check_overdue", "receivables_by_client", "monthly_income_summary", "top_clients",
]

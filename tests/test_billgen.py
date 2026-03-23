"""
tests/test_billgen.py
单元测试套件 — 覆盖客户、账单、条目、导出核心功能
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
from billgen import (
    init_db,
    create_client, list_clients, get_client_by_name,
    create_bill, get_bill, list_bills, update_bill_status,
    add_bill_item, get_bill_items, get_bill_total,
)


class TestClients(unittest.TestCase):

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()

    def test_create_and_get_client(self):
        create_client("测试客户", "test@example.com", "北京市朝阳区")
        client = get_client_by_name("测试客户")
        self.assertIsNotNone(client)
        self.assertEqual(client["email"], "test@example.com")

    def test_list_clients(self):
        create_client("客户A")
        create_client("客户B")
        clients = list_clients()
        names = [c["name"] for c in clients]
        self.assertIn("客户A", names)
        self.assertIn("客户B", names)

    def test_duplicate_client_no_crash(self):
        create_client("重复客户")
        create_client("重复客户")  # 不应崩溃
        clients = [c for c in list_clients() if c["name"] == "重复客户"]
        self.assertEqual(len(clients), 1)


class TestBills(unittest.TestCase):

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        create_client("账单测试客户", "bill@test.com")

    def test_create_bill(self):
        result = create_bill("账单测试客户", "TEST-001", "2025-03-01", "2025-03-31")
        self.assertEqual(result, "TEST-001")
        bill = get_bill("TEST-001")
        self.assertIsNotNone(bill)
        self.assertEqual(bill["status"], "unpaid")

    def test_create_bill_nonexistent_client(self):
        result = create_bill("不存在的客户", "TEST-002", "2025-03-01", "2025-03-31")
        self.assertIsNone(result)

    def test_update_bill_status(self):
        create_bill("账单测试客户", "TEST-003", "2025-03-01", "2025-03-31")
        update_bill_status("TEST-003", "paid")
        bill = get_bill("TEST-003")
        self.assertEqual(bill["status"], "paid")

    def test_list_bills_by_status(self):
        create_bill("账单测试客户", "TEST-004", "2025-03-01", "2025-03-31")
        create_bill("账单测试客户", "TEST-005", "2025-03-01", "2025-03-31")
        update_bill_status("TEST-005", "paid")
        unpaid = list_bills(status="unpaid")
        paid   = list_bills(status="paid")
        unpaid_nos = [b["bill_no"] for b in unpaid]
        paid_nos   = [b["bill_no"] for b in paid]
        self.assertIn("TEST-004", unpaid_nos)
        self.assertIn("TEST-005", paid_nos)


class TestBillItems(unittest.TestCase):

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        create_client("条目测试客户")
        create_bill("条目测试客户", "ITEM-001", "2025-03-01", "2025-03-31")

    def test_item_amount_calculation(self):
        """
        Bug 1: 条目金额应为 quantity * unit_price，当前用了加法。
        修复后此测试才能通过。
        """
        add_bill_item("ITEM-001", "技术服务费", 3, 5000)
        items = get_bill_items("ITEM-001")
        self.assertEqual(len(items), 1)
        self.assertAlmostEqual(items[0]["amount"], 15000.0, places=2,
                               msg="Bug 1: 条目金额应为 quantity * unit_price = 15000，而非 3 + 5000 = 5003")

    def test_bill_total_uses_amount(self):
        """
        Bug 2: 合计应累加每条目的 amount，当前累加的是 unit_price。
        修复后此测试才能通过。
        """
        add_bill_item("ITEM-001", "服务A", 2, 1000)
        add_bill_item("ITEM-001", "服务B", 3, 500)
        total = get_bill_total("ITEM-001")
        # 修复 Bug 1 后: 服务A=2000, 服务B=1500, 合计=3500
        # Bug 2 存在时返回: 1000 + 500 = 1500（只累加 unit_price）
        self.assertAlmostEqual(total, 3500.0, places=2,
                               msg="Bug 2: 合计应累加 amount 字段，而非 unit_price")

    def test_multiple_items(self):
        add_bill_item("ITEM-001", "条目1", 1, 100)
        add_bill_item("ITEM-001", "条目2", 1, 200)
        add_bill_item("ITEM-001", "条目3", 1, 300)
        items = get_bill_items("ITEM-001")
        self.assertEqual(len(items), 3)

    def test_item_on_nonexistent_bill(self):
        add_bill_item("NOTEXIST-999", "测试条目", 1, 100)  # 不应崩溃
        items = get_bill_items("NOTEXIST-999")
        self.assertEqual(items, [])


class TestExport(unittest.TestCase):

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        create_client("导出测试客户", "export@test.com", "上海市浦东新区")
        create_bill("导出测试客户", "EXPORT-001", "2025-03-01", "2025-03-31", "测试导出")
        add_bill_item("EXPORT-001", "咨询服务费", 2, 3000)
        add_bill_item("EXPORT-001", "报告撰写费", 1, 1500)

    def test_export_bill_docx_creates_file(self):
        """
        Bug 3: 合并单元格方向错误，export_bill_docx 会抛出异常导致文件无法生成。
        修复后此测试才能通过。
        """
        from billgen.exporter import export_bill_docx
        import billgen.exporter as exp_mod
        import tempfile
        exp_mod.OUTPUT_DIR = tempfile.mkdtemp()

        try:
            result = exp_bill = export_bill_docx("EXPORT-001")
            self.assertIsNotNone(result, "Bug 3: 导出返回 None，文件未生成")
            self.assertTrue(os.path.exists(result), "Bug 3: 导出文件不存在")
        except Exception as e:
            self.fail(f"Bug 3: export_bill_docx 抛出异常: {e}")


if __name__ == "__main__":
    print("🧪 运行 BillGen 测试套件...\n")
    unittest.main(verbosity=2)

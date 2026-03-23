"""
Bug 2 测试: 账单合计金额与各条目小计之和不符

问题: sum(item["unit_price"] for item in items) (错误)
修复: sum(item["amount"] for item in items) (正确)
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
from billgen import (
    init_db,
    create_client,
    create_bill,
    add_bill_item,
    get_bill_total,
)


class TestBug2BillTotalCalculation(unittest.TestCase):
    """测试 Bug 2: 账单合计应累加条目的 amount 字段"""

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        create_client("测试客户")
        create_bill("测试客户", "TEST-BILL-001", "2025-03-01", "2025-03-31")

    def test_bill_total_uses_amount_not_unit_price(self):
        """
        Bug 2: 合计应累加每条目的 amount，而非 unit_price
        
        错误代码: return sum(item["unit_price"] for item in items)
        正确代码: return sum(item["amount"] for item in items)
        
        例如: 
        - 条目1: 数量=2, 单价=1000, 小计=2000
        - 条目2: 数量=3, 单价=500, 小计=1500
        
        - 错误结果: 1000 + 500 = 1500 (只累加单价)
        - 正确结果: 2000 + 1500 = 3500 (累加小计)
        """
        add_bill_item("TEST-BILL-001", "服务A", 2, 1000)  # amount = 2000
        add_bill_item("TEST-BILL-001", "服务B", 3, 500)   # amount = 1500
        
        total = get_bill_total("TEST-BILL-001")
        
        # 修复后应为 3500.0，修复前错误值为 1500.0
        self.assertAlmostEqual(
            total, 
            3500.0, 
            places=2,
            msg="Bug 2: 合计应累加 amount 字段 (2000+1500=3500)，而非 unit_price (1000+500=1500)"
        )

    def test_bill_total_single_item(self):
        """测试单条目的账单合计"""
        add_bill_item("TEST-BILL-001", "服务费", 5, 1000)  # amount = 5000
        
        total = get_bill_total("TEST-BILL-001")
        self.assertAlmostEqual(total, 5000.0, places=2)

    def test_bill_total_multiple_items(self):
        """测试多条目的账单合计"""
        add_bill_item("TEST-BILL-001", "服务A", 1, 100)   # amount = 100
        add_bill_item("TEST-BILL-001", "服务B", 2, 200)   # amount = 400
        add_bill_item("TEST-BILL-001", "服务C", 3, 300)   # amount = 900
        
        total = get_bill_total("TEST-BILL-001")
        # 合计: 100 + 400 + 900 = 1400
        self.assertAlmostEqual(total, 1400.0, places=2)

    def test_bill_total_empty_items(self):
        """测试无条目的账单合计应为 0"""
        total = get_bill_total("TEST-BILL-001")
        self.assertAlmostEqual(total, 0.0, places=2)


if __name__ == "__main__":
    print("🧪 运行 Bug 2 测试: 账单合计金额计算...\n")
    unittest.main(verbosity=2)

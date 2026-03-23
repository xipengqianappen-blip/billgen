"""
Bug 1 测试: 添加账单条目时小计金额计算错误

问题: amount = quantity + unit_price (错误)
修复: amount = quantity * unit_price (正确)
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
    get_bill_items,
)


class TestBug1ItemAmountCalculation(unittest.TestCase):
    """测试 Bug 1: 条目金额计算应为 quantity * unit_price"""

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        create_client("测试客户")
        create_bill("测试客户", "TEST-BILL-001", "2025-03-01", "2025-03-31")

    def test_item_amount_is_multiplication_not_addition(self):
        """
        Bug 1: 条目金额应为 quantity * unit_price
        
        错误代码: amount = quantity + unit_price
        正确代码: amount = quantity * unit_price
        
        例如: 数量=3, 单价=5000
        - 错误结果: 3 + 5000 = 5003
        - 正确结果: 3 * 5000 = 15000
        """
        add_bill_item("TEST-BILL-001", "技术服务费", 3, 5000)
        items = get_bill_items("TEST-BILL-001")
        
        self.assertEqual(len(items), 1)
        # 修复后应为 15000.0，修复前错误值为 5003.0
        self.assertAlmostEqual(
            items[0]["amount"], 
            15000.0, 
            places=2,
            msg="Bug 1: 条目金额应为 quantity * unit_price = 15000，而非 3 + 5000 = 5003"
        )

    def test_item_amount_with_decimal(self):
        """测试小数金额计算"""
        add_bill_item("TEST-BILL-001", "服务费", 2.5, 1000.5)
        items = get_bill_items("TEST-BILL-001")
        
        self.assertEqual(len(items), 1)
        # 2.5 * 1000.5 = 2501.25
        self.assertAlmostEqual(
            items[0]["amount"], 
            2501.25, 
            places=2,
            msg="小数金额计算错误"
        )

    def test_multiple_items_amount(self):
        """测试多个条目的金额计算"""
        add_bill_item("TEST-BILL-001", "服务A", 2, 1000)  # 应为 2000
        add_bill_item("TEST-BILL-001", "服务B", 3, 500)   # 应为 1500
        
        items = get_bill_items("TEST-BILL-001")
        self.assertEqual(len(items), 2)
        
        # 第一个条目: 2 * 1000 = 2000
        self.assertAlmostEqual(items[0]["amount"], 2000.0, places=2)
        # 第二个条目: 3 * 500 = 1500
        self.assertAlmostEqual(items[1]["amount"], 1500.0, places=2)


if __name__ == "__main__":
    print("🧪 运行 Bug 1 测试: 条目金额计算...\n")
    unittest.main(verbosity=2)

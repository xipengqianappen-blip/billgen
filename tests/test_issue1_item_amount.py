"""
测试问题1: 添加账单条目时，小计金额计算结果错误

问题描述:
  add_bill_item 函数中 amount 计算使用了加法 (quantity + unit_price)，
  正确应为乘法 (quantity * unit_price)。

修复位置: billgen/models.py -> add_bill_item()
"""

import os
import sys
import tempfile
import unittest

_tmp_dir = tempfile.mkdtemp()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
_db_mod.DB_PATH = os.path.join(_tmp_dir, "test_issue1.db")

from billgen import (
    init_db,
    create_client,
    create_bill,
    add_bill_item,
    get_bill_items,
)


class TestIssue1ItemAmountCalculation(unittest.TestCase):
    """测试条目小计金额计算是否正确"""

    def setUp(self):
        init_db()
        create_client("测试客户A")
        create_bill("测试客户A", "BILL-001", "2025-03-01", "2025-03-31")

    def test_single_item_amount(self):
        """单条目: 小计应为 quantity * unit_price"""
        add_bill_item("BILL-001", "技术服务费", 3, 5000)
        items = get_bill_items("BILL-001")

        self.assertEqual(len(items), 1)
        self.assertAlmostEqual(
            items[0]["amount"],
            15000.0,
            places=2,
            msg="小计应为 3 * 5000 = 15000，而非 3 + 5000 = 5003"
        )

    def test_decimal_quantity(self):
        """小数数量: 小计计算应正确"""
        add_bill_item("BILL-001", "咨询服务", 2.5, 800)
        items = get_bill_items("BILL-001")

        self.assertAlmostEqual(
            items[0]["amount"],
            2000.0,
            places=2,
            msg="小计应为 2.5 * 800 = 2000"
        )

    def test_decimal_unit_price(self):
        """小数单价: 小计计算应正确"""
        add_bill_item("BILL-001", "材料费", 10, 123.45)
        items = get_bill_items("BILL-001")

        self.assertAlmostEqual(
            items[0]["amount"],
            1234.5,
            places=2,
            msg="小计应为 10 * 123.45 = 1234.5"
        )

    def test_multiple_items_amounts(self):
        """多条目: 每条目小计应独立正确计算"""
        add_bill_item("BILL-001", "服务A", 2, 1000)
        add_bill_item("BILL-001", "服务B", 3, 500)
        add_bill_item("BILL-001", "服务C", 1, 200)

        items = get_bill_items("BILL-001")
        self.assertEqual(len(items), 3)

        expected_amounts = [2000.0, 1500.0, 200.0]
        for item, expected in zip(items, expected_amounts):
            self.assertAlmostEqual(
                item["amount"],
                expected,
                places=2,
                msg=f"条目 '{item['description']}' 小计应为 {expected}"
            )


if __name__ == "__main__":
    print("=" * 60)
    print("测试问题1: 添加账单条目时，小计金额计算结果错误")
    print("=" * 60)
    unittest.main(verbosity=2)

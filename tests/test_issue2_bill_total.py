"""
测试问题2: 账单合计金额与各条目小计之和不符

问题描述:
  get_bill_total 函数中合计金额累加的是 unit_price 字段，
  正确应累加 amount 字段。

修复位置: billgen/models.py -> get_bill_total()
"""

import os
import sys
import tempfile
import unittest

_tmp_dir = tempfile.mkdtemp()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
_db_mod.DB_PATH = os.path.join(_tmp_dir, "test_issue2.db")

from billgen import (
    init_db,
    create_client,
    create_bill,
    add_bill_item,
    get_bill_total,
)


class TestIssue2BillTotalCalculation(unittest.TestCase):
    """测试账单合计金额计算是否正确"""

    def setUp(self):
        init_db()
        create_client("测试客户B")
        create_bill("测试客户B", "BILL-002", "2025-03-01", "2025-03-31")

    def test_single_item_total(self):
        """单条目: 合计应等于该条目小计"""
        add_bill_item("BILL-002", "服务费", 2, 1000)
        total = get_bill_total("BILL-002")

        self.assertAlmostEqual(
            total,
            2000.0,
            places=2,
            msg="单条目合计应为 2 * 1000 = 2000"
        )

    def test_multiple_items_total(self):
        """多条目: 合计应等于各条目小计之和"""
        add_bill_item("BILL-002", "服务A", 2, 1000)
        add_bill_item("BILL-002", "服务B", 3, 500)

        total = get_bill_total("BILL-002")

        self.assertAlmostEqual(
            total,
            3500.0,
            places=2,
            msg="合计应为 2000 + 1500 = 3500，而非 1000 + 500 = 1500"
        )

    def test_various_prices_total(self):
        """不同单价条目: 合计应正确累加 amount"""
        add_bill_item("BILL-002", "项目1", 1, 100)
        add_bill_item("BILL-002", "项目2", 2, 200)
        add_bill_item("BILL-002", "项目3", 3, 300)
        add_bill_item("BILL-002", "项目4", 4, 400)

        total = get_bill_total("BILL-002")

        expected = 100 + 400 + 900 + 1600
        self.assertAlmostEqual(
            total,
            expected,
            places=2,
            msg=f"合计应为 {expected}"
        )

    def test_empty_bill_total(self):
        """空账单: 合计应为 0"""
        create_bill("测试客户B", "BILL-EMPTY", "2025-03-01", "2025-03-31")
        total = get_bill_total("BILL-EMPTY")

        self.assertAlmostEqual(
            total,
            0.0,
            places=2,
            msg="空账单合计应为 0"
        )

    def test_decimal_amounts_total(self):
        """小数金额: 合计应正确累加"""
        add_bill_item("BILL-002", "服务X", 1.5, 333.33)
        add_bill_item("BILL-002", "服务Y", 2.5, 666.66)

        total = get_bill_total("BILL-002")

        expected = 1.5 * 333.33 + 2.5 * 666.66
        self.assertAlmostEqual(
            total,
            expected,
            places=2,
            msg="小数金额合计应正确"
        )


if __name__ == "__main__":
    print("=" * 60)
    print("测试问题2: 账单合计金额与各条目小计之和不符")
    print("=" * 60)
    unittest.main(verbosity=2)

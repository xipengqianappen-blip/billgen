"""
测试问题4: 月度收款统计中，部分账单被归入错误的月份

问题描述:
  monthly_income_summary 函数中使用 created_at（创建时间）分组，
  导致跨月创建的账单被归入错误的月份，
  正确应使用 issue_date（开票日期）分组。

修复位置: billgen/stats.py -> monthly_income_summary()
"""

import os
import sys
import tempfile
import unittest
from io import StringIO

_tmp_dir = tempfile.mkdtemp()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
_db_mod.DB_PATH = os.path.join(_tmp_dir, "test_issue4.db")

from billgen import (
    init_db,
    create_client,
    create_bill,
    add_bill_item,
    update_bill_status,
)


class TestIssue4MonthlyStats(unittest.TestCase):
    """测试月度收款统计按开票日期分组"""

    def setUp(self):
        init_db()
        create_client("统计测试客户")

    def test_bills_grouped_by_issue_date(self):
        """账单应按开票日期(issue_date)分组，而非创建时间(created_at)"""
        create_bill("统计测试客户", "BILL-JAN", "2025-01-15", "2025-02-15")
        create_bill("统计测试客户", "BILL-FEB", "2025-02-15", "2025-03-15")

        add_bill_item("BILL-JAN", "服务费", 1, 1000)
        add_bill_item("BILL-FEB", "服务费", 1, 2000)

        update_bill_status("BILL-JAN", "paid")
        update_bill_status("BILL-FEB", "paid")

        from billgen.stats import monthly_income_summary

        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output

        monthly_income_summary(2025)

        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        self.assertIn("2025-01", output, "应包含 2025-01 月份统计")
        self.assertIn("2025-02", output, "应包含 2025-02 月份统计")

    def test_cross_month_bills(self):
        """跨月账单应按开票日期归入正确月份"""
        create_bill("统计测试客户", "CROSS-001", "2025-03-31", "2025-04-15")
        create_bill("统计测试客户", "CROSS-002", "2025-04-01", "2025-04-30")

        add_bill_item("CROSS-001", "三月服务", 1, 3000)
        add_bill_item("CROSS-002", "四月服务", 1, 4000)

        update_bill_status("CROSS-001", "paid")
        update_bill_status("CROSS-002", "paid")

        from billgen.stats import monthly_income_summary

        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output

        monthly_income_summary(2025)

        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        self.assertIn("2025-03", output, "三月账单应归入 2025-03")
        self.assertIn("2025-04", output, "四月账单应归入 2025-04")

    def test_only_paid_bills_included(self):
        """只有已付款账单应纳入统计"""
        create_bill("统计测试客户", "PAID-001", "2025-05-01", "2025-05-31")
        create_bill("统计测试客户", "UNPAID-001", "2025-05-01", "2025-05-31")

        add_bill_item("PAID-001", "已付款服务", 1, 5000)
        add_bill_item("UNPAID-001", "未付款服务", 1, 6000)

        update_bill_status("PAID-001", "paid")

        from billgen.stats import monthly_income_summary

        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output

        monthly_income_summary(2025)

        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        self.assertIn("2025-05", output, "五月应有统计")

    def test_year_filter(self):
        """年份筛选应正确过滤"""
        create_bill("统计测试客户", "BILL-2024", "2024-12-01", "2024-12-31")
        create_bill("统计测试客户", "BILL-2025", "2025-12-01", "2025-12-31")

        add_bill_item("BILL-2024", "2024服务", 1, 1000)
        add_bill_item("BILL-2025", "2025服务", 1, 2000)

        update_bill_status("BILL-2024", "paid")
        update_bill_status("BILL-2025", "paid")

        from billgen.stats import monthly_income_summary

        import io
        import sys

        captured_2024 = io.StringIO()
        sys.stdout = captured_2024
        monthly_income_summary(2024)
        sys.stdout = sys.__stdout__
        output_2024 = captured_2024.getvalue()

        captured_2025 = io.StringIO()
        sys.stdout = captured_2025
        monthly_income_summary(2025)
        sys.stdout = sys.__stdout__
        output_2025 = captured_2025.getvalue()

        self.assertIn("2024-12", output_2024, "2024年统计应包含 2024-12")
        self.assertNotIn("2025-12", output_2024, "2024年统计不应包含 2025-12")
        self.assertIn("2025-12", output_2025, "2025年统计应包含 2025-12")


if __name__ == "__main__":
    print("=" * 60)
    print("测试问题4: 月度收款统计中，部分账单被归入错误的月份")
    print("=" * 60)
    unittest.main(verbosity=2)

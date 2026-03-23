"""
Bug 4 测试: 月度收款统计中，部分账单被归入错误的月份

问题: 使用 created_at (创建时间) 分组
修复: 使用 issue_date (开票日期) 分组
"""

import os
import sys
import tempfile
import unittest
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
from billgen import (
    init_db,
    create_client,
    create_bill,
    add_bill_item,
    update_bill_status,
)
from billgen.stats import monthly_income_summary


class TestBug4MonthlySummary(unittest.TestCase):
    """测试 Bug 4: 月度统计应按开票日期 issue_date 而非创建时间 created_at 分组"""

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        
        # 创建客户
        create_client("月度测试客户")

    def test_monthly_summary_uses_issue_date_not_created_at(self):
        """
        Bug 4: 月度统计使用 created_at 而非 issue_date 导致账单归入错误月份
        
        错误代码: strftime('%Y-%m', b.created_at)
        正确代码: strftime('%Y-%m', b.issue_date)
        
        场景: 一张 2025-01 开票的账单，在 2025-02 创建
        - 错误结果: 归入 2025-02 (按创建时间)
        - 正确结果: 归入 2025-01 (按开票日期)
        """
        # 创建开票日期为 2025-01 的账单
        create_bill("月度测试客户", "JAN-001", "2025-01-15", "2025-02-15")
        add_bill_item("JAN-001", "服务", 1, 1000)
        update_bill_status("JAN-001", "paid")
        
        # 创建开票日期为 2025-02 的账单
        create_bill("月度测试客户", "FEB-001", "2025-02-15", "2025-03-15")
        add_bill_item("FEB-001", "服务", 1, 2000)
        update_bill_status("FEB-001", "paid")
        
        # 捕获输出
        captured_output = StringIO()
        import sys
        old_stdout = sys.stdout
        sys.stdout = captured_output
        
        try:
            monthly_income_summary(year=2025)
        finally:
            sys.stdout = old_stdout
        
        output = captured_output.getvalue()
        
        # 验证输出中包含 2025-01 和 2025-02
        self.assertIn("2025-01", output, "月度统计应包含 2025-01 月份")
        self.assertIn("2025-02", output, "月度统计应包含 2025-02 月份")
        
        # 验证 2025-01 的金额为 1000
        self.assertIn("1,000.00", output)
        # 验证 2025-02 的金额为 2000
        self.assertIn("2,000.00", output)

    def test_monthly_summary_correct_year_filter(self):
        """测试年度过滤正确使用 issue_date"""
        # 创建 2024 年开票的账单
        create_bill("月度测试客户", "2024-001", "2024-12-15", "2025-01-15")
        add_bill_item("2024-001", "服务", 1, 5000)
        update_bill_status("2024-001", "paid")
        
        # 创建 2025 年开票的账单
        create_bill("月度测试客户", "2025-001", "2025-01-15", "2025-02-15")
        add_bill_item("2025-001", "服务", 1, 3000)
        update_bill_status("2025-001", "paid")
        
        # 捕获输出
        captured_output = StringIO()
        import sys
        old_stdout = sys.stdout
        sys.stdout = captured_output
        
        try:
            monthly_income_summary(year=2025)
        finally:
            sys.stdout = old_stdout
        
        output = captured_output.getvalue()
        
        # 应只显示 2025 年的账单
        self.assertIn("2025-01", output)
        self.assertIn("3,000.00", output)
        # 不应显示 2024 年的账单
        self.assertNotIn("2024-12", output)

    def test_monthly_summary_no_paid_bills(self):
        """测试没有已付款账单的情况"""
        # 创建未付款账单
        create_bill("月度测试客户", "UNPAID-001", "2025-01-15", "2025-02-15")
        add_bill_item("UNPAID-001", "服务", 1, 1000)
        # 不更新状态，保持 unpaid
        
        # 捕获输出
        captured_output = StringIO()
        import sys
        old_stdout = sys.stdout
        sys.stdout = captured_output
        
        try:
            monthly_income_summary(year=2025)
        finally:
            sys.stdout = old_stdout
        
        output = captured_output.getvalue()
        
        # 应显示无已付款账单
        self.assertIn("暂无已付款账单", output)


if __name__ == "__main__":
    print("🧪 运行 Bug 4 测试: 月度收款统计...\n")
    unittest.main(verbosity=2)

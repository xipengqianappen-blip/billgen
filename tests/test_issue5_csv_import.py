"""
测试问题5: 导入含中文内容的 CSV 文件时出现乱码或 UnicodeDecodeError 报错

问题描述:
  import_from_csv 函数中打开 CSV 文件时未指定编码，
  导致中文内容乱码或抛出 UnicodeDecodeError，
  正确应使用 encoding="utf-8-sig" 支持中文和 BOM 头。

修复位置: scripts/import_bills.py -> import_from_csv()
"""

import os
import sys
import tempfile
import unittest

_tmp_dir = tempfile.mkdtemp()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
_db_mod.DB_PATH = os.path.join(_tmp_dir, "test_issue5.db")


class TestIssue5CsvImport(unittest.TestCase):
    """测试 CSV 导入功能，特别是中文编码处理"""

    def setUp(self):
        self.test_csv_dir = tempfile.mkdtemp()
        from billgen import init_db
        init_db()

    def _create_csv_file(self, filename, content):
        """辅助方法：创建 CSV 测试文件"""
        filepath = os.path.join(self.test_csv_dir, filename)
        with open(filepath, "w", encoding="utf-8-sig") as f:
            f.write(content)
        return filepath

    def test_import_chinese_content(self):
        """导入含中文的 CSV 文件应成功"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
张三科技有限公司,BILL-CN-001,2025-03-01,2025-03-31,技术开发服务费,1,15000,Q1项目
李四贸易公司,BILL-CN-002,2025-03-05,2025-04-05,产品设计费,2,3000,
"""
        filepath = self._create_csv_file("chinese.csv", csv_content)

        from scripts.import_bills import import_from_csv
        import_from_csv(filepath)

        from billgen import get_client_by_name, get_bill, get_bill_items

        client = get_client_by_name("张三科技有限公司")
        self.assertIsNotNone(client, "中文客户名应正确导入")

        bill = get_bill("BILL-CN-001")
        self.assertIsNotNone(bill, "账单应正确导入")

        items = get_bill_items("BILL-CN-001")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["description"], "技术开发服务费")

    def test_import_utf8_with_bom(self):
        """导入带 BOM 的 UTF-8 CSV 文件应成功"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
王五咨询集团,BILL-BOM-001,2025-03-10,2025-03-25,管理咨询服务,5,2000,月度咨询
"""
        filepath = os.path.join(self.test_csv_dir, "bom.csv")
        with open(filepath, "w", encoding="utf-8-sig") as f:
            f.write(csv_content)

        from scripts.import_bills import import_from_csv
        import_from_csv(filepath)

        from billgen import get_client_by_name
        client = get_client_by_name("王五咨询集团")
        self.assertIsNotNone(client, "带 BOM 的 CSV 应正确导入")

    def test_import_mixed_content(self):
        """导入中英文混合内容的 CSV 文件应成功"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
ABC公司,BILL-MIX-001,2025-03-01,2025-03-31,IT Consulting Service,1,5000,Project Alpha
XYZ科技,BILL-MIX-002,2025-03-05,2025-04-05,软件开发服务,2,8000,Beta版本
"""
        filepath = self._create_csv_file("mixed.csv", csv_content)

        from scripts.import_bills import import_from_csv
        import_from_csv(filepath)

        from billgen import get_client_by_name, get_bill_items

        client1 = get_client_by_name("ABC公司")
        self.assertIsNotNone(client1)

        client2 = get_client_by_name("XYZ科技")
        self.assertIsNotNone(client2)

        items = get_bill_items("BILL-MIX-001")
        self.assertEqual(items[0]["description"], "IT Consulting Service")

        items2 = get_bill_items("BILL-MIX-002")
        self.assertEqual(items2[0]["description"], "软件开发服务")

    def test_import_special_characters(self):
        """导入含特殊字符的 CSV 文件应成功"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
测试公司（北京）,BILL-SPEC-001,2025-03-01,2025-03-31,服务费【第一季度】,1,1000,备注：含税
"""
        filepath = self._create_csv_file("special.csv", csv_content)

        from scripts.import_bills import import_from_csv
        import_from_csv(filepath)

        from billgen import get_client_by_name, get_bill_items

        client = get_client_by_name("测试公司（北京）")
        self.assertIsNotNone(client, "含特殊括号的客户名应正确导入")

        items = get_bill_items("BILL-SPEC-001")
        self.assertEqual(items[0]["description"], "服务费【第一季度】")
        self.assertEqual(items[0]["amount"], 1000.0)

    def test_import_nonexistent_file(self):
        """导入不存在的文件应优雅处理"""
        from scripts.import_bills import import_from_csv

        result = import_from_csv("/nonexistent/path/file.csv")
        self.assertIsNone(result, "导入不存在的文件应返回 None")

    def test_import_calculates_amount_correctly(self):
        """导入后条目金额应正确计算"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
计算测试公司,BILL-CALC-001,2025-03-01,2025-03-31,测试服务,3,500,
"""
        filepath = self._create_csv_file("calc.csv", csv_content)

        from scripts.import_bills import import_from_csv
        import_from_csv(filepath)

        from billgen import get_bill_items
        items = get_bill_items("BILL-CALC-001")

        self.assertEqual(len(items), 1)
        self.assertAlmostEqual(items[0]["amount"], 1500.0, places=2)


if __name__ == "__main__":
    print("=" * 60)
    print("测试问题5: 导入含中文内容的 CSV 文件时出现乱码或 UnicodeDecodeError 报错")
    print("=" * 60)
    unittest.main(verbosity=2)

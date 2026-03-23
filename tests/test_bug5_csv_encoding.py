"""
Bug 5 测试: 导入含中文内容的 CSV 文件时出现乱码或 UnicodeDecodeError 报错

问题: open(filepath, newline="") 未指定编码
修复: open(filepath, newline="", encoding="utf-8-sig")
"""

import os
import sys
import tempfile
import unittest
import csv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
from billgen import (
    init_db,
    get_client_by_name,
    get_bill,
    get_bill_items,
)
from scripts.import_bills import import_from_csv


class TestBug5CsvEncoding(unittest.TestCase):
    """测试 Bug 5: CSV 导入应正确处理中文编码"""

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        
        # 创建临时 CSV 文件目录
        self.temp_dir = tempfile.mkdtemp()

    def create_csv_file(self, filename, content, encoding="utf-8-sig"):
        """辅助方法：创建 CSV 文件"""
        filepath = os.path.join(self.temp_dir, filename)
        with open(filepath, "w", encoding=encoding, newline="") as f:
            f.write(content)
        return filepath

    def test_csv_import_with_chinese_utf8_sig(self):
        """
        Bug 5: 未指定编码导致中文 CSV 乱码或 UnicodeDecodeError
        
        错误代码: open(filepath, newline="")
        正确代码: open(filepath, newline="", encoding="utf-8-sig")
        
        utf-8-sig 编码可正确处理带 BOM 的 UTF-8 文件
        """
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
张三科技有限公司,BILL-001,2025-03-01,2025-03-31,技术开发服务费,1,15000,Q1项目
张三科技有限公司,BILL-001,2025-03-01,2025-03-31,差旅费报销,1,800,
李四贸易公司,BILL-002,2025-03-05,2025-04-05,产品设计费,2,3000,"""
        
        filepath = self.create_csv_file("chinese_utf8_sig.csv", csv_content, encoding="utf-8-sig")
        
        # 导入不应抛出异常
        try:
            import_from_csv(filepath)
        except UnicodeDecodeError as e:
            self.fail(f"Bug 5: 导入 UTF-8-SIG 编码的中文 CSV 时抛出 UnicodeDecodeError: {e}")
        
        # 验证客户正确导入（无乱码）
        client = get_client_by_name("张三科技有限公司")
        self.assertIsNotNone(client, "客户 '张三科技有限公司' 应正确导入，无乱码")
        
        client2 = get_client_by_name("李四贸易公司")
        self.assertIsNotNone(client2, "客户 '李四贸易公司' 应正确导入，无乱码")
        
        # 验证账单正确导入
        bill = get_bill("BILL-001")
        self.assertIsNotNone(bill)
        
        # 验证条目正确导入
        items = get_bill_items("BILL-001")
        self.assertEqual(len(items), 2)
        
        # 验证中文描述无乱码
        descriptions = [item["description"] for item in items]
        self.assertIn("技术开发服务费", descriptions)
        self.assertIn("差旅费报销", descriptions)

    def test_csv_import_with_chinese_utf8(self):
        """测试普通 UTF-8 编码（无 BOM）的中文 CSV"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
测试公司,BILL-003,2025-04-01,2025-04-30,咨询服务,2,5000,月度"""
        
        filepath = self.create_csv_file("chinese_utf8.csv", csv_content, encoding="utf-8")
        
        # 导入不应抛出异常
        try:
            import_from_csv(filepath)
        except UnicodeDecodeError as e:
            self.fail(f"Bug 5: 导入 UTF-8 编码的中文 CSV 时抛出 UnicodeDecodeError: {e}")
        
        # 验证客户正确导入
        client = get_client_by_name("测试公司")
        self.assertIsNotNone(client)

    def test_csv_import_with_special_characters(self):
        """测试包含特殊中文字符的 CSV"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note
北京「科技」公司,BILL-004,2025-05-01,2025-05-31,服务费【含税】,1,10000,备注①
上海企业,BILL-005,2025-05-15,2025-06-15,咨询费（月度）,2,8000,"""
        
        filepath = self.create_csv_file("special_chars.csv", csv_content, encoding="utf-8-sig")
        
        # 导入不应抛出异常
        try:
            import_from_csv(filepath)
        except UnicodeDecodeError as e:
            self.fail(f"Bug 5: 导入含特殊字符的中文 CSV 时抛出 UnicodeDecodeError: {e}")
        
        # 验证客户正确导入（无乱码）
        client = get_client_by_name("北京「科技」公司")
        self.assertIsNotNone(client, "含特殊引号的客户名应正确导入")
        
        # 验证条目描述正确导入
        items = get_bill_items("BILL-004")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["description"], "服务费【含税】")

    def test_csv_import_empty_file(self):
        """测试空 CSV 文件"""
        csv_content = """client,bill_no,issue_date,due_date,description,quantity,unit_price,note"""
        
        filepath = self.create_csv_file("empty.csv", csv_content, encoding="utf-8-sig")
        
        # 导入不应抛出异常
        try:
            import_from_csv(filepath)
        except Exception as e:
            self.fail(f"导入空 CSV 时不应抛出异常: {e}")


if __name__ == "__main__":
    print("🧪 运行 Bug 5 测试: CSV 中文编码...\n")
    unittest.main(verbosity=2)

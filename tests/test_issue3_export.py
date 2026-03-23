"""
测试问题3: 调用导出函数时抛出异常，Word 文件无法生成

问题描述:
  export_bill_docx 函数中合并单元格方向错误，
  cells[1].merge(cells[0]) 是反向合并，会抛出异常，
  正确应为 cells[0].merge(cells[3]) 正向合并。

修复位置: billgen/exporter.py -> export_bill_docx()
"""

import os
import sys
import tempfile
import unittest

_tmp_dir = tempfile.mkdtemp()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import billgen.db as _db_mod
_db_mod.DB_PATH = os.path.join(_tmp_dir, "test_issue3.db")

from billgen import (
    init_db,
    create_client,
    create_bill,
    add_bill_item,
)

import billgen.exporter as exp_mod
exp_mod.OUTPUT_DIR = tempfile.mkdtemp()


class TestIssue3ExportDocx(unittest.TestCase):
    """测试 Word 文档导出功能"""

    def setUp(self):
        init_db()
        create_client("导出测试客户", "export@test.com", "北京市朝阳区")
        create_bill("导出测试客户", "EXPORT-001", "2025-03-01", "2025-03-31", "测试导出")
        add_bill_item("EXPORT-001", "咨询服务费", 2, 3000)
        add_bill_item("EXPORT-001", "报告撰写费", 1, 1500)

    def test_export_creates_file(self):
        """导出应成功创建 Word 文件"""
        from billgen.exporter import export_bill_docx

        result = export_bill_docx("EXPORT-001")

        self.assertIsNotNone(result, "导出返回 None，文件未生成")
        self.assertTrue(os.path.exists(result), "导出文件不存在")

    def test_export_no_exception(self):
        """导出过程不应抛出异常"""
        from billgen.exporter import export_bill_docx

        try:
            result = export_bill_docx("EXPORT-001")
            self.assertIsNotNone(result)
        except Exception as e:
            self.fail(f"export_bill_docx 抛出异常: {e}")

    def test_export_nonexistent_bill(self):
        """导出不存在的账单应返回 None"""
        from billgen.exporter import export_bill_docx

        result = export_bill_docx("NOTEXIST-999")
        self.assertIsNone(result, "导出不存在的账单应返回 None")

    def test_export_single_item_bill(self):
        """单条目账单导出应成功"""
        create_bill("导出测试客户", "EXPORT-002", "2025-03-01", "2025-03-31")
        add_bill_item("EXPORT-002", "单项服务", 1, 500)

        from billgen.exporter import export_bill_docx

        result = export_bill_docx("EXPORT-002")
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists(result))

    def test_export_multiple_items_bill(self):
        """多条目账单导出应成功"""
        create_bill("导出测试客户", "EXPORT-003", "2025-03-01", "2025-03-31")
        for i in range(5):
            add_bill_item("EXPORT-003", f"服务项目{i+1}", i + 1, 100 * (i + 1))

        from billgen.exporter import export_bill_docx

        result = export_bill_docx("EXPORT-003")
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists(result))

    def test_export_summary_docx(self):
        """汇总报告导出应成功"""
        from billgen.exporter import export_summary_docx

        result = export_summary_docx()
        self.assertIsNotNone(result, "汇总报告导出返回 None")
        self.assertTrue(os.path.exists(result), "汇总报告文件不存在")


if __name__ == "__main__":
    print("=" * 60)
    print("测试问题3: 调用导出函数时抛出异常，Word 文件无法生成")
    print("=" * 60)
    unittest.main(verbosity=2)

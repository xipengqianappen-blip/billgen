"""
Bug 3 测试: 调用导出函数时抛出异常，Word 文件无法生成

问题: 合并单元格方向错误 cells[1].merge(cells[0])
修复: 从第一个单元格开始合并 cells[0].merge(cells[1])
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
)


class TestBug3ExportDocx(unittest.TestCase):
    """测试 Bug 3: 导出 Word 文档时合并单元格方向错误导致异常"""

    def setUp(self):
        # 每个测试使用独立的数据库
        _tmp_dir = tempfile.mkdtemp()
        _db_mod.DB_PATH = os.path.join(_tmp_dir, "test.db")
        init_db()
        create_client("导出测试客户", "export@test.com", "上海市浦东新区")
        create_bill("导出测试客户", "EXPORT-001", "2025-03-01", "2025-03-31", "测试导出")
        add_bill_item("EXPORT-001", "咨询服务费", 2, 3000)
        add_bill_item("EXPORT-001", "报告撰写费", 1, 1500)
        
        # 设置临时输出目录
        from billgen import exporter as exp_mod
        self.output_dir = tempfile.mkdtemp()
        exp_mod.OUTPUT_DIR = self.output_dir

    def test_export_bill_docx_creates_file_without_exception(self):
        """
        Bug 3: 合并单元格方向错误导致 export_bill_docx 抛出异常
        
        错误代码: 
            total_row.cells[1].merge(total_row.cells[0])
            total_row.cells[2].merge(total_row.cells[1])
            total_row.cells[3].merge(total_row.cells[2])
        
        正确代码:
            total_row.cells[0].merge(total_row.cells[1])
            total_row.cells[0].merge(total_row.cells[2])
            total_row.cells[0].merge(total_row.cells[3])
        
        错误会导致抛出异常，无法生成 Word 文件
        """
        from billgen.exporter import export_bill_docx
        
        try:
            result = export_bill_docx("EXPORT-001")
            
            # 验证返回文件名不为 None
            self.assertIsNotNone(
                result, 
                "Bug 3: 导出返回 None，文件未生成"
            )
            
            # 验证文件确实存在
            self.assertTrue(
                os.path.exists(result), 
                "Bug 3: 导出文件不存在"
            )
            
            # 验证文件大小大于 0
            self.assertGreater(
                os.path.getsize(result), 
                0, 
                "Bug 3: 导出文件为空"
            )
            
        except Exception as e:
            self.fail(f"Bug 3: export_bill_docx 抛出异常: {e}")

    def test_export_bill_docx_file_extension(self):
        """测试导出的文件扩展名为 .docx"""
        from billgen.exporter import export_bill_docx
        
        result = export_bill_docx("EXPORT-001")
        
        self.assertIsNotNone(result)
        self.assertTrue(result.endswith(".docx"))

    def test_export_bill_docx_filename_contains_bill_no(self):
        """测试导出的文件名包含账单编号"""
        from billgen.exporter import export_bill_docx
        
        result = export_bill_docx("EXPORT-001")
        
        self.assertIsNotNone(result)
        self.assertIn("EXPORT-001", result)


if __name__ == "__main__":
    print("🧪 运行 Bug 3 测试: Word 文档导出...\n")
    unittest.main(verbosity=2)

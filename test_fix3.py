import sys
sys.path.insert(0, '.')

# 修改 db.py 的 DB_PATH 然后再导入
import billgen.db as db_mod
import os
import tempfile

# 设置测试数据库路径
_tmp_dir = tempfile.mkdtemp()
db_mod.DB_PATH = os.path.join(_tmp_dir, 'test.db')

# 现在才能导入其他模块
from billgen.db import init_db
from billgen.models import (
    create_client,
    create_bill,
    add_bill_item,
)

# 初始化测试数据库
init_db()

# 创建测试数据
create_client('导出测试客户', 'export@test.com', '上海市浦东新区')
create_bill('导出测试客户', 'EXPORT-001', '2025-03-01', '2025-03-31', '测试导出')
add_bill_item('EXPORT-001', '咨询服务费', 2, 3000)
add_bill_item('EXPORT-001', '报告撰写费', 1, 1500)

# 测试问题3：导出 Word 文档
import importlib.util

# 手动导入 exporter 模块
exporter_spec = importlib.util.spec_from_file_location("billgen.exporter", "billgen/exporter.py")
exporter_mod = importlib.util.module_from_spec(exporter_spec)
# 设置输出目录到临时文件夹
exporter_mod.OUTPUT_DIR = tempfile.mkdtemp()
exporter_spec.loader.exec_module(exporter_mod)

try:
    result = exporter_mod.export_bill_docx("EXPORT-001")
    print(f'问题3测试 - 导出结果: {result}')
    assert result is not None, "Bug 3: 导出返回 None，文件未生成"
    assert os.path.exists(result), "Bug 3: 导出文件不存在"
    print('✅ 问题3修复验证通过！')
except Exception as e:
    print(f'❌ 问题3测试失败: {e}')
    raise

print('\n🎉 问题3修复验证通过！')

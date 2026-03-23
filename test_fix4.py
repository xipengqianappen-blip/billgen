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
    update_bill_status,
    get_bill_total,
)

# 初始化测试数据库
init_db()

# 创建测试数据 - 测试 issue_date 和 created_at 可能在不同月份的情况
create_client('月度统计客户')

# 创建两张账单，开票日期在不同月份，但假设它们在同一天创建（created_at 相同）
# 账单1: 开票日期为 2025-01-15（1月份）
create_bill('月度统计客户', 'MONTH-001', '2025-01-15', '2025-02-15')
add_bill_item('MONTH-001', '服务费', 1, 1000)
update_bill_status('MONTH-001', 'paid')

# 账单2: 开票日期为 2025-02-15（2月份）
create_bill('月度统计客户', 'MONTH-002', '2025-02-15', '2025-03-15')
add_bill_item('MONTH-002', '服务费', 1, 2000)
update_bill_status('MONTH-002', 'paid')

# 手动导入 stats 模块
import importlib.util
stats_spec = importlib.util.spec_from_file_location("billgen.stats", "billgen/stats.py")
stats_mod = importlib.util.module_from_spec(stats_spec)
stats_mod.get_connection = db_mod.get_connection
stats_spec.loader.exec_module(stats_mod)

# 捕获打印输出进行验证
import io
import contextlib

f = io.StringIO()
with contextlib.redirect_stdout(f):
    stats_mod.monthly_income_summary(2025)

output = f.getvalue()
print("月度统计输出：")
print(output)

# 验证：两张账单应该分别在不同的月份
# 修复前：由于 SQL 按 created_at 分组，两张账单会在同一月份
# 修复后：按 issue_date 分组，两张账单分别在1月和2月
if '2025-01' in output and '2025-02' in output:
    print('✅ 问题4修复验证通过！账单已按开票日期（issue_date）正确归入不同月份。')
else:
    print('❌ 问题4修复验证失败！账单未按正确日期分组。')
    # 检查每个月的账单数量
    import re
    months = re.findall(r'2025-\d{2}', output)
    print(f"找到的月份: {months}")

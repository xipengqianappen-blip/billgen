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
    get_bill_items,
    get_bill_total,
)

# 初始化测试数据库
init_db()

# 测试问题1：条目的 amount 计算
create_client('测试客户')
create_bill('测试客户', 'TEST-001', '2025-03-01', '2025-03-31')
add_bill_item('TEST-001', '技术服务费', 3, 5000)
items = get_bill_items('TEST-001')
amount = items[0]['amount']
print(f'问题1测试 - 条目金额: {amount}')
assert amount == 15000.0, f'条目的 amount 计算错误: {amount} != 15000'
print('✅ 问题1修复验证通过！')

# 测试问题2：账单合计金额
create_bill('测试客户', 'TEST-002', '2025-03-01', '2025-03-31')
add_bill_item('TEST-002', '服务A', 2, 1000)
add_bill_item('TEST-002', '服务B', 3, 500)
total = get_bill_total('TEST-002')
print(f'问题2测试 - 账单合计: {total}')
assert total == 3500.0, f'账单合计计算错误: {total} != 3500'
print('✅ 问题2修复验证通过！')

print('\n🎉 问题1和问题2修复验证全部通过！')

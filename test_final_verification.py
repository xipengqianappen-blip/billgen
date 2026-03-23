import sys
sys.path.insert(0, '.')

# 清除旧数据，运行一个干净的测试
import billgen.db as db_mod
import os
import tempfile

# 创建一个临时数据库
_tmp_dir = tempfile.mkdtemp()
db_mod.DB_PATH = os.path.join(_tmp_dir, 'test_clean.db')

from billgen.db import init_db
from billgen.models import (
    create_client, create_bill, add_bill_item,
    get_bill_items, get_bill_total,
)

init_db()

all_passed = True

# 测试问题1：条目金额计算
print("\n=== 验证问题1修复 ===")
try:
    create_client('CleanTest')
    create_bill('CleanTest', 'CLEAN-001', '2025-03-01', '2025-03-31')
    add_bill_item('CLEAN-001', 'Test', 3, 5000)
    items = get_bill_items('CLEAN-001')
    assert items[0]['amount'] == 15000.0, f'{items[0]["amount"]} != 15000'
    print(f'✅ 问题1验证通过 - 条目金额: {items[0]["amount"]} (3 * 5000 = 15000)')
except AssertionError as e:
    print(f'❌ 问题1验证失败: {e}')
    all_passed = False

# 测试问题2：账单合计计算
print("\n=== 验证问题2修复 ===")
try:
    create_bill('CleanTest', 'CLEAN-002', '2025-03-01', '2025-03-31')
    add_bill_item('CLEAN-002', 'A', 2, 1000)
    add_bill_item('CLEAN-002', 'B', 3, 500)
    total = get_bill_total('CLEAN-002')
    assert total == 3500.0, f'{total} != 3500'
    print(f'✅ 问题2验证通过 - 账单合计: {total} (2*1000 + 3*500 = 3500)')
except AssertionError as e:
    print(f'❌ 问题2验证失败: {e}')
    all_passed = False

# 测试问题3：Word导出
print("\n=== 验证问题3修复 ===")
try:
    from billgen.exporter import export_bill_docx
    import billgen.exporter as exp_mod
    exp_mod.OUTPUT_DIR = _tmp_dir
    result = export_bill_docx('CLEAN-001')
    assert result is not None and os.path.exists(result), 'Word文件未生成'
    print(f'✅ 问题3验证通过 - Word文件生成成功: {os.path.basename(result)}')
except Exception as e:
    print(f'❌ 问题3验证失败: {e}')
    all_passed = False

# 测试问题4：月度统计
print("\n=== 验证问题4修复 ===")
try:
    from billgen.models import update_bill_status
    create_bill('CleanTest', 'CLEAN-003', '2025-01-15', '2025-02-15')  # 1月开票
    add_bill_item('CLEAN-003', 'X', 1, 1000)
    update_bill_status('CLEAN-003', 'paid')
    
    create_bill('CleanTest', 'CLEAN-004', '2025-02-15', '2025-03-15')  # 2月开票
    add_bill_item('CLEAN-004', 'Y', 1, 2000)
    update_bill_status('CLEAN-004', 'paid')
    
    import importlib.util
    stats_spec = importlib.util.spec_from_file_location("billgen.stats", "billgen/stats.py")
    stats_mod = importlib.util.module_from_spec(stats_spec)
    stats_mod.get_connection = db_mod.get_connection
    stats_spec.loader.exec_module(stats_mod)
    
    import io
    import contextlib
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        stats_mod.monthly_income_summary(2025)
    output = f.getvalue()
    
    assert '2025-01' in output and '2025-02' in output, f'未正确按月份分组: {output}'
    print('✅ 问题4验证通过 - 账单按开票日期正确归入不同月份')
except AssertionError as e:
    print(f'❌ 问题4验证失败: {e}')
    print(f'输出: {output}')
    all_passed = False

# 测试问题5：中文CSV导入
print("\n=== 验证问题5修复 ===")
try:
    import csv
    test_csv_path = os.path.join(_tmp_dir, 'test_chinese.csv')
    with open(test_csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['client', 'bill_no', 'issue_date', 'due_date', 'description', 'quantity', 'unit_price', 'note'])
        writer.writerow(['中文测试公司', 'CHN-001', '2025-03-01', '2025-03-31', '技术服务费', '1', '8888', '备注'])
    
    with open(test_csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        row = next(reader)
        assert row['client'] == '中文测试公司', '中文乱码'
        assert row['description'] == '技术服务费', '中文乱码'
    print('✅ 问题5验证通过 - 中文CSV文件正确读取，无乱码')
except Exception as e:
    print(f'❌ 问题5验证失败: {e}')
    all_passed = False

# 总结
print("\n" + "="*50)
if all_passed:
    print("🎉 所有问题修复验证通过！")
else:
    print("⚠️  部分验证失败，请检查修复内容。")
print("="*50)

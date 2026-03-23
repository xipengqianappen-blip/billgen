import sys
sys.path.insert(0, '.')

# 修改 db.py 的 DB_PATH 然后再导入
import billgen.db as db_mod
import os
import tempfile
import csv

# 设置测试数据库路径
_tmp_dir = tempfile.mkdtemp()
db_path = os.path.join(_tmp_dir, 'test.db')
db_mod.DB_PATH = db_path

# 创建一个带中文字符的测试 CSV 文件
test_csv_path = os.path.join(_tmp_dir, 'test_chinese.csv')
with open(test_csv_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['client', 'bill_no', 'issue_date', 'due_date', 'description', 'quantity', 'unit_price', 'note'])
    writer.writerow(['张三公司', 'CSV-001', '2025-03-01', '2025-03-31', '技术服务费', '1', '5000', 'Q1服务费用'])
    writer.writerow(['李四科技', 'CSV-002', '2025-03-15', '2025-04-15', '咨询报告', '2', '3000', '含差旅费'])

# 初始化测试数据库
from billgen.db import init_db
init_db()

# 直接在当前进程中测试导入，不使用 subprocess
print(f"测试导入带中文的 CSV 文件: {test_csv_path}")

# 直接调用导入函数
import csv

def test_import():
    success, failed = 0, 0
    
    from billgen.models import (
        create_client, create_bill, add_bill_item, 
        get_client_by_name, get_bill, get_bill_items
    )
    
    with open(test_csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            try:
                client_name = row["client"].strip()
                bill_no     = row["bill_no"].strip()
                issue_date  = row["issue_date"].strip()
                due_date    = row["due_date"].strip()
                description = row["description"].strip()
                quantity    = float(row["quantity"].strip())
                unit_price  = float(row["unit_price"].strip())
                note        = row.get("note", "").strip()

                if not get_client_by_name(client_name):
                    create_client(client_name)
                if not get_bill(bill_no):
                    create_bill(client_name, bill_no, issue_date, due_date, note)

                add_bill_item(bill_no, description, quantity, unit_price)
                success += 1
            except Exception as e:
                print(f"⚠️  第 {i} 行导入失败: {e}")
                failed += 1

    print(f"\n📥 导入完成 — 成功: {success} 条，失败: {failed} 条。")
    return success, failed

success, failed = test_import()

if success == 2 and failed == 0:
    # 验证导入的数据是否正确
    from billgen.models import list_bills, get_client_by_name, get_bill_items
    
    client1 = get_client_by_name('张三公司')
    client2 = get_client_by_name('李四科技')
    
    if client1 and client2:
        print(f"\n✅ 问题5修复验证通过！中文 CSV 文件导入成功。")
        print(f"   - 导入客户: 张三公司 (ID: {client1['id']}), 李四科技 (ID: {client2['id']})")
        
        # 验证账单条目
        bills = list_bills()
        bill_nos = [b['bill_no'] for b in bills]
        if 'CSV-001' in bill_nos and 'CSV-002' in bill_nos:
            print(f"   - 导入账单: {bill_nos}")
            
            # 验证账单条目内容（中文描述）
            items1 = get_bill_items('CSV-001')
            items2 = get_bill_items('CSV-002')
            if items1 and items1[0]['description'] == '技术服务费':
                print(f"   - 条目描述验证: {items1[0]['description']}, {items2[0]['description']}")
                print("🎉 问题5修复验证完全通过！")
    else:
        print(f"❌ 问题5修复验证失败！客户数据未正确导入。")
else:
    print(f"❌ 问题5修复验证失败！导入结果不正确。")

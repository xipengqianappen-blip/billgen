# 🧾 BillGen — 财务对账单生成器

BillGen 是一个基于 Python 命令行的财务对账单管理与文档生成工具。支持客户管理、账单创建、条目录入，并可将账单数据一键导出为格式规范的 Word（.docx）对账单文档，同时提供逾期检测、未收款统计等分析功能。

---

## 🛠️ 技术栈

- **Python 3.8+**
- **SQLite3** — 本地数据持久化
- **python-docx** — Word 文档生成

---

## 📁 项目结构

```
billgen/
├── cli.py                  # 命令行统一入口
├── billgen/
│   ├── __init__.py
│   ├── db.py               # 数据库初始化与连接管理
│   ├── models.py           # 客户、账单、条目 CRUD
│   ├── exporter.py         # Word 对账单文档生成
│   └── stats.py            # 逾期检测、收款统计分析
├── scripts/
│   ├── import_bills.py     # CSV 批量导入账单数据
│   └── sample_bills.csv    # 示例数据
├── tests/
│   └── test_billgen.py     # 单元测试套件
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 快速开始

**安装依赖：**

```bash
pip install -r requirements.txt
```

**初始化数据库：**

```bash
python cli.py init
```

---

## 📖 使用说明

### 客户管理

```bash
# 添加客户
python cli.py client add "张三科技有限公司" zhang@example.com "北京市朝阳区"

# 查看所有客户
python cli.py client list
```

### 账单管理

```bash
# 创建账单
python cli.py bill add "张三科技有限公司" BILL-2025-001 2025-03-01 2025-03-31 "Q1服务账单"

# 查看账单列表
python cli.py bill list

# 按客户或状态筛选
python cli.py bill list "张三科技有限公司" unpaid

# 更新账单状态（unpaid / paid / overdue）
python cli.py bill status BILL-2025-001 paid

# 删除账单
python cli.py bill delete BILL-2025-001
```

### 条目管理

```bash
# 添加账单条目
python cli.py item add BILL-2025-001 "技术开发服务费" 1 15000
python cli.py item add BILL-2025-001 "差旅费报销" 1 800
python cli.py item add BILL-2025-001 "服务器租用费" 3 500

# 查看条目明细
python cli.py item list BILL-2025-001
```

### 导出 Word 文档

```bash
# 导出单张对账单（生成到 outputs/ 目录）
python cli.py export bill BILL-2025-001

# 导出所有账单汇总报告
python cli.py export summary

# 按客户导出汇总
python cli.py export summary "张三科技有限公司"

# 按状态导出汇总
python cli.py export summary "" unpaid
```

### 统计分析

```bash
# 检测并自动标记逾期账单
python cli.py stats overdue

# 查看各客户未收款合计
python cli.py stats receivables

# 月度收款统计
python cli.py stats monthly 2025

# 累计金额 TOP 客户
python cli.py stats top 5
```

---

## 📦 批量导入

```bash
# 从 CSV 批量导入账单数据
python scripts/import_bills.py scripts/sample_bills.csv
```

CSV 格式参考 `scripts/sample_bills.csv`：

```csv
client,bill_no,issue_date,due_date,description,quantity,unit_price,note
张三科技有限公司,BILL-2025-001,2025-03-01,2025-03-31,技术开发服务费,1,15000,Q1项目
```

---

## 🧪 运行测试

```bash
python tests/test_billgen.py
```

---

## 🗄️ 数据库结构

| 表名         | 说明                         |
|--------------|------------------------------|
| `clients`    | 客户信息（名称、邮箱、地址） |
| `bills`      | 账单（状态、开票日期、到期） |
| `bill_items` | 账单条目（描述、数量、单价） |

数据库文件存储于 `data/billgen.db`，导出文档存储于 `outputs/`（均已加入 `.gitignore`）。

---

## 📄 License

MIT © [xipengqianappen-blip](https://github.com/xipengqianappen-blip)

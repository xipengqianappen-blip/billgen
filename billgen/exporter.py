"""
billgen/exporter.py
使用 python-docx 生成对账单 Word 文档
"""

import os
from datetime import datetime
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from .models import get_bill, get_client_by_id, get_bill_items, get_bill_total

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")


def _ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _set_cell_bg(cell, hex_color):
    """设置单元格背景色"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def _set_cell_font(cell, text, bold=False, size=10, color=None, align=WD_ALIGN_PARAGRAPH.LEFT):
    """设置单元格文字样式"""
    cell.text = text
    para = cell.paragraphs[0]
    para.alignment = align
    run = para.runs[0] if para.runs else para.add_run(text)
    run.text = text
    run.bold = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor(*color)


def export_bill_docx(bill_no):
    """将指定账单导出为 Word 对账单文档"""
    _ensure_output_dir()

    bill = get_bill(bill_no)
    if not bill:
        print(f"❌ 账单 [{bill_no}] 不存在。")
        return None

    client = get_client_by_id(bill["client_id"])
    items = get_bill_items(bill_no)
    total = get_bill_total(bill_no)

    doc = Document()

    # ── 页面设置 ──────────────────────────────
    section = doc.sections[0]
    section.page_width  = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)

    # ── 标题 ──────────────────────────────────
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("财务对账单")
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

    doc.add_paragraph()

    # ── 账单基本信息表 ─────────────────────────
    info_table = doc.add_table(rows=4, cols=4)
    info_table.style = "Table Grid"
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    info_data = [
        ("账单编号", bill_no,          "开票日期", bill["issue_date"]),
        ("客户名称", client["name"],   "到期日期", bill["due_date"]),
        ("客户邮箱", client["email"] or "—", "账单状态", bill["status"].upper()),
        ("客户地址", client["address"] or "—", "备注", bill["note"] or "—"),
    ]

    for row_idx, (l1, v1, l2, v2) in enumerate(info_data):
        row = info_table.rows[row_idx]
        _set_cell_bg(row.cells[0], "D6E4F0")
        _set_cell_font(row.cells[0], l1, bold=True, size=9)
        _set_cell_font(row.cells[1], str(v1), size=9)
        _set_cell_bg(row.cells[2], "D6E4F0")
        _set_cell_font(row.cells[2], l2, bold=True, size=9)
        _set_cell_font(row.cells[3], str(v2), size=9)

    doc.add_paragraph()

    # ── 条目明细表 ────────────────────────────
    headers = ["序号", "服务/商品描述", "数量", "单价（元）", "小计（元）"]
    item_table = doc.add_table(rows=1 + len(items) + 1, cols=5)
    item_table.style = "Table Grid"
    item_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    hdr_row = item_table.rows[0]
    for i, h in enumerate(headers):
        _set_cell_bg(hdr_row.cells[i], "1A1A2E")
        _set_cell_font(hdr_row.cells[i], h, bold=True, size=9,
                       color=(255, 255, 255), align=WD_ALIGN_PARAGRAPH.CENTER)

    # 条目行
    for idx, item in enumerate(items):
        row = item_table.rows[idx + 1]
        bg = "F0F4F8" if idx % 2 == 0 else "FFFFFF"
        values = [
            str(idx + 1),
            item["description"],
            str(item["quantity"]),
            f"{item['unit_price']:.2f}",
            f"{item['amount']:.2f}",
        ]
        aligns = [
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
        ]
        for ci, (val, aln) in enumerate(zip(values, aligns)):
            _set_cell_bg(row.cells[ci], bg)
            _set_cell_font(row.cells[ci], val, size=9, align=aln)

    # 合计行
    total_row = item_table.rows[-1]
    _set_cell_bg(total_row.cells[0], "E8F4FD")

    # BUG 3: 合并单元格范围写反，应为 merge(cells[0], cells[3])
    # 这里写成了 cells[1].merge(cells[0])，会抛出异常或合并方向错误
    total_row.cells[1].merge(total_row.cells[0])
    total_row.cells[2].merge(total_row.cells[1])
    total_row.cells[3].merge(total_row.cells[2])

    _set_cell_font(total_row.cells[0], "合   计", bold=True, size=10,
                   align=WD_ALIGN_PARAGRAPH.RIGHT)
    _set_cell_bg(total_row.cells[4], "1A1A2E")
    _set_cell_font(total_row.cells[4], f"¥ {total:.2f}", bold=True, size=11,
                   color=(255, 255, 255), align=WD_ALIGN_PARAGRAPH.RIGHT)

    doc.add_paragraph()

    # ── 页脚说明 ──────────────────────────────
    footer_para = doc.add_paragraph()
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer_para.add_run(
        f"本对账单由系统自动生成，生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    footer_run.font.size = Pt(8)
    footer_run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    # ── 保存文件 ──────────────────────────────
    filename = os.path.join(OUTPUT_DIR, f"bill_{bill_no}.docx")
    doc.save(filename)
    print(f"📄 对账单已导出: {filename}")
    return filename


def export_summary_docx(client_name=None, status=None):
    """
    导出汇总对账单（多张账单合并为一份 Word 文档）
    """
    from .models import list_bills

    _ensure_output_dir()
    bills = list_bills(client_name=client_name, status=status)

    if not bills:
        print("📭 没有符合条件的账单。")
        return None

    doc = Document()
    section = doc.sections[0]
    section.page_width    = Cm(21)
    section.page_height   = Cm(29.7)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("账单汇总报告")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run = subtitle.add_run(
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}　"
        f"共 {len(bills)} 张账单"
    )
    sub_run.font.size = Pt(10)
    sub_run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph()

    # 汇总表
    headers = ["账单编号", "客户名称", "开票日期", "到期日期", "状态", "合计（元）"]
    tbl = doc.add_table(rows=1 + len(bills), cols=6)
    tbl.style = "Table Grid"

    hdr_row = tbl.rows[0]
    for i, h in enumerate(headers):
        _set_cell_bg(hdr_row.cells[i], "1A1A2E")
        _set_cell_font(hdr_row.cells[i], h, bold=True, size=9,
                       color=(255, 255, 255), align=WD_ALIGN_PARAGRAPH.CENTER)

    grand_total = 0.0
    for idx, bill in enumerate(bills):
        total = get_bill_total(bill["bill_no"])
        grand_total += total
        bg = "F0F4F8" if idx % 2 == 0 else "FFFFFF"
        row = tbl.rows[idx + 1]
        values = [
            bill["bill_no"],
            bill["client_name"],
            bill["issue_date"],
            bill["due_date"],
            bill["status"].upper(),
            f"{total:.2f}",
        ]
        aligns = [
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.RIGHT,
        ]
        for ci, (val, aln) in enumerate(zip(values, aligns)):
            _set_cell_bg(row.cells[ci], bg)
            _set_cell_font(row.cells[ci], val, size=9, align=aln)

    doc.add_paragraph()

    # 总计段落
    total_para = doc.add_paragraph()
    total_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    t_run = total_para.add_run(f"所有账单合计：¥ {grand_total:.2f}")
    t_run.bold = True
    t_run.font.size = Pt(12)
    t_run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = f"_{client_name}" if client_name else ""
    filename = os.path.join(OUTPUT_DIR, f"summary{suffix}_{timestamp}.docx")
    doc.save(filename)
    print(f"📄 汇总报告已导出: {filename}")
    return filename

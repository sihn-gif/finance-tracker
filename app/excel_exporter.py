"""Xuất báo cáo tháng ra file Excel (.xlsx) có định dạng màu sắc, gộp ô cha/con và căn giữa chuẩn Microsoft Excel.

Sử dụng thuần thư viện chuẩn Python (zipfile + XML OpenXML ECMA-376), không cần cài thêm thư viện ngoài.
Bố cục bảng:
- Dòng 1: Tiêu đề báo cáo tháng (gộp toàn bảng)
- Dòng 2: Ngày (gộp dọc) | THU (gộp ngang các mục thu) | CHI (gộp ngang các mục chi) | Số Dư (gộp dọc)
- Dòng 3: Các cột nhỏ từng mục (Tiền Lương, Tiền Thưởng... | Giải Trí, Hoá Đơn, Học Tập, Đi Lại, Ăn Uống...)
- Các dòng ngày (01/MM/YYYY .. cuối tháng): Màu nền xen kẽ (zebra), số tiền định dạng `100.000.000 VND`, căn giữa
- 2 dòng cuối: Tổng từng mục & Tổng kết tháng (Tổng Thu, Tổng Chi, Số Dư)
"""
import io
import zipfile
from collections import defaultdict
from datetime import date
from xml.sax.saxutils import escape


def format_vnd_dot(amount, with_sign=False):
    val = int(amount)
    abs_str = f"{abs(val):,}".replace(",", ".")
    if val < 0:
        return f"-{abs_str} VND"
    if with_sign and val > 0:
        return f"+{abs_str} VND"
    return f"{abs_str} VND"


def _col_letter(col_idx_1based):
    res = ""
    n = col_idx_1based
    while n > 0:
        n, rem = divmod(n - 1, 26)
        res = chr(65 + rem) + res
    return res


def _cell_xml(col_idx, row_idx, text, style_id):
    ref = f"{_col_letter(col_idx)}{row_idx}"
    if text is None or text == "":
        return f'<c r="{ref}" s="{style_id}"/>'
    safe = escape(str(text))
    return f'<c r="{ref}" s="{style_id}" t="inlineStr"><is><t xml:space="preserve">{safe}</t></is></c>'


def _build_styles_xml():
    # Fill 0 = none, Fill 1 = gray125 (bắt buộc theo chuẩn OpenXML Excel)
    # Fill 2..13 = bảng màu báo cáo chuyên nghiệp
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="7">
    <font><sz val="11"/><color rgb="FF1E293B"/><name val="Segoe UI"/></font>
    <font><b/><sz val="13"/><color rgb="FFFFFFFF"/><name val="Segoe UI"/></font>
    <font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Segoe UI"/></font>
    <font><b/><sz val="10.5"/><color rgb="FF065F46"/><name val="Segoe UI"/></font>
    <font><b/><sz val="10.5"/><color rgb="FF9A3412"/><name val="Segoe UI"/></font>
    <font><b/><sz val="11"/><color rgb="FF1E293B"/><name val="Segoe UI"/></font>
    <font><b/><sz val="11"/><color rgb="FFB91C1C"/><name val="Segoe UI"/></font>
  </fonts>
  <fills count="14">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E293B"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF334155"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0E8A58"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFC96442"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1D4ED8"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFD1FAE5"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFEDD5"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFFFFF"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF1F5F9"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFECFDF5"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFF7ED"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFE2E8F0"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="16">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <!-- 1: Title Banner -->
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center"/>
    </xf>
    <!-- 2: Header Ngày -->
    <xf numFmtId="0" fontId="2" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 3: Header THU (cha) -->
    <xf numFmtId="0" fontId="2" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center"/>
    </xf>
    <!-- 4: Header CHI (cha) -->
    <xf numFmtId="0" fontId="2" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center"/>
    </xf>
    <!-- 5: Header Số Dư -->
    <xf numFmtId="0" fontId="2" fillId="6" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 6: Subheader mục Thu -->
    <xf numFmtId="0" fontId="3" fillId="7" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 7: Subheader mục Chi -->
    <xf numFmtId="0" fontId="4" fillId="8" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 8: Zebra Trắng (dòng lẻ) -->
    <xf numFmtId="0" fontId="0" fillId="9" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 9: Zebra Xám nhạt (dòng chẵn) -->
    <xf numFmtId="0" fontId="0" fillId="10" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 10: Ô có tiền Thu (nền xanh bạc hà dịu, chữ xanh đậm) -->
    <xf numFmtId="0" fontId="3" fillId="11" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 11: Ô có tiền Chi (nền cam kem dịu, chữ nâu cam đậm) -->
    <xf numFmtId="0" fontId="4" fillId="12" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 12: Số dư dương -->
    <xf numFmtId="0" fontId="3" fillId="11" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 13: Số dư âm -->
    <xf numFmtId="0" fontId="6" fillId="12" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 14: Dòng Tổng từng mục -->
    <xf numFmtId="0" fontId="5" fillId="13" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <!-- 15: Dòng Tổng kết tháng (nền đậm, chữ trắng) -->
    <xf numFmtId="0" fontId="2" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
  </cellXfs>
  <cellStyles count="1">
    <cellStyle name="Normal" xfId="0" builtinId="0"/>
  </cellStyles>
</styleSheet>"""


def build_monthly_xlsx_bytes(month, first_date, num_days, inc_categories, exp_categories, transactions, username=""):
    """Tạo file .xlsx hoàn chỉnh từ danh mục Thu, danh mục Chi và giao dịch trong tháng."""
    inc_cols = list(inc_categories) or [type("Dummy", (), {"id": -1, "name": "Tiền Lương"})()]
    exp_cols = list(exp_categories) or [type("Dummy", (), {"id": -2, "name": "Chi Tiêu"})()]

    n_inc = len(inc_cols)
    n_exp = len(exp_cols)
    # Cột 1: Ngày | Cột 2..(1+n_inc): Thu | Cột (2+n_inc)..(1+n_inc+n_exp): Chi | Cột cuối: Số Dư
    col_inc_start = 2
    col_inc_end = 1 + n_inc
    col_exp_start = col_inc_end + 1
    col_exp_end = col_inc_end + n_exp
    col_bal = col_exp_end + 1
    total_cols = col_bal

    # Gom giao dịch theo (day, category_id)
    cell_txs = defaultdict(list)
    day_inc_sum = defaultdict(int)
    day_exp_sum = defaultdict(int)
    cat_month_sum = defaultdict(int)
    total_inc = 0
    total_exp = 0

    for t in transactions:
        cell_txs[(t.date.day, t.category_id)].append(t)
        cat_month_sum[t.category_id] += t.amount
        if t.category.type == "income":
            day_inc_sum[t.date.day] += t.amount
            total_inc += t.amount
        else:
            day_exp_sum[t.date.day] += t.amount
            total_exp += t.amount

    merges = []
    sheet_rows = []

    # --- Dòng 1: Banner tiêu đề tháng ---
    acc_part = f" — Tài khoản: {username}" if username else ""
    title_text = f"BÁO CÁO THU CHI THÁNG {first_date.month:02d}/{first_date.year}{acc_part}"
    r1_cells = [_cell_xml(1, 1, title_text, 1)] + [_cell_xml(c, 1, "", 1) for c in range(2, total_cols + 1)]
    sheet_rows.append(f'<row r="1" ht="32" customHeight="1">{"".join(r1_cells)}</row>')
    merges.append(f"A1:{_col_letter(total_cols)}1")

    # --- Dòng 2: Header nhóm cha (Ngày | THU | CHI | Số Dư) ---
    r2_cells = [_cell_xml(1, 2, "Ngày", 2)]
    for idx in range(col_inc_start, col_inc_end + 1):
        r2_cells.append(_cell_xml(idx, 2, "Thu" if idx == col_inc_start else "", 3))
    for idx in range(col_exp_start, col_exp_end + 1):
        r2_cells.append(_cell_xml(idx, 2, "Chi" if idx == col_exp_start else "", 4))
    r2_cells.append(_cell_xml(col_bal, 2, "Số Dư", 5))
    sheet_rows.append(f'<row r="2" ht="25" customHeight="1">{"".join(r2_cells)}</row>')

    # --- Dòng 3: Subheader các cột mục nhỏ dưới Thu & Chi ---
    r3_cells = [_cell_xml(1, 3, "", 2)]
    for offset, c in enumerate(inc_cols):
        r3_cells.append(_cell_xml(col_inc_start + offset, 3, c.name, 6))
    for offset, c in enumerate(exp_cols):
        r3_cells.append(_cell_xml(col_exp_start + offset, 3, c.name, 7))
    r3_cells.append(_cell_xml(col_bal, 3, "", 5))
    sheet_rows.append(f'<row r="3" ht="24" customHeight="1">{"".join(r3_cells)}</row>')

    merges.append("A2:A3")
    merges.append(f"{_col_letter(col_bal)}2:{_col_letter(col_bal)}3")
    if n_inc > 1:
        merges.append(f"{_col_letter(col_inc_start)}2:{_col_letter(col_inc_end)}2")
    if n_exp > 1:
        merges.append(f"{_col_letter(col_exp_start)}2:{_col_letter(col_exp_end)}2")

    # --- Dòng 4 .. (3 + num_days): Chi tiết từng ngày với màu nền xen kẽ ---
    for d in range(1, num_days + 1):
        row_num = 3 + d
        zebra_style = 8 if d % 2 == 1 else 9
        cur_date = date(first_date.year, first_date.month, d)
        day_label = cur_date.strftime("%d/%m/%Y")

        cells = [_cell_xml(1, row_num, day_label, zebra_style)]
        max_lines_in_row = 1

        # Các cột mục Thu
        for offset, c in enumerate(inc_cols):
            items = cell_txs.get((d, c.id), [])
            if items:
                total_cell = sum(x.amount for x in items)
                notes = [x.note.strip() for x in items if (x.note or "").strip()]
                txt = format_vnd_dot(total_cell)
                if notes:
                    txt += "\n(" + ", ".join(notes) + ")"
                    max_lines_in_row = max(max_lines_in_row, 2)
                cells.append(_cell_xml(col_inc_start + offset, row_num, txt, 10))
            else:
                cells.append(_cell_xml(col_inc_start + offset, row_num, "", zebra_style))

        # Các cột mục Chi
        for offset, c in enumerate(exp_cols):
            items = cell_txs.get((d, c.id), [])
            if items:
                total_cell = sum(x.amount for x in items)
                notes = [x.note.strip() for x in items if (x.note or "").strip()]
                txt = format_vnd_dot(total_cell)
                if notes:
                    txt += "\n(" + ", ".join(notes) + ")"
                    max_lines_in_row = max(max_lines_in_row, 2)
                cells.append(_cell_xml(col_exp_start + offset, row_num, txt, 11))
            else:
                cells.append(_cell_xml(col_exp_start + offset, row_num, "", zebra_style))

        # Cột Số Dư trong ngày
        has_activity = (d in day_inc_sum) or (d in day_exp_sum)
        if has_activity:
            day_net = day_inc_sum[d] - day_exp_sum[d]
            bal_style = 12 if day_net >= 0 else 13
            cells.append(_cell_xml(col_bal, row_num, format_vnd_dot(day_net), bal_style))
        else:
            cells.append(_cell_xml(col_bal, row_num, "", zebra_style))

        row_ht = 22 if max_lines_in_row == 1 else 34
        sheet_rows.append(f'<row r="{row_num}" ht="{row_ht}" customHeight="1">{"".join(cells)}</row>')

    # --- Dòng Tổng từng mục ---
    sub_row = 4 + num_days
    sub_cells = [_cell_xml(1, sub_row, "Tổng từng mục", 14)]
    for offset, c in enumerate(inc_cols):
        val = cat_month_sum.get(c.id, 0)
        sub_cells.append(_cell_xml(col_inc_start + offset, sub_row, format_vnd_dot(val) if val else "0 VND", 6 if val else 14))
    for offset, c in enumerate(exp_cols):
        val = cat_month_sum.get(c.id, 0)
        sub_cells.append(_cell_xml(col_exp_start + offset, sub_row, format_vnd_dot(val) if val else "0 VND", 7 if val else 14))
    net_month = total_inc - total_exp
    sub_cells.append(_cell_xml(col_bal, sub_row, format_vnd_dot(net_month), 12 if net_month >= 0 else 13))
    sheet_rows.append(f'<row r="{sub_row}" ht="25" customHeight="1">{"".join(sub_cells)}</row>')

    # --- Dòng Tổng kết tháng (gộp ngang Tổng Thu & Tổng Chi) ---
    tot_row = 5 + num_days
    tot_cells = [_cell_xml(1, tot_row, "TỔNG KẾT THÁNG", 15)]
    for idx in range(col_inc_start, col_inc_end + 1):
        lbl = f"Tổng Thu: {format_vnd_dot(total_inc)}" if idx == col_inc_start else ""
        tot_cells.append(_cell_xml(idx, tot_row, lbl, 3))
    for idx in range(col_exp_start, col_exp_end + 1):
        lbl = f"Tổng Chi: {format_vnd_dot(total_exp)}" if idx == col_exp_start else ""
        tot_cells.append(_cell_xml(idx, tot_row, lbl, 4))
    tot_cells.append(_cell_xml(col_bal, tot_row, format_vnd_dot(net_month), 5))
    sheet_rows.append(f'<row r="{tot_row}" ht="28" customHeight="1">{"".join(tot_cells)}</row>')

    if n_inc > 1:
        merges.append(f"{_col_letter(col_inc_start)}{tot_row}:{_col_letter(col_inc_end)}{tot_row}")
    if n_exp > 1:
        merges.append(f"{_col_letter(col_exp_start)}{tot_row}:{_col_letter(col_exp_end)}{tot_row}")

    # Độ rộng từng cột rộng rãi để số tiền 100.000.000 VND luôn nằm gọn đẹp
    cols_xml = [
        '<col min="1" max="1" width="15" customWidth="1"/>',
        f'<col min="{col_inc_start}" max="{col_exp_end}" width="21" customWidth="1"/>',
        f'<col min="{col_bal}" max="{col_bal}" width="22" customWidth="1"/>',
    ]
    merge_xml = "".join(f'<mergeCell ref="{m}"/>' for m in merges)

    sheet_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetViews><sheetView workbookViewId="0"/></sheetViews>
  <sheetFormatPr defaultRowHeight="21"/>
  <cols>{"".join(cols_xml)}</cols>
  <sheetData>{"".join(sheet_rows)}</sheetData>
  <mergeCells count="{len(merges)}">{merge_xml}</mergeCells>
</worksheet>"""

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    workbook_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Thang {first_date.month:02d}-{first_date.year}" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""

    mem = io.BytesIO()
    with zipfile.ZipFile(mem, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/styles.xml", _build_styles_xml())
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    return mem.getvalue()

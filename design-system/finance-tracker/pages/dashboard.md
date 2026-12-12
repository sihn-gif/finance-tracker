# Dashboard Page Spec (`index.html`)

Inherits tokens from `design-system/finance-tracker/MASTER.md`.

## 4-Column Desktop Grid (`.app-4col`)
- **Max Width:** `1520px` (`248px | 1fr | 1fr | 318px`)
- **Col 1 (Left Sticky):** Brand, Left-Right Light/Dark toggle, 2×2 icon nav (`Home`, `Báo cáo`, `Danh mục`, `CSV`), User logout strip, and **Quỹ Heo Bích** savings banner.
- **Col 2 (Income Stream):** Total income (`vnđ`), `+1.000`..`500k` chips, visual income category tiles (`Lương`, `Tiền được thưởng`, `Thu nhập khác`), mouse-wheel date picker, monthly income feed.
- **Col 3 (Expense Stream):** Total expense (`vnđ`), `+1.000`..`500k` chips, visual expense category tiles (`Ăn uống`, `Giải trí`, `Học tập`, `Hoá đơn`, `Đi lại`, `Nhà ở`, `Khác`), compact budget progress & setter, monthly expense feed.
- **Col 4 (Right Sticky Analytics):** Net balance + month switcher, 4-period tabs × 5-chart-mode switcher + category share bars.

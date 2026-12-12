# Design System Master — Finance Tracker

**Aesthetic:** Apple Minimalist Clarity + Claude AI Warm Editorial Stone  
**Layout:** 4-Column Desktop Workspace (Responsive 3 → 2 → 1 column)

## 1. Color Tokens

| Token | Light Mode | Dark Mode | Role |
|---|---|---|---|
| `--bg` | `#F5F4EF` | `#191918` | Warm stone / obsidian canvas |
| `--card` | `#FFFFFF` | `#222220` | Elevated card surface |
| `--card-soft` | `#EFECE6` | `#2C2B28` | Chips, pills, secondary fills |
| `--text` | `#141413` | `#F3F2EE` | Primary high-contrast text |
| `--muted` | `#6E6C66` | `#9A9890` | Secondary labels & metadata |
| `--accent` | `#C96442` | `#E07A5F` | Claude Terracotta primary & expenses |
| `--income` | `#1B8A5A` | `#34C759` | Apple Emerald positive cashflow |
| `--piggy` | `#C85A7C` | `#F08CAE` | Quỹ Heo Bích savings accent |

## 2. Typography & Microcopy
- **Font Stack:** `-apple-system, BlinkMacSystemFont, "SF Pro Text", "Plus Jakarta Sans", "Inter", system-ui, sans-serif`
- **Numbers:** `font-variant-numeric: tabular-nums` on all currency, date, and percentage values.
- **Microcopy:** Concise 1–2 word Vietnamese labels paired with uniform stroke SVGs (no emoji icons).

## 3. Core Interaction Patterns
- **Theme Switch:** Left-right sliding Sun/Moon switch persisted in `localStorage` (`ft_theme`).
- **Quick Money Entry:** Default `0 vnđ` with additive `1k`–`500k` denomination chips + visual SVG category tiles.
- **Date Selection:** Click & mouse-wheel scrollable `Ng · Th · Năm` pill pickers.
- **Multi-Chart Analytics:** 4 periods (`Ngày`, `Tuần`, `Tháng`, `Năm`) × 5 chart types (`Donut`, `Pie`, `Bar`, `Polar`, `Thu/Chi`).

"""Render custom 16:9 Power BI backgrounds, Star Schema diagram, and data-accurate dashboard previews."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "clean"
ASSETS_DIR = ROOT / "assets"

NAVY = "#1E3A5F"
BLUE = "#3B82F6"
TEAL = "#0D9488"
AMBER = "#D97706"
CORAL = "#E11D48"
SLATE_BG = "#F1F5F9"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#64748B"

plt.rcParams["font.family"] = "DejaVu Sans"


def load_data():
    products = {}
    with (CLEAN_DIR / "DimProducts.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            products[r["ProductID"]] = r

    customers = {}
    with (CLEAN_DIR / "DimCustomers.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            customers[r["CustomerID"]] = r

    sales = []
    with (CLEAN_DIR / "FactSales.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["Quantity"] = int(r["Quantity"])
            r["NetSales"] = float(r["NetSales"])
            r["CostAmount"] = float(r["CostAmount"])
            r["Profit"] = float(r["Profit"])
            r["IsReturned"] = r["IsReturned"] == "TRUE"
            r["Year"] = int(r["OrderDate"][:4])
            r["MonthNum"] = int(r["OrderDate"][5:7])
            sales.append(r)

    return products, customers, sales


def draw_rounded_card(draw: ImageDraw.ImageDraw, box, radius=12, fill="#FFFFFF", outline="#CBD5E1", width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def build_background(filename: str, active_page: int) -> None:
    """Create a 1280x720 16:9 Power BI canvas background (Day 18 workflow)."""
    img = Image.new("RGB", (1280, 720), SLATE_BG)
    draw = ImageDraw.Draw(img)

    # Top header bar
    draw.rectangle([0, 0, 1280, 72], fill=NAVY)
    # Subtle accent line under header
    draw.rectangle([0, 72, 1280, 75], fill=BLUE)

    # Try Windows Segoe UI or fallback
    try:
        font_title = ImageFont.truetype("segoeui.ttf", 22)
        font_sub = ImageFont.truetype("segoeui.ttf", 12)
        font_nav = ImageFont.truetype("segoeui.ttf", 13)
    except OSError:
        font_title = ImageFont.load_default()
        font_sub = font_title
        font_nav = font_title

    draw.text((28, 16), "EuroTech Store — Sales & Product Performance", fill="#FFFFFF", font=font_title)
    draw.text((28, 45), "2024–2025 Retail Analytics  |  Star Schema + DAX", fill="#CBD5E1", font=font_sub)

    # Nav pills on header right
    p1_fill = BLUE if active_page == 1 else "#2A4A73"
    p2_fill = BLUE if active_page == 2 else "#2A4A73"
    draw.rounded_rectangle([880, 20, 1055, 52], radius=8, fill=p1_fill)
    draw.rounded_rectangle([1070, 20, 1254, 52], radius=8, fill=p2_fill)
    draw.text((905, 28), "Executive Overview", fill="#FFFFFF", font=font_nav)
    draw.text((1085, 28), "Product & Customers", fill="#FFFFFF", font=font_nav)

    if active_page == 1:
        # Slicer strip
        for bx in [(24, 90, 210, 146), (224, 90, 434, 146), (448, 90, 688, 146), (702, 90, 1256, 146)]:
            draw_rounded_card(draw, bx, radius=10)
        # 4 KPI cards
        for bx in [(24, 162, 314, 266), (338, 162, 628, 266), (652, 162, 942, 266), (966, 162, 1256, 266)]:
            draw_rounded_card(draw, bx, radius=12)
        # Main charts
        draw_rounded_card(draw, (24, 282, 764, 696), radius=12)
        draw_rounded_card(draw, (784, 282, 1256, 480), radius=12)
        draw_rounded_card(draw, (784, 496, 1256, 696), radius=12)
    else:
        # 3 KPI cards
        for bx in [(24, 90, 419, 194), (442, 90, 837, 194), (860, 90, 1256, 194)]:
            draw_rounded_card(draw, bx, radius=12)
        # Left tall chart + 2 right charts
        draw_rounded_card(draw, (24, 210, 634, 696), radius=12)
        draw_rounded_card(draw, (654, 210, 1256, 444), radius=12)
        draw_rounded_card(draw, (654, 460, 1256, 696), radius=12)

    img.save(ASSETS_DIR / filename)


def build_star_schema() -> None:
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150)
    fig.patch.set_facecolor(SLATE_BG)
    ax.set_facecolor(SLATE_BG)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5.5, 5.82, "Data Model — Star Schema (1:Many Relationships)",
            ha="center", va="center", fontsize=15, fontweight="bold", color=TEXT_DARK)
    ax.text(5.5, 5.48, "Single-direction cross-filtering from Dimension tables to FactSales",
            ha="center", va="center", fontsize=10, color=TEXT_MUTED)

    def draw_table(x, y, w, h, title, cols, header_color):
        card = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                              facecolor=CARD_BG, edgecolor=BORDER, linewidth=1.2)
        ax.add_patch(card)
        hdr = FancyBboxPatch((x, y + h - 0.45), w, 0.45, boxstyle="round,pad=0.04,rounding_size=0.12",
                             facecolor=header_color, edgecolor=header_color, linewidth=1)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color="white")
        cy = y + h - 0.72
        for col_name, badge in cols:
            ax.text(x + 0.14, cy, col_name, ha="left", va="center", fontsize=8.8, color=TEXT_DARK)
            if badge:
                ax.text(x + w - 0.14, cy, badge, ha="right", va="center",
                        fontsize=7.5, fontweight="bold", color=header_color)
            cy -= 0.27

    # FactSales center
    draw_table(4.05, 0.95, 2.9, 3.6, "FactSales (Fact)", [
        ("OrderLineID", "PK"),
        ("OrderID", ""),
        ("OrderDate", "FK -> Date"),
        ("ProductID", "FK -> Prod"),
        ("CustomerID", "FK -> Cust"),
        ("SalesChannel", ""),
        ("Quantity", ""),
        ("NetSales / CostAmount", ""),
        ("Profit / IsReturned", ""),
        ("12 DAX Measures", "fx"),
    ], NAVY)

    # DimProducts left
    draw_table(0.4, 2.5, 2.75, 2.4, "DimProducts (Dim)", [
        ("ProductID", "PK"),
        ("ProductName", ""),
        ("Category", ""),
        ("Subcategory", ""),
        ("Brand", ""),
        ("UnitCost / ListPrice", ""),
    ], TEAL)

    # DimCustomers right
    draw_table(7.85, 2.5, 2.75, 2.15, "DimCustomers (Dim)", [
        ("CustomerID", "PK"),
        ("CustomerSegment", ""),
        ("Country", ""),
        ("City", ""),
        ("SignupDate", ""),
    ], TEAL)

    # DimDate bottom-left/top? Let's place DimDate bottom-left or top-center -> wait: bottom-left overlaps? No, let's place DimDate on bottom-left (0.4, 0.35) or top? Wait: FactSales is at x=4.05..6.95, y=0.95..4.55.
    # Let's move DimProducts to (0.4, 3.0), DimCustomers to (7.85, 3.0), DimDate to (0.4, 0.35) or (7.85, 0.35)?
    # Even cleaner: DimDate on top-left? Wait: we already placed DimProducts at y=2.5..4.9. Let's place DimDate at (7.85, 0.35) width 2.75, height 1.9!
    draw_table(7.85, 0.35, 2.75, 1.9, "DimDate (Calendar)", [
        ("Date", "PK"),
        ("Year / Quarter", ""),
        ("MonthNum / MonthName", ""),
        ("YearMonth / DayOfWeek", ""),
    ], BLUE)

    # Connectors (1 -> *)
    # DimProducts -> FactSales
    ax.annotate("", xy=(4.05, 3.45), xytext=(3.18, 3.65),
                arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.8))
    ax.text(3.30, 3.77, "1", fontsize=9, fontweight="bold", color=TEAL)
    ax.text(3.85, 3.55, "*", fontsize=11, fontweight="bold", color=NAVY)

    # DimCustomers -> FactSales
    ax.annotate("", xy=(6.95, 3.18), xytext=(7.82, 3.55),
                arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.8))
    ax.text(7.65, 3.68, "1", fontsize=9, fontweight="bold", color=TEAL)
    ax.text(7.05, 3.28, "*", fontsize=11, fontweight="bold", color=NAVY)

    # DimDate -> FactSales
    ax.annotate("", xy=(6.95, 2.45), xytext=(7.82, 1.55),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.8))
    ax.text(7.68, 1.42, "1", fontsize=9, fontweight="bold", color=BLUE)
    ax.text(7.05, 2.52, "*", fontsize=11, fontweight="bold", color=NAVY)

    # Note box bottom-left
    note = FancyBboxPatch((0.4, 0.55), 2.75, 1.45, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor="#EFF6FF", edgecolor="#BFDBFE", linewidth=1)
    ax.add_patch(note)
    ax.text(0.55, 1.72, "Power Query Cleaning:", fontsize=9, fontweight="bold", color=NAVY)
    ax.text(0.55, 1.43, "• Append 2024 + 2025 CSVs", fontsize=8.2, color=TEXT_DARK)
    ax.text(0.55, 1.18, "• Fill Down channel & Deduplicate", fontsize=8.2, color=TEXT_DARK)
    ax.text(0.55, 0.93, "• Split Category | Subcategory", fontsize=8.2, color=TEXT_DARK)
    ax.text(0.55, 0.68, "• Merge UnitCost & Returns", fontsize=8.2, color=TEXT_DARK)

    fig.tight_layout(pad=0.4)
    fig.savefig(ASSETS_DIR / "star_schema.png", dpi=150, facecolor=SLATE_BG)
    plt.close(fig)


def render_page1(products, customers, sales) -> None:
    total_rev = sum(r["NetSales"] for r in sales)
    rev_2024 = sum(r["NetSales"] for r in sales if r["Year"] == 2024)
    rev_2025 = sum(r["NetSales"] for r in sales if r["Year"] == 2025)
    yoy_pct = (rev_2025 - rev_2024) / rev_2024 * 100
    total_orders = len({r["OrderID"] for r in sales})
    aov = total_rev / total_orders

    monthly = defaultdict(lambda: {2024: 0.0, 2025: 0.0})
    by_cat = defaultdict(float)
    by_country_chan = defaultdict(lambda: {"Website": 0.0, "Mobile App": 0.0})

    for r in sales:
        monthly[r["MonthNum"]][r["Year"]] += r["NetSales"]
        cat = products[r["ProductID"]]["Category"]
        by_cat[cat] += r["NetSales"]
        country = customers[r["CustomerID"]]["Country"]
        by_country_chan[country][r["SalesChannel"]] += r["NetSales"]

    fig = plt.figure(figsize=(12.8, 7.2), dpi=130)
    fig.patch.set_facecolor(SLATE_BG)

    # Header bar
    ax_hdr = fig.add_axes([0, 0.90, 1, 0.10])
    ax_hdr.set_facecolor(NAVY)
    ax_hdr.set_xticks([]); ax_hdr.set_yticks([])
    for s in ax_hdr.spines.values(): s.set_visible(False)
    ax_hdr.text(0.02, 0.58, "EuroTech Store — Executive Sales Overview", color="white",
                fontsize=15.5, fontweight="bold", va="center")
    ax_hdr.text(0.02, 0.22, "2024–2025 Performance  |  Page 1 of 2  |  All Markets", color="#CBD5E1",
                fontsize=9, va="center")
    # Page pills
    ax_hdr.add_patch(FancyBboxPatch((0.71, 0.24), 0.13, 0.52, boxstyle="round,pad=0.01,rounding_size=0.02",
                                    facecolor=BLUE, edgecolor="none", transform=ax_hdr.transAxes))
    ax_hdr.text(0.775, 0.50, "Executive Overview", color="white", fontsize=8.8, fontweight="bold", ha="center", va="center")
    ax_hdr.add_patch(FancyBboxPatch((0.855, 0.24), 0.125, 0.52, boxstyle="round,pad=0.01,rounding_size=0.02",
                                    facecolor="#2A4A73", edgecolor="none", transform=ax_hdr.transAxes))
    ax_hdr.text(0.918, 0.50, "Product & Customers", color="#CBD5E1", fontsize=8.8, ha="center", va="center")

    # Slicer bar
    ax_slicer = fig.add_axes([0.02, 0.805, 0.96, 0.072])
    ax_slicer.set_facecolor(SLATE_BG)
    ax_slicer.axis("off")
    slicers = [
        (0.00, 0.16, "Year", "2024, 2025 (All)"),
        (0.175, 0.19, "Country", "All (5 EU Markets)"),
        (0.38, 0.21, "Category", "All (4 Categories)"),
        (0.605, 0.395, "Key Insight", "2025 revenue +26.2% YoY; Mobile App share rose from 32.3% to 39.5%"),
    ]
    for sx, sw, lbl, val in slicers:
        ax_slicer.add_patch(FancyBboxPatch((sx, 0.05), sw, 0.88, boxstyle="round,pad=0.01,rounding_size=0.03",
                                           facecolor=CARD_BG, edgecolor=BORDER, lw=1))
        ax_slicer.text(sx + 0.012, 0.68, lbl.upper(), fontsize=7.2, fontweight="bold", color=TEXT_MUTED)
        ax_slicer.text(sx + 0.012, 0.28, val, fontsize=8.3 if lbl == "Key Insight" else 8.8, color=TEXT_DARK, fontweight="semibold" if lbl != "Key Insight" else "normal")

    # 4 KPI Cards
    kpis = [
        ("TOTAL REVENUE", f"€{total_rev:,.0f}", "2024: €569K  |  2025: €718K", NAVY),
        ("REVENUE YoY % (2025)", f"+{yoy_pct:.1f}%", "vs. 2024 (€569,327)", TEAL),
        ("TOTAL ORDERS", f"{total_orders:,}", "3,681 order lines (avg 1.54 lines)", BLUE),
        ("AVG ORDER VALUE", f"€{aov:,.2f}", "Gross margin: 38.5%", NAVY),
    ]
    for idx, (title, main_val, sub_val, accent) in enumerate(kpis):
        x0 = 0.02 + idx * 0.245
        ax_k = fig.add_axes([x0, 0.64, 0.225, 0.145])
        ax_k.set_facecolor(CARD_BG)
        ax_k.set_xticks([]); ax_k.set_yticks([])
        for s in ax_k.spines.values():
            s.set_edgecolor(BORDER); s.set_linewidth(1)
        ax_k.add_patch(patches.Rectangle((0, 0), 0.022, 1, transform=ax_k.transAxes, color=accent))
        ax_k.text(0.07, 0.78, title, fontsize=8, fontweight="bold", color=TEXT_MUTED)
        ax_k.text(0.07, 0.44, main_val, fontsize=19, fontweight="bold", color=TEXT_DARK)
        ax_k.text(0.07, 0.14, sub_val, fontsize=8, color=TEAL if "+" in main_val else TEXT_MUTED)

    # Left: Monthly Revenue Trend 2024 vs 2025
    ax_trend = fig.add_axes([0.055, 0.09, 0.525, 0.49])
    ax_trend.set_facecolor(CARD_BG)
    months = list(range(1, 13))
    m_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    y24 = [monthly[m][2024] / 1000 for m in months]
    y25 = [monthly[m][2025] / 1000 for m in months]
    ax_trend.plot(months, y24, marker="o", ms=4.5, lw=2, color="#94A3B8", label="2024")
    ax_trend.plot(months, y25, marker="o", ms=5, lw=2.6, color=NAVY, label="2025")
    ax_trend.fill_between(months, y24, y25, color=BLUE, alpha=0.10)
    ax_trend.set_xticks(months)
    ax_trend.set_xticklabels(m_labels, fontsize=8.5, color=TEXT_DARK)
    ax_trend.set_ylabel("Revenue (€K)", fontsize=9, color=TEXT_MUTED)
    ax_trend.set_title("Monthly Revenue Trend: 2024 vs 2025 (€K)", loc="left", fontsize=10.5, fontweight="bold", color=TEXT_DARK, pad=10)
    ax_trend.grid(axis="y", linestyle="--", alpha=0.4, color=BORDER)
    ax_trend.spines["top"].set_visible(False)
    ax_trend.spines["right"].set_visible(False)
    ax_trend.spines["left"].set_color(BORDER)
    ax_trend.spines["bottom"].set_color(BORDER)
    ax_trend.legend(frameon=False, loc="upper left", ncol=2, fontsize=8.8)

    # Top Right: Revenue by Category
    ax_cat = fig.add_axes([0.675, 0.365, 0.30, 0.215])
    ax_cat.set_facecolor(CARD_BG)
    cats_sorted = sorted(by_cat.items(), key=lambda kv: kv[1])
    c_names = [k for k, _ in cats_sorted]
    c_vals = [v / 1000 for _, v in cats_sorted]
    bars = ax_cat.barh(c_names, c_vals, color=[BLUE if i < 3 else NAVY for i in range(len(c_names))], height=0.58)
    for b, v in zip(bars, c_vals):
        pct = v * 1000 / total_rev * 100
        ax_cat.text(v + 6, b.get_y() + b.get_height() / 2, f"€{v:,.0f}K ({pct:.0f}%)",
                    va="center", fontsize=8, color=TEXT_DARK)
    ax_cat.set_xlim(0, max(c_vals) * 1.32)
    ax_cat.set_title("Revenue by Category (€K & Share)", loc="left", fontsize=10, fontweight="bold", color=TEXT_DARK, pad=8)
    ax_cat.tick_params(axis="y", labelsize=8.3)
    ax_cat.tick_params(axis="x", labelsize=7.5)
    ax_cat.spines["top"].set_visible(False); ax_cat.spines["right"].set_visible(False)
    ax_cat.spines["left"].set_color(BORDER); ax_cat.spines["bottom"].set_color(BORDER)

    # Bottom Right: Revenue by Country & Channel
    ax_cnt = fig.add_axes([0.675, 0.085, 0.30, 0.205])
    ax_cnt.set_facecolor(CARD_BG)
    cnt_sorted = sorted(by_country_chan.items(), key=lambda kv: kv[1]["Website"] + kv[1]["Mobile App"], reverse=True)
    countries = [k for k, _ in cnt_sorted]
    web_vals = [v["Website"] / 1000 for _, v in cnt_sorted]
    mob_vals = [v["Mobile App"] / 1000 for _, v in cnt_sorted]
    x_pos = range(len(countries))
    ax_cnt.bar(x_pos, web_vals, label="Website", color=NAVY, width=0.55)
    ax_cnt.bar(x_pos, mob_vals, bottom=web_vals, label="Mobile App", color=TEAL, width=0.55)
    ax_cnt.set_xticks(list(x_pos))
    ax_cnt.set_xticklabels(countries, fontsize=8.2, color=TEXT_DARK)
    ax_cnt.set_ylabel("€K", fontsize=8.5, color=TEXT_MUTED)
    ax_cnt.set_title("Revenue by Country & Channel (€K)", loc="left", fontsize=10, fontweight="bold", color=TEXT_DARK, pad=8)
    ax_cnt.grid(axis="y", linestyle="--", alpha=0.35, color=BORDER)
    ax_cnt.spines["top"].set_visible(False); ax_cnt.spines["right"].set_visible(False)
    ax_cnt.spines["left"].set_color(BORDER); ax_cnt.spines["bottom"].set_color(BORDER)
    ax_cnt.legend(frameon=False, loc="upper right", fontsize=8)

    fig.savefig(ASSETS_DIR / "preview_page1_overview.png", dpi=130, facecolor=SLATE_BG)
    plt.close(fig)


def render_page2(products, customers, sales) -> None:
    total_rev = sum(r["NetSales"] for r in sales)
    total_profit = sum(r["Profit"] for r in sales)
    margin_pct = total_profit / total_rev * 100
    ret_rate = sum(1 for r in sales if r["IsReturned"]) / len(sales) * 100

    prod_rev = defaultdict(float)
    seg_rev = defaultdict(float)
    seg_orders = defaultdict(set)
    sub_total = defaultdict(int)
    sub_ret = defaultdict(int)

    for r in sales:
        p = products[r["ProductID"]]
        c = customers[r["CustomerID"]]
        prod_rev[p["ProductName"]] += r["NetSales"]
        seg_rev[c["CustomerSegment"]] += r["NetSales"]
        seg_orders[c["CustomerSegment"]].add(r["OrderID"])
        sub_total[p["Subcategory"]] += 1
        if r["IsReturned"]:
            sub_ret[p["Subcategory"]] += 1

    fig = plt.figure(figsize=(12.8, 7.2), dpi=130)
    fig.patch.set_facecolor(SLATE_BG)

    # Header bar
    ax_hdr = fig.add_axes([0, 0.90, 1, 0.10])
    ax_hdr.set_facecolor(NAVY)
    ax_hdr.set_xticks([]); ax_hdr.set_yticks([])
    for s in ax_hdr.spines.values(): s.set_visible(False)
    ax_hdr.text(0.02, 0.58, "EuroTech Store — Product & Customer Insights", color="white",
                fontsize=15.5, fontweight="bold", va="center")
    ax_hdr.text(0.02, 0.22, "2024–2025 Performance  |  Page 2 of 2  |  Product Mix, Segments & Returns", color="#CBD5E1",
                fontsize=9, va="center")
    ax_hdr.add_patch(FancyBboxPatch((0.71, 0.24), 0.13, 0.52, boxstyle="round,pad=0.01,rounding_size=0.02",
                                    facecolor="#2A4A73", edgecolor="none", transform=ax_hdr.transAxes))
    ax_hdr.text(0.775, 0.50, "Executive Overview", color="#CBD5E1", fontsize=8.8, ha="center", va="center")
    ax_hdr.add_patch(FancyBboxPatch((0.855, 0.24), 0.125, 0.52, boxstyle="round,pad=0.01,rounding_size=0.02",
                                    facecolor=BLUE, edgecolor="none", transform=ax_hdr.transAxes))
    ax_hdr.text(0.918, 0.50, "Product & Customers", color="white", fontsize=8.8, fontweight="bold", ha="center", va="center")

    # 3 KPI Cards
    kpis = [
        ("TOTAL PROFIT", f"€{total_profit:,.0f}", f"On €{total_rev:,.0f} net revenue", NAVY),
        ("PROFIT MARGIN %", f"{margin_pct:.1f}%", "Highest margin in Audio & Peripherals", TEAL),
        ("RETURN RATE %", f"{ret_rate:.2f}%", "171 returned lines out of 3,681", CORAL),
    ]
    for idx, (title, main_val, sub_val, accent) in enumerate(kpis):
        x0 = 0.02 + idx * 0.327
        ax_k = fig.add_axes([x0, 0.72, 0.305, 0.145])
        ax_k.set_facecolor(CARD_BG)
        ax_k.set_xticks([]); ax_k.set_yticks([])
        for s in ax_k.spines.values():
            s.set_edgecolor(BORDER); s.set_linewidth(1)
        ax_k.add_patch(patches.Rectangle((0, 0), 0.018, 1, transform=ax_k.transAxes, color=accent))
        ax_k.text(0.06, 0.78, title, fontsize=8.2, fontweight="bold", color=TEXT_MUTED)
        ax_k.text(0.06, 0.43, main_val, fontsize=19, fontweight="bold", color=TEXT_DARK)
        ax_k.text(0.06, 0.14, sub_val, fontsize=8.2, color=TEXT_MUTED)

    # Left: Top 10 Products by Revenue
    ax_top = fig.add_axes([0.145, 0.08, 0.36, 0.56])
    ax_top.set_facecolor(CARD_BG)
    top10 = sorted(prod_rev.items(), key=lambda kv: kv[1], reverse=True)[:10][::-1]
    p_names = [k for k, _ in top10]
    p_vals = [v / 1000 for _, v in top10]
    bars = ax_top.barh(p_names, p_vals, color=[NAVY if i >= 7 else BLUE for i in range(len(p_names))], height=0.62)
    for b, v in zip(bars, p_vals):
        ax_top.text(v + 2.5, b.get_y() + b.get_height() / 2, f"€{v:,.1f}K", va="center", fontsize=8, color=TEXT_DARK)
    ax_top.set_xlim(0, max(p_vals) * 1.24)
    ax_top.set_title("Top 10 Products by Net Revenue (€K)", loc="left", fontsize=10.5, fontweight="bold", color=TEXT_DARK, pad=10)
    ax_top.tick_params(axis="y", labelsize=8.3)
    ax_top.tick_params(axis="x", labelsize=8)
    ax_top.spines["top"].set_visible(False); ax_top.spines["right"].set_visible(False)
    ax_top.spines["left"].set_color(BORDER); ax_top.spines["bottom"].set_color(BORDER)

    # Top Right: Customer Segment Revenue & AOV
    ax_seg = fig.add_axes([0.62, 0.415, 0.355, 0.225])
    ax_seg.set_facecolor(CARD_BG)
    segs = ["Consumer", "SMB", "Corporate"]
    s_rev = [seg_rev[s] / 1000 for s in segs]
    s_aov = [seg_rev[s] / len(seg_orders[s]) for s in segs]
    bars_s = ax_seg.barh(segs, s_rev, color=[BLUE, TEAL, NAVY], height=0.52)
    for b, rev_k, aov_v in zip(bars_s, s_rev, s_aov):
        ax_seg.text(rev_k + 10, b.get_y() + b.get_height() / 2,
                    f"€{rev_k:,.0f}K  (AOV: €{aov_v:,.0f})", va="center", fontsize=8.3, color=TEXT_DARK)
    ax_seg.set_xlim(0, max(s_rev) * 1.45)
    ax_seg.set_title("Revenue & Avg Order Value by Customer Segment", loc="left", fontsize=10, fontweight="bold", color=TEXT_DARK, pad=8)
    ax_seg.tick_params(axis="y", labelsize=8.8)
    ax_seg.spines["top"].set_visible(False); ax_seg.spines["right"].set_visible(False)
    ax_seg.spines["left"].set_color(BORDER); ax_seg.spines["bottom"].set_color(BORDER)

    # Bottom Right: Return Rate % by Subcategory (Top 7)
    ax_ret = fig.add_axes([0.62, 0.08, 0.355, 0.24])
    ax_ret.set_facecolor(CARD_BG)
    sub_rates = sorted(
        [(sc, sub_ret[sc] / sub_total[sc] * 100) for sc in sub_total],
        key=lambda kv: kv[1],
        reverse=True,
    )[:7][::-1]
    sc_names = [k for k, _ in sub_rates]
    sc_vals = [v for _, v in sub_rates]
    bars_r = ax_ret.barh(sc_names, sc_vals, color=[CORAL if v >= 5.0 else "#94A3B8" for v in sc_vals], height=0.58)
    for b, v in zip(bars_r, sc_vals):
        ax_ret.text(v + 0.15, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=8, color=TEXT_DARK)
    ax_ret.set_xlim(0, max(sc_vals) * 1.25)
    ax_ret.set_title("Return Rate % by Subcategory (Top 7)", loc="left", fontsize=10, fontweight="bold", color=TEXT_DARK, pad=8)
    ax_ret.tick_params(axis="y", labelsize=8.1)
    ax_ret.spines["top"].set_visible(False); ax_ret.spines["right"].set_visible(False)
    ax_ret.spines["left"].set_color(BORDER); ax_ret.spines["bottom"].set_color(BORDER)

    fig.savefig(ASSETS_DIR / "preview_page2_insights.png", dpi=130, facecolor=SLATE_BG)
    plt.close(fig)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    products, customers, sales = load_data()
    build_background("bg_page1_overview.png", 1)
    build_background("bg_page2_insights.png", 2)
    build_star_schema()
    render_page1(products, customers, sales)
    render_page2(products, customers, sales)
    print("Rendered all assets in:", ASSETS_DIR)


if __name__ == "__main__":
    main()

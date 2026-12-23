"""Generate realistic raw (messy) and clean Star Schema CSV datasets for the Power BI project."""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "clean"

PRODUCTS = [
    ("P001", "AeroBook 14 Pro", "Laptops & Tablets", "Ultrabooks", "NordTech", 680.0, 999.0),
    ("P002", "AeroBook 16 Studio", "Laptops & Tablets", "Ultrabooks", "NordTech", 920.0, 1349.0),
    ("P003", "WorkMate 15 G4", "Laptops & Tablets", "Business Laptops", "Krono", 540.0, 799.0),
    ("P004", "WorkMate 14 Lite", "Laptops & Tablets", "Business Laptops", "Krono", 430.0, 649.0),
    ("P005", "SlateTab 11", "Laptops & Tablets", "Tablets", "NordTech", 260.0, 419.0),
    ("P006", "SlateTab Mini", "Laptops & Tablets", "Tablets", "Krono", 185.0, 299.0),
    ("P007", "QuietWave ANC", "Audio", "Wireless Headphones", "SoundCorex", 85.0, 179.0),
    ("P008", "StudioBuds Pro", "Audio", "Wireless Headphones", "SoundCorex", 48.0, 119.0),
    ("P009", "PulseBox Mini", "Audio", "Bluetooth Speakers", "VibeAudio", 32.0, 79.0),
    ("P010", "PulseBox Home", "Audio", "Bluetooth Speakers", "VibeAudio", 72.0, 159.0),
    ("P011", "ClearCast USB Mic", "Audio", "Microphones", "SoundCorex", 45.0, 109.0),
    ("P012", "VoicePro Desk Mic", "Audio", "Microphones", "VibeAudio", 62.0, 139.0),
    ("P013", "KeyCraft TKL Mech", "Peripherals", "Mechanical Keyboards", "ClickLab", 52.0, 119.0),
    ("P014", "KeyCraft LowProfile", "Peripherals", "Mechanical Keyboards", "ClickLab", 64.0, 139.0),
    ("P015", "GlidePro Wireless", "Peripherals", "Wireless Mice", "ClickLab", 28.0, 69.0),
    ("P016", "ErgoVertical Mouse", "Peripherals", "Wireless Mice", "Krono", 34.0, 79.0),
    ("P017", "SharpCam 1080p", "Peripherals", "Webcams", "NordTech", 26.0, 59.0),
    ("P018", "SharpCam 4K HDR", "Peripherals", "Webcams", "NordTech", 58.0, 129.0),
    ("P019", "ViewEdge 27 4K", "Monitors & Docks", "4K Monitors", "OptiView", 240.0, 399.0),
    ("P020", "ViewEdge 32 Ultra", "Monitors & Docks", "4K Monitors", "OptiView", 360.0, 589.0),
    ("P021", "ViewEdge 24 Office", "Monitors & Docks", "4K Monitors", "Krono", 145.0, 249.0),
    ("P022", "DockOne 9-in-1", "Monitors & Docks", "USB-C Hubs", "ClickLab", 29.0, 69.0),
    ("P023", "DockOne Dual HDMI", "Monitors & Docks", "USB-C Hubs", "NordTech", 44.0, 99.0),
    ("P024", "TravelHub Compact", "Monitors & Docks", "USB-C Hubs", "ClickLab", 19.0, 45.0),
]

PRODUCT_WEIGHTS = [
    2.5, 1.5, 3.0, 3.2, 2.8, 2.4,
    5.5, 6.2, 4.5, 2.8, 2.6, 1.8,
    5.2, 3.8, 7.0, 4.0, 4.4, 2.5,
    3.4, 2.0, 3.8, 5.8, 4.0, 5.0,
]

COUNTRIES = [
    ("Poland", ["Warsaw", "Krakow", "Wroclaw", "Gdansk", "Poznan"], 0.34),
    ("Germany", ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne"], 0.28),
    ("Czechia", ["Prague", "Brno", "Ostrava"], 0.14),
    ("France", ["Paris", "Lyon", "Lille"], 0.13),
    ("Netherlands", ["Amsterdam", "Rotterdam", "Utrecht"], 0.11),
]

SEGMENTS = [("Consumer", 0.58), ("SMB", 0.27), ("Corporate", 0.15)]

MONTH_SEASONALITY = {
    1: 0.90, 2: 0.78, 3: 0.95, 4: 0.98, 5: 1.02, 6: 0.96,
    7: 0.86, 8: 0.88, 9: 1.05, 10: 1.12, 11: 1.42, 12: 1.48,
}

RETURN_PROB_BY_SUBCAT = {
    "Wireless Headphones": 0.068,
    "Webcams": 0.055,
    "Mechanical Keyboards": 0.042,
    "4K Monitors": 0.052,
    "Tablets": 0.038,
    "Ultrabooks": 0.031,
    "Business Laptops": 0.025,
    "Bluetooth Speakers": 0.045,
    "Microphones": 0.048,
    "Wireless Mice": 0.032,
    "USB-C Hubs": 0.028,
}


def weighted_choice(rng: random.Random, items_with_weights):
    items = [x[0] for x in items_with_weights]
    weights = [x[1] for x in items_with_weights]
    return rng.choices(items, weights=weights, k=1)[0]


def messy_city(rng: random.Random, city: str) -> str:
    style = rng.random()
    if style < 0.12:
        return f"  {city.lower()} "
    if style < 0.22:
        return city.upper()
    if style < 0.30:
        return f"{city.lower()}"
    return city


def messy_price(rng: random.Random, price: float) -> str:
    style = rng.random()
    if style < 0.25:
        return f"EUR {price:.2f}"
    if style < 0.45:
        return f"{price:.2f}".replace(".", ",") + " €"
    if style < 0.60:
        return f" €{price:.2f} "
    return f"{price:.2f}"


def main() -> None:
    rng = random.Random(SEED)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate DimCustomers (420 customers)
    customers = []
    start_signup = date(2022, 6, 1)
    for idx in range(1, 421):
        cid = f"C{idx:04d}"
        country_name, cities, _ = rng.choices(
            COUNTRIES, weights=[c[2] for c in COUNTRIES], k=1
        )[0]
        city = rng.choice(cities)
        segment = weighted_choice(rng, SEGMENTS)
        signup = start_signup + timedelta(days=rng.randint(0, 1050))
        customers.append((cid, segment, country_name, city, signup.isoformat()))

    # 2. Generate DimDate (2024-01-01 to 2025-12-31)
    dates = []
    cur = date(2024, 1, 1)
    end = date(2025, 12, 31)
    while cur <= end:
        quarter = f"Q{(cur.month - 1) // 3 + 1}"
        dates.append({
            "Date": cur.isoformat(),
            "Year": cur.year,
            "Quarter": quarter,
            "MonthNum": cur.month,
            "MonthName": cur.strftime("%b"),
            "YearMonth": cur.strftime("%Y-%m"),
            "DayOfWeek": cur.strftime("%a"),
            "IsWeekend": cur.weekday() >= 5,
        })
        cur += timedelta(days=1)

    # 3. Generate FactSales across 2024 and 2025
    clean_orders = []
    returns_rows = []
    order_seq = 10001
    line_seq = 1

    # Map customer signup dates so orders happen after signup (realistic!)
    customer_pool_by_year = {
        2024: [c for c in customers if c[4] <= "2024-11-30"],
        2025: customers,
    }

    for year in (2024, 2025):
        # 2025 has ~18% more order volume + slightly more Mobile App share
        base_orders_per_month = 88 if year == 2024 else 104
        for month in range(1, 13):
            n_orders = int(round(base_orders_per_month * MONTH_SEASONALITY[month] * rng.uniform(0.95, 1.05)))
            days_in_month = 29 if (year == 2024 and month == 2) else (
                28 if month == 2 else (30 if month in (4, 6, 9, 11) else 31)
            )
            for _ in range(n_orders):
                day = rng.randint(1, days_in_month)
                order_dt = date(year, month, day)
                eligible = [c for c in customer_pool_by_year[year] if c[4] <= order_dt.isoformat()]
                if not eligible:
                    eligible = customer_pool_by_year[year]
                cust = rng.choice(eligible)
                cid, segment, country, _, _ = cust

                mobile_prob = 0.31 if year == 2024 else 0.41
                channel = "Mobile App" if rng.random() < mobile_prob else "Website"
                order_id = f"ORD-{year}-{order_seq}"
                order_seq += 1

                # Multi-line baskets: Corporate & SMB buy more lines
                if segment == "Corporate":
                    n_lines = rng.choices([1, 2, 3, 4], weights=[0.30, 0.35, 0.25, 0.10], k=1)[0]
                elif segment == "SMB":
                    n_lines = rng.choices([1, 2, 3], weights=[0.48, 0.37, 0.15], k=1)[0]
                else:
                    n_lines = rng.choices([1, 2, 3], weights=[0.68, 0.25, 0.07], k=1)[0]

                chosen_products = rng.choices(PRODUCTS, weights=PRODUCT_WEIGHTS, k=n_lines)
                # Deduplicate products inside same order
                seen_pids = set()
                unique_products = []
                for p in chosen_products:
                    if p[0] not in seen_pids:
                        seen_pids.add(p[0])
                        unique_products.append(p)

                for prod in unique_products:
                    pid, _, cat, subcat, _, unit_cost, list_price = prod
                    if segment == "Corporate":
                        qty = rng.choices([1, 2, 3, 5], weights=[0.35, 0.30, 0.20, 0.15], k=1)[0]
                        disc = rng.choices([0.00, 0.05, 0.10, 0.15], weights=[0.20, 0.35, 0.30, 0.15], k=1)[0]
                    elif segment == "SMB":
                        qty = rng.choices([1, 2, 3], weights=[0.55, 0.30, 0.15], k=1)[0]
                        disc = rng.choices([0.00, 0.05, 0.10], weights=[0.45, 0.35, 0.20], k=1)[0]
                    else:
                        qty = rng.choices([1, 2], weights=[0.84, 0.16], k=1)[0]
                        disc = rng.choices([0.00, 0.05, 0.10], weights=[0.68, 0.22, 0.10], k=1)[0]

                    # November promo slightly higher discount
                    if month == 11 and disc < 0.15 and rng.random() < 0.4:
                        disc = round(disc + 0.05, 2)

                    gross = round(qty * list_price, 2)
                    net_sales = round(gross * (1.0 - disc), 2)
                    cost_amount = round(qty * unit_cost, 2)
                    profit = round(net_sales - cost_amount, 2)

                    # Return flag
                    ret_p = RETURN_PROB_BY_SUBCAT.get(subcat, 0.035)
                    if segment == "Corporate":
                        ret_p *= 0.65
                    is_returned = rng.random() < ret_p

                    line_id = f"OL-{line_seq:05d}"
                    line_seq += 1

                    clean_orders.append({
                        "OrderLineID": line_id,
                        "OrderID": order_id,
                        "OrderDate": order_dt.isoformat(),
                        "ProductID": pid,
                        "CustomerID": cid,
                        "SalesChannel": channel,
                        "Quantity": qty,
                        "UnitPrice": f"{list_price:.2f}",
                        "DiscountPct": f"{disc:.2f}",
                        "NetSales": f"{net_sales:.2f}",
                        "CostAmount": f"{cost_amount:.2f}",
                        "Profit": f"{profit:.2f}",
                        "IsReturned": "TRUE" if is_returned else "FALSE",
                    })

                    if is_returned:
                        reason = rng.choices(
                            ["Defective / DOA", "Changed mind", "Wrong compatibility", "Shipping damage"],
                            weights=[0.30, 0.38, 0.22, 0.10],
                            k=1,
                        )[0]
                        returns_rows.append({
                            "ReturnID": f"RET-{len(returns_rows) + 1:04d}",
                            "OrderLineID": line_id,
                            "ReturnReason": reason,
                        })

    # Write CLEAN tables (Star Schema)
    with (CLEAN_DIR / "DimProducts.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ProductID", "ProductName", "Category", "Subcategory", "Brand", "UnitCost", "ListPrice"])
        for p in PRODUCTS:
            w.writerow([p[0], p[1], p[2], p[3], p[4], f"{p[5]:.2f}", f"{p[6]:.2f}"])

    with (CLEAN_DIR / "DimCustomers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["CustomerID", "CustomerSegment", "Country", "City", "SignupDate"])
        for c in customers:
            w.writerow(c)

    with (CLEAN_DIR / "DimDate.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Date", "Year", "Quarter", "MonthNum", "MonthName", "YearMonth", "DayOfWeek", "IsWeekend"])
        w.writeheader()
        w.writerows(dates)

    with (CLEAN_DIR / "FactSales.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "OrderLineID", "OrderID", "OrderDate", "ProductID", "CustomerID",
                "SalesChannel", "Quantity", "UnitPrice", "DiscountPct",
                "NetSales", "CostAmount", "Profit", "IsReturned",
            ],
        )
        w.writeheader()
        w.writerows(clean_orders)

    # Write RAW (messy) tables for Power Query pipeline
    with (RAW_DIR / "products_raw.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ProductID", "ProductName", "Category_Subcategory", "Brand", "UnitCost", "ListPrice"])
        for p in PRODUCTS:
            w.writerow([
                p[0],
                f" {p[1]} " if rng.random() < 0.2 else p[1],
                f"{p[2]} | {p[3]}",
                p[4],
                messy_price(rng, p[5]),
                messy_price(rng, p[6]),
            ])

    with (RAW_DIR / "customers_raw.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["CustomerID", "CustomerSegment", "Country", "City", "SignupDate"])
        for c in customers:
            w.writerow([c[0], c[1], c[2], messy_city(rng, c[3]), c[4]])

    with (RAW_DIR / "returns.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ReturnID", "OrderLineID", "ReturnReason"])
        w.writeheader()
        w.writerows(returns_rows)

    for year in (2024, 2025):
        year_rows = [r for r in clean_orders if r["OrderDate"].startswith(str(year))]
        raw_rows = []
        prev_order_id = None
        for r in year_rows:
            dt_obj = date.fromisoformat(r["OrderDate"])
            # Mix date formatting occasionally (YYYY-MM-DD vs DD/MM/YYYY)
            dt_str = dt_obj.strftime("%d/%m/%Y") if rng.random() < 0.20 else r["OrderDate"]
            # Blank SalesChannel on continuation lines so Fill Down works cleanly
            channel_val = "" if r["OrderID"] == prev_order_id else r["SalesChannel"]
            prev_order_id = r["OrderID"]

            raw_entry = {
                "OrderLineID": r["OrderLineID"],
                "OrderID": r["OrderID"],
                "OrderDate": dt_str,
                "ProductID": r["ProductID"],
                "CustomerID": r["CustomerID"],
                "SalesChannel": channel_val,
                "Quantity": r["Quantity"],
                "UnitPrice": messy_price(rng, float(r["UnitPrice"])),
                "DiscountPct": r["DiscountPct"],
            }
            raw_rows.append(raw_entry)
            # Inject ~1.5% duplicate lines for Remove Duplicates step
            if rng.random() < 0.015:
                raw_rows.append(dict(raw_entry))

        with (RAW_DIR / f"orders_{year}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(
                f,
                fieldnames=[
                    "OrderLineID", "OrderID", "OrderDate", "ProductID", "CustomerID",
                    "SalesChannel", "Quantity", "UnitPrice", "DiscountPct",
                ],
            )
            w.writeheader()
            w.writerows(raw_rows)

    # Print quick summary stats
    total_rev = sum(float(r["NetSales"]) for r in clean_orders)
    rev_2024 = sum(float(r["NetSales"]) for r in clean_orders if r["OrderDate"].startswith("2024"))
    rev_2025 = sum(float(r["NetSales"]) for r in clean_orders if r["OrderDate"].startswith("2025"))
    total_profit = sum(float(r["Profit"]) for r in clean_orders)
    total_orders = len({r["OrderID"] for r in clean_orders})
    print(f"Generated {len(clean_orders)} order lines across {total_orders} orders.")
    print(f"2024 Revenue: €{rev_2024:,.2f} | 2025 Revenue: €{rev_2025:,.2f} (YoY: {(rev_2025-rev_2024)/rev_2024*100:.1f}%)")
    print(f"Total Revenue: €{total_rev:,.2f} | Profit: €{total_profit:,.2f} ({total_profit/total_rev*100:.1f}% margin)")
    print(f"Returns: {len(returns_rows)} ({len(returns_rows)/len(clean_orders)*100:.2f}%)")


if __name__ == "__main__":
    main()

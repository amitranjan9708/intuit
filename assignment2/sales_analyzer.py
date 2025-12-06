"""
Sales data analyzer using functional programming patterns.
"""

import csv
from functools import reduce
from collections import defaultdict
from typing import List, Dict, Any


def load_csv(filepath: str) -> List[Dict[str, Any]]:
    """Load CSV and convert to list of dicts with proper types"""
    records = []
    
    with open(filepath, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            record = {

                'order_id': int(row['order_id']),
                'product': row['product'],
                'category': row['category'],
                'quantity': int(row['quantity']),
                'unit_price': float(row['unit_price']),
                'date': row['date'],
                'region': row['region'],
                'salesperson': row['salesperson']
            }

            record['total'] = record['quantity'] * record['unit_price']

            records.append(record)
    
    return records


def total_revenue(data: List[Dict]) -> float:
    return reduce(lambda acc, r: acc + r['total'], data, 0.0)


def revenue_by_category(data: List[Dict]) -> Dict[str, float]:
    result = defaultdict(float)
    for record in data:
        result[record['category']] += record['total']

    return dict(result)


def revenue_by_region(data: List[Dict]) -> Dict[str, float]:
    result = defaultdict(float)
    for record in data:

        result[record['region']] += record['total']

    return dict(result)


def sales_by_salesperson(data: List[Dict]) -> Dict[str, Dict]:
    """Returns revenue, order count, and avg per salesperson"""
    grouped = defaultdict(list)
    for record in data:
        grouped[record['salesperson']].append(record)
    
    stats = {}
    for person, orders in grouped.items():
        total = sum(o['total'] for o in orders)
        count = len(orders)
        stats[person] = {
            'total_revenue': total,
            'order_count': count,
            'avg_order_value': total / count if count > 0 else 0
        }
    
    return stats


def top_products_by_revenue(data: List[Dict], n: int = 5) -> List[tuple]:
    product_revenue = defaultdict(float)
    for record in data:
        product_revenue[record['product']] += record['total']
    
    sorted_products = sorted(
        product_revenue.items(), 
        key=lambda x: x[1], 
        reverse=True
    )
    return sorted_products[:n]


def filter_by_category(data: List[Dict], category: str) -> List[Dict]:
    return list(filter(lambda r: r['category'] == category, data))


def filter_by_date_range(data: List[Dict], start: str, end: str) -> List[Dict]:

    return list(filter(lambda r: start <= r['date'] <= end, data))


def avg_order_value(data: List[Dict]) -> float:
    if not data:

        return 0.0
    total = reduce(lambda acc, r: acc + r['total'], data, 0.0)
    return total / len(data)


def quantity_sold_by_product(data: List[Dict]) -> Dict[str, int]:
    result = defaultdict(int)
    for record in data:
        result[record['product']] += record['quantity']
    return dict(result)


def orders_per_day(data: List[Dict]) -> Dict[str, int]:
    result = defaultdict(int)
    for record in data:

        result[record['date']] += 1
    return dict(result)


def highest_value_order(data: List[Dict]) -> Dict:
    if not data:
        return {}
    return reduce(lambda a, b: a if a['total'] > b['total'] else b, data)


def category_stats(data: List[Dict]) -> Dict[str, Dict]:
    """Returns revenue, order count, avg order, units sold per category"""
    grouped = defaultdict(list)
    for record in data:
        grouped[record['category']].append(record)
    
    stats = {}
    for cat, records in grouped.items():
        rev = sum(r['total'] for r in records)
        qty = sum(r['quantity'] for r in records)
        cnt = len(records)
        stats[cat] = {
            'revenue': rev,
            'order_count': cnt,
            'avg_order': rev / cnt if cnt else 0,
            'units_sold': qty
        }
    
    return stats


def monthly_revenue(data: List[Dict]) -> Dict[str, float]:
    result = defaultdict(float)

    for record in data:
        month_key = record['date'][:7]

        result[month_key] += record['total']
    return dict(result)


def format_currency(amount: float) -> str:
    return f"${amount:,.2f}"


def print_separator(char="-", length=60):
    print(char * length)


def run_analysis(filepath: str):
    print("\n" + "=" * 60)
    print("SALES DATA ANALYSIS REPORT")

    print("=" * 60)
    
    data = load_csv(filepath)
    print(f"\nLoaded {len(data)} records from {filepath}")
    
    print_separator()
    print("1. TOTAL REVENUE")
    print_separator()
    total = total_revenue(data)
    print(f"   Total: {format_currency(total)}")
    
    print_separator()
    print("2. REVENUE BY CATEGORY")

    print_separator()
    by_cat = revenue_by_category(data)
    for cat, rev in sorted(by_cat.items(), key=lambda x: x[1], reverse=True):
        print(f"   {cat:<20} {format_currency(rev)}")
    
    print_separator()
    print("3. REVENUE BY REGION")
    print_separator()
    by_region = revenue_by_region(data)
    for region, rev in sorted(by_region.items(), key=lambda x: x[1], reverse=True):
        print(f"   {region:<10} {format_currency(rev)}")
    
    print_separator()
    print("4. SALESPERSON PERFORMANCE")
    print_separator()
    sp_stats = sales_by_salesperson(data)
    for person, stats in sorted(sp_stats.items(), key=lambda x: x[1]['total_revenue'], reverse=True):
        print(f"   {person}:")
        print(f"      Revenue: {format_currency(stats['total_revenue'])}")
        print(f"      Orders: {stats['order_count']}")
        print(f"      Avg Order: {format_currency(stats['avg_order_value'])}")
    
    print_separator()
    print("5. TOP 5 PRODUCTS BY REVENUE")
    print_separator()
    top_prods = top_products_by_revenue(data, 5)
    for i, (product, rev) in enumerate(top_prods, 1):
        print(f"   {i}. {product:<20} {format_currency(rev)}")
    


    print_separator()

    print("6. CATEGORY STATISTICS")
    print_separator()
    cat_stats = category_stats(data)
    for cat, stats in cat_stats.items():
        print(f"   {cat}:")
        print(f"      Revenue: {format_currency(stats['revenue'])}")
        print(f"      Orders: {stats['order_count']}")
        print(f"      Avg Order: {format_currency(stats['avg_order'])}")
        print(f"      Units Sold: {stats['units_sold']}")
    



    print_separator()

    print("7. HIGHEST VALUE ORDER")
    print_separator()
    top_order = highest_value_order(data)
    print(f"   Order #{top_order['order_id']}")
    print(f"   Product: {top_order['product']}")
    print(f"   Quantity: {top_order['quantity']}")
    print(f"   Total: {format_currency(top_order['total'])}")
    


    print_separator()
    print("8. AVERAGE ORDER VALUE")
    print_separator()
    avg = avg_order_value(data)
    print(f"   Overall Average: {format_currency(avg)}")
    


    print_separator()
    print("9. ELECTRONICS CATEGORY DEEP DIVE")
    print_separator()
    electronics = filter_by_category(data, "Electronics")
    elec_revenue = total_revenue(electronics)
    print(f"   Total Electronics Revenue: {format_currency(elec_revenue)}")
    print(f"   Electronics Orders: {len(electronics)}")
    elec_top = top_products_by_revenue(electronics, 3)
    print("   Top Electronics Products:")
    for prod, rev in elec_top:
        print(f"      - {prod}: {format_currency(rev)}")
    

    
    print_separator()
    print("10. ORDERS IN LATE JANUARY (25th-30th)")
    print_separator()
    late_jan = filter_by_date_range(data, "2024-01-25", "2024-01-30")
    print(f"   Orders in range: {len(late_jan)}")
    print(f"   Revenue: {format_currency(total_revenue(late_jan))}")
    
    print("\n" + "=" * 60)
    print("END OF REPORT")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    import os
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "sales_data.csv")
    
    run_analysis(csv_path)

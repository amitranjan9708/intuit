import unittest
import tempfile
import os
from sales_analyzer import (
    load_csv,
    total_revenue,
    revenue_by_category,
    revenue_by_region,
    sales_by_salesperson,
    top_products_by_revenue,
    filter_by_category,
    filter_by_date_range,
    avg_order_value,
    quantity_sold_by_product,
    highest_value_order,
    category_stats,
    format_currency
)


class TestDataLoading(unittest.TestCase):
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.csv', 
            delete=False,
            newline=''
        )
        self.temp_file.write(
            "order_id,product,category,quantity,unit_price,date,region,salesperson\n"
            "1,Widget,Tech,2,100.00,2024-01-01,North,John\n"
            "2,Gadget,Tech,1,200.00,2024-01-02,South,Jane\n"
            "3,Chair,Furniture,3,50.00,2024-01-03,North,John\n"
        )
        self.temp_file.close()
    
    def tearDown(self):
        os.unlink(self.temp_file.name)
    
    def test_load_csv_record_count(self):
        data = load_csv(self.temp_file.name)
        self.assertEqual(len(data), 3)
    
    def test_load_csv_types(self):
        data = load_csv(self.temp_file.name)
        record = data[0]
        
        self.assertIsInstance(record['order_id'], int)
        self.assertIsInstance(record['quantity'], int)
        self.assertIsInstance(record['unit_price'], float)
        self.assertIsInstance(record['product'], str)
    
    def test_load_csv_calculates_total(self):
        data = load_csv(self.temp_file.name)
        self.assertEqual(data[0]['total'], 200.0)


class TestRevenueCalculations(unittest.TestCase):
    
    def setUp(self):
        self.sample_data = [
            {'product': 'A', 'category': 'Cat1', 'region': 'North', 
             'quantity': 2, 'unit_price': 10, 'total': 20, 
             'salesperson': 'John', 'date': '2024-01-01', 'order_id': 1},
            {'product': 'B', 'category': 'Cat1', 'region': 'South', 
             'quantity': 1, 'unit_price': 30, 'total': 30, 
             'salesperson': 'Jane', 'date': '2024-01-02', 'order_id': 2},
            {'product': 'C', 'category': 'Cat2', 'region': 'North', 
             'quantity': 5, 'unit_price': 8, 'total': 40, 
             'salesperson': 'John', 'date': '2024-01-03', 'order_id': 3},
        ]
    
    def test_total_revenue(self):
        result = total_revenue(self.sample_data)
        self.assertEqual(result, 90.0)
    
    def test_total_revenue_empty(self):
        result = total_revenue([])
        self.assertEqual(result, 0.0)
    
    def test_revenue_by_category(self):
        result = revenue_by_category(self.sample_data)
        self.assertEqual(result['Cat1'], 50.0)
        self.assertEqual(result['Cat2'], 40.0)
    
    def test_revenue_by_region(self):
        result = revenue_by_region(self.sample_data)
        self.assertEqual(result['North'], 60.0)
        self.assertEqual(result['South'], 30.0)


class TestSalespersonStats(unittest.TestCase):
    
    def setUp(self):
        self.data = [
            {'salesperson': 'Alice', 'total': 100, 'order_id': 1},
            {'salesperson': 'Alice', 'total': 200, 'order_id': 2},
            {'salesperson': 'Bob', 'total': 150, 'order_id': 3},
        ]
    
    def test_salesperson_revenue(self):
        result = sales_by_salesperson(self.data)
        self.assertEqual(result['Alice']['total_revenue'], 300)
        self.assertEqual(result['Bob']['total_revenue'], 150)
    
    def test_salesperson_order_count(self):
        result = sales_by_salesperson(self.data)
        self.assertEqual(result['Alice']['order_count'], 2)
        self.assertEqual(result['Bob']['order_count'], 1)
    
    def test_salesperson_avg(self):
        result = sales_by_salesperson(self.data)
        self.assertEqual(result['Alice']['avg_order_value'], 150.0)
        self.assertEqual(result['Bob']['avg_order_value'], 150.0)


class TestTopProducts(unittest.TestCase):
    
    def setUp(self):
        self.data = [
            {'product': 'X', 'total': 500},
            {'product': 'Y', 'total': 300},
            {'product': 'Z', 'total': 800},
            {'product': 'X', 'total': 200},
        ]
    
    def test_top_products(self):
        result = top_products_by_revenue(self.data, n=2)
        self.assertEqual(result[0], ('Z', 800))
        self.assertEqual(result[1], ('X', 700))
    
    def test_top_products_all(self):
        result = top_products_by_revenue(self.data, n=10)
        self.assertEqual(len(result), 3)


class TestFiltering(unittest.TestCase):
    
    def setUp(self):
        self.data = [
            {'category': 'Electronics', 'date': '2024-01-10', 'order_id': 1},
            {'category': 'Furniture', 'date': '2024-01-15', 'order_id': 2},
            {'category': 'Electronics', 'date': '2024-01-20', 'order_id': 3},
            {'category': 'Electronics', 'date': '2024-01-25', 'order_id': 4},
        ]
    
    def test_filter_by_category(self):
        result = filter_by_category(self.data, 'Electronics')
        self.assertEqual(len(result), 3)
        for r in result:
            self.assertEqual(r['category'], 'Electronics')
    
    def test_filter_by_category_none_found(self):
        result = filter_by_category(self.data, 'Nonexistent')
        self.assertEqual(len(result), 0)
    
    def test_filter_by_date_range(self):
        result = filter_by_date_range(self.data, '2024-01-12', '2024-01-22')
        self.assertEqual(len(result), 2)
        order_ids = [r['order_id'] for r in result]
        self.assertIn(2, order_ids)
        self.assertIn(3, order_ids)
    
    def test_filter_by_date_inclusive(self):
        result = filter_by_date_range(self.data, '2024-01-10', '2024-01-10')
        self.assertEqual(len(result), 1)


class TestAggregations(unittest.TestCase):
    
    def setUp(self):
        self.data = [
            {'product': 'A', 'quantity': 5, 'total': 100},
            {'product': 'B', 'quantity': 3, 'total': 200},
            {'product': 'A', 'quantity': 2, 'total': 50},
        ]
    
    def test_avg_order_value(self):
        result = avg_order_value(self.data)

        expected = (100 + 200 + 50) / 3
        self.assertAlmostEqual(result, expected)
    
    def test_avg_order_value_empty(self):
        result = avg_order_value([])
        self.assertEqual(result, 0.0)
    
    def test_quantity_sold(self):
        result = quantity_sold_by_product(self.data)
        
        self.assertEqual(result['A'], 7)
        self.assertEqual(result['B'], 3)


class TestHighestOrder(unittest.TestCase):
    
    def test_highest_value_order(self):
        data = [
            {'order_id': 1, 'total': 100},
            {'order_id': 2, 'total': 500},
            {'order_id': 3, 'total': 250},
        ]
        result = highest_value_order(data)
        self.assertEqual(result['order_id'], 2)
        self.assertEqual(result['total'], 500)
    
    def test_highest_value_empty(self):
        result = highest_value_order([])
        self.assertEqual(result, {})


class TestCategoryStats(unittest.TestCase):
    
    def test_category_stats(self):
        data = [
            {'category': 'A', 'total': 100, 'quantity': 10},
            {'category': 'A', 'total': 200, 'quantity': 5},
            {'category': 'B', 'total': 50, 'quantity': 2},
        ]
        result = category_stats(data)
        
        self.assertEqual(result['A']['revenue'], 300)
        self.assertEqual(result['A']['order_count'], 2)
        self.assertEqual(result['A']['avg_order'], 150)
        self.assertEqual(result['A']['units_sold'], 15)
        
        self.assertEqual(result['B']['revenue'], 50)
        self.assertEqual(result['B']['order_count'], 1)


class TestFormatting(unittest.TestCase):
    
    def test_format_currency(self):
        self.assertEqual(format_currency(1234.56), "$1,234.56")
        self.assertEqual(format_currency(0), "$0.00")
        self.assertEqual(format_currency(1000000), "$1,000,000.00")


if __name__ == "__main__":
    unittest.main(verbosity=2)

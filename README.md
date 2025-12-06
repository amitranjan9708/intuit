# Python Coding Challenge

Two assignments demonstrating concurrent programming and data analysis in Python.

## Project Structure

```
intuit/
├── assignment1/           # Producer-Consumer Pattern
│   ├── producer_consumer.py
│   └── test_producer_consumer.py
├── assignment2/           # Sales Data Analysis
│   ├── sales_analyzer.py
│   ├── sales_data.csv
│   └── test_sales_analyzer.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.8+
- No external dependencies (uses standard library only)

## Setup

```bash
# clone the repo
git clone <repository-url>
cd intuit

# (optional) create virtual environment
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate
```

## Assignment 1: Producer-Consumer Pattern

Implements classic producer-consumer using threading and queue synchronization.

**Key features:**
- Thread-safe data containers
- Blocking queue for inter-thread communication
- Producer reads from source, Consumer writes to destination
- Uses Event for completion signaling

### Run the demo

```bash
cd assignment1
python producer_consumer.py
```

### Sample Output

```
==================================================
Starting Producer-Consumer Pipeline
Source items: 15
==================================================
[Producer] Started, reading from Source
[Consumer] Started, writing to Destination
[Producer] Produced: item_1 (queue size: 1)
[Consumer] Consumed: item_1 (remaining: 0)
[Producer] Produced: item_2 (queue size: 1)
...
[Producer] Finished. Total items produced: 15
[Consumer] Finished. Total items consumed: 15
==================================================
Pipeline Complete
Time elapsed: 0.XXXs
Items transferred: 15
==================================================
```

### Run tests

```bash
cd assignment1
python -m unittest test_producer_consumer -v
```

---

## Assignment 2: Sales Data Analysis

Performs various aggregation and grouping operations on CSV sales data using functional programming.

**Key features:**
- CSV parsing with type conversion
- Uses `reduce`, `filter`, `map` for functional style
- Multiple aggregation functions (by category, region, salesperson, etc.)
- Date range filtering
- Formatted report output

### Run the analysis

```bash
cd assignment2
python sales_analyzer.py
```

### Sample Output

```
============================================================
SALES DATA ANALYSIS REPORT
============================================================

Loaded 30 records from sales_data.csv
------------------------------------------------------------
1. TOTAL REVENUE
------------------------------------------------------------
   Total: $15,XXX.XX
------------------------------------------------------------
2. REVENUE BY CATEGORY
------------------------------------------------------------
   Electronics          $X,XXX.XX
   Furniture            $X,XXX.XX
   Office Supplies      $X,XXX.XX
...
============================================================
END OF REPORT
============================================================
```

### Run tests

```bash
cd assignment2
python -m unittest test_sales_analyzer -v
```

---

## Running All Tests

From the project root:

```bash
# run assignment 1 tests
python -m unittest assignment1.test_producer_consumer -v

# run assignment 2 tests
python -m unittest assignment2.test_sales_analyzer -v
```

Or run them individually from each folder.

## Implementation Notes

### Assignment 1
- `DataContainer`: Thread-safe wrapper around a list with lock protection
- `Producer`: Reads from source container, writes to shared queue
- `Consumer`: Reads from queue, writes to destination container
- `ProducerConsumerPipeline`: Orchestrates the workflow

### Assignment 2
- Pure functions for each analysis operation
- `load_csv()`: Parses CSV and converts types
- Various aggregation functions return dictionaries for easy inspection
- `run_analysis()`: Executes all queries and prints formatted report


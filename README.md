# Sales Performance Analytics
[![Tests](https://github.com/Emxq7/sales-data-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/Emxq7/sales-data-analysis/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A transaction-level analytics workflow for validating sales data, deriving revenue, calculating commercial performance indicators, and generating structured reports and business visualizations.

## Analysis outputs

- Transaction count, units sold, total revenue, and average transaction value.
- Product-level revenue, unit volume, and distinct order counts.
- Monthly revenue, transaction counts, and units sold.
- Top product by revenue and reporting-period boundaries.
- CSV and JSON KPI exports.
- Monthly revenue trend and product revenue charts.

## Data contract

The input CSV must contain:

| Field | Definition |
|---|---|
| `date` | Transaction date |
| `order_id` | Order identifier; multiple product lines may share an order |
| `product` | Product name |
| `quantity` | Units sold on the line; must be greater than zero |
| `unit_price` | Unit selling price; must be zero or greater |

The committed dataset is synthetic and exists to make the analysis reproducible. It does not represent a real company or customer.

## Requirements

- Python 3.10 or later
- pandas 2.x or later
- Matplotlib 3.7 or later

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run

```bash
python analysis.py
```

Custom input and output locations:

```bash
python analysis.py --input data/sales.csv --output output --top-n 8
```

## Outputs

The output directory contains:
- `key_metrics.csv` and `key_metrics.json`
- `revenue_by_product.csv`
- `revenue_by_month.csv`
- `monthly_revenue.png`
- `revenue_by_product.png`

## Data quality controls

The pipeline checks required columns, parses dates, converts numeric fields, removes incomplete records, rejects non-positive quantities and negative unit prices, and fails when no valid records remain. Monetary values are rounded to two decimal places for reporting.

## Tests

```bash
python -m unittest discover -s . -p "test_*.py" -v
```

Tests cover data validation, revenue derivation, aggregation logic, and end-to-end report generation.

## License

MIT. See [LICENSE](LICENSE).

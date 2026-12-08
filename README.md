# Retail Inventory Tracker

**MINS 325 — Business Programming | Final Project | Fall 2026**
California State University, Chico

---

## Business purpose

A small retail store manager tracks stock counts in a spreadsheet. Because
nothing calculates automatically, the manager cannot quickly answer the three
questions that drive daily decisions:

1. **How much money is tied up in inventory right now?**
2. **Which products are about to run out and need a reorder?**
3. **Which categories and products actually earn the store the most margin?**

Without those answers, reordering happens reactively — after a product has
already sold out — and cash sits in slow-moving stock. This program loads the
store's inventory file, validates and cleans the data, calculates the numbers,
and produces reports with concrete recommendations the manager can act on.

**Intended user:** a store manager or inventory clerk at a single-location
retail store.

---

## Features

| Feature | What it does |
|---|---|
| **Data import with validation** | Reads `inventory_data.csv`, rejects rows whose SKU does not match the store's required format, and reports what was rejected instead of crashing |
| **Data cleaning** | Strips `$` and `,` out of price fields, collapses repeated spaces in product names, and fixes names entered in all lowercase |
| **Inventory overview report** | Product count, units on hand, inventory value at cost, retail value, potential profit, and overall margin |
| **Low stock reorder report** | Lists every product at or below its reorder point, the suggested order quantity, and the total cost of that purchase order |
| **Category value report** | Shows which categories hold the store's money, with percentage share and a text bar chart |
| **Profit margin report** | Ranks the five highest-margin products |
| **Business recommendations** | Converts the numbers into four plain-language decisions: what to reorder, whether inventory is over-concentrated, what to promote, and what to mark down |
| **Product lookup** | Full detail on any single product by SKU (case-insensitive) |
| **Record a sale** | Reduces stock, calculates revenue, and warns when the sale drops a product to its reorder point |
| **Receive a shipment** | Increases stock and reports the inventory value added |
| **Add a new product** | Creates a product, validating the SKU format and rejecting duplicates |
| **Export to CSV** | Writes the updated inventory to `inventory_updated.csv` |
| **Export to JSON** | Writes the key business totals to `inventory_summary.json` for use by other systems |

---

## How to run

No external packages are required. The program uses only the Python standard
library (`csv`, `json`, `re`, `os`), so it runs on a clean Python 3
installation with no `pip install` step.

1. Keep `inventory_tracker.py` and `inventory_data.csv` in the same folder.
2. Open a terminal in that folder.
3. Run:

```
python inventory_tracker.py
```

On macOS or Linux, use `python3` instead of `python`.

4. Choose **option 1** to see all five reports. Use options 2–7 to look up
   products, record transactions, and export files. Option 8 quits.

**Requirements:** Python 3.6 or newer.

---

## Files in this project

| File | Purpose |
|---|---|
| `inventory_tracker.py` | The complete application |
| `inventory_data.csv` | Sample store inventory — 22 valid products across 5 categories, plus 2 deliberately invalid rows to demonstrate validation |
| `inventory_updated.csv` | Output file created by menu option 6 |
| `inventory_summary.json` | Output file created by menu option 7 |
| `README.md` | This file |
| `customer_validation.py` | Earlier in-class coursework, not part of this submission |
| `Week13_Class2_Student.ipynb` | Week 13 class notebook, not part of this submission |

---

## How the course requirements are met

| Requirement | Where it appears |
|---|---|
| **Functions** | `is_valid_sku`, `clean_money`, `clean_product_name`, `print_header`, the five `report_*` functions, the four `handle_*` functions, `main` |
| **Loops** | `for` loops in every report and total; the `while keep_running` menu loop |
| **Conditionals** | SKU validation, reorder checks, sale quantity checks, menu branching, concentration-risk and overstock thresholds |
| **Collections** | `self.products` is a **dictionary** keyed by SKU; `self.rejected_rows`, `low_stock`, and `overstocked` are **lists** |
| **Class with constructor, attributes, and instance methods** | `Product` — 7 attributes, plus `inventory_value()`, `retail_value()`, `profit_per_unit()`, `profit_margin()`, `needs_reorder()`, `suggested_order_quantity()`, `record_sale()`, `receive_shipment()`, `__str__()`. A second class, `Inventory`, manages the collection of products |
| **CSV / JSON file processing** | `load_from_csv()` reads with `csv.DictReader`; `save_to_csv()` writes with `csv.writer`; `export_summary_json()` writes with `json.dump` |
| **Regular expressions** | `SKU_PATTERN` validates SKU format; `MONEY_CLEANUP_PATTERN` strips currency symbols from prices; `EXTRA_SPACE_PATTERN` collapses whitespace in product names |
| **Business output** | Five reports ending in four specific, numbered recommendations |
| **Documentation** | Module docstring, a docstring on every class and method, section banners, and inline comments on the non-obvious logic |

---

## Sample output

```
====================================================================
INVENTORY OVERVIEW - CHICO CAMPUS STORE
====================================================================
Products stocked:        22
Total units on hand:     1179
Inventory value (cost):  $4,995.35
Retail value (if sold):  $16,401.71
Potential profit:        $11,406.36
Overall profit margin:   69.5%

Data quality check - 2 row(s) rejected during import:
   'elc-9999' -> SKU does not match the AAA-9999 format
   'OFF-50X5' -> SKU does not match the AAA-9999 format
```

```
====================================================================
BUSINESS RECOMMENDATIONS
====================================================================
1. Place a restock order for 8 product(s), costing about $1,403.95.
   Start with Laptop Stand (ELC-1005) - only 6 unit(s) left.
2. Electronics holds the largest share of inventory value at 32.3%.
   Inventory value is spread reasonably across categories.
3. Promote USB-C Charging Cable - the highest margin item at 78.8%.
   It earns $10.24 profit per unit, the best return on shelf space.
4. 3 product(s) are stocked at more than 3x their reorder point.
   Consider a markdown to free up cash, starting with Graphic T-Shirt.
```

---

## Business interpretation of the sample results

The store is holding **$4,995.35** of inventory at cost that would return
**$16,401.71** at full retail — a **69.5% blended margin**, healthy for general
retail.

Three findings drive action:

- **Eight of 22 products are at or below their reorder point**, and restocking
  them costs about **$1,404**, roughly 28% of current inventory value. Several
  are low-cost, high-margin items like sticky notes and sparkling water, where
  a stockout loses an easy sale, so the order should be placed now.
- **No single category dominates.** Electronics leads at 32.3% of inventory
  value, which is below the 40% concentration threshold the program flags, so
  the store is not over-exposed to one product line.
- **The highest-margin products are inexpensive accessories**, not the
  expensive electronics. USB-C cables return 78.8% margin on a $2.75 cost,
  while wireless earbuds return 63.0% on an $18.50 cost. Shifting shelf space
  and promotion toward accessories would raise profit per dollar invested.

Separately, **two rows failed validation on import**, confirming the data
quality problem that motivated the project: the spreadsheet already contains
malformed SKUs that a human would have to catch by eye.

---

## Note on AI assistance

AI assistance was used while developing this project. I reviewed, tested, and
can explain every part of the code, including the class design, the regular
expression patterns, the file reading and writing logic, and each calculation
used in the reports.

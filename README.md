# 📱 MobiMart Inventory Intelligence

## Overview

MobiMart Inventory Intelligence is a data-driven inventory allocation system designed to recommend weekly phone allocations across MobiMart stores.

The system combines historical sales analysis, demand forecasting, inventory information, product lifecycle risk, warehouse availability, store capacity, and a ₹4 crore inventory investment constraint.

---

## Business Problem

MobiMart operates multiple stores with different customer profiles and demand patterns.

The system answers:

- Which products should each store receive?
- How many units should be allocated?
- Which stores have high stockout risk?
- Which products are approaching end-of-life?
- How should inventory capital be allocated?
- How does the intelligent allocation compare with a naive sales-based approach?

---

## Project Structure

```text
MobiMart/
│
├── data/
│   ├── products.csv
│   ├── sales_history.csv
│   ├── stores.csv
│   ├── final_monday_allocation.csv
│   └── baseline_comparison.csv
│
├── notebooks/
│   └── 01_data_analysis.ipynb
│
├── dashboard/
│   └── app.py
│
├── src/
│   └── data_generator.py
│
├── venv/
│
├── README.md
└── requirements.txt
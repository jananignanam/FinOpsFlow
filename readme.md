# Cloud Billing Pipeline

A project that collects billing data from AWS and Azure, cleans it, brings it into one common format, and analyzes it.

## What does this project do?
1.  **Generate Data:** Creates 2000 rows of fake billing data for AWS (CUR) and Azure.
2.  **Normalize:** Both clouds use different column names (BlendedCost / Cost). This step converts them into one common column named `cost`, and also makes date, service, and region names consistent.
3.  **Analyze:** Calculates total cost cloud-wise, service-wise, and region-wise. It also finds out which cloud is more expensive and which service costs the most.
4.  **Dashboard:** Creates a Bar Graph of cost to easily compare AWS vs Azure and top services.

## Project Structure
```
cloud_billing_pipeline/
├── data/
│   ├── raw/ - aws_cur.csv, azure_billing.csv (Original raw files)
│   └── processed/ - unified_billing.csv (Cleaned and combined file)
├── src/
│   ├── generate_mock_data.py - Generates fake billing data
│   ├── normalize_data.py - Cleans and normalizes the data
│   ├── analyze_data.py - Analyzes total cost
│   └── dashboard.py - Creates cost graphs
└── README.md
```

## How to Run?
```bash
py -m pip install pandas matplotlib
py src/generate_mock_data.py
py src/normalize_data.py
py src/analyze_data.py
py src/dashboard.py

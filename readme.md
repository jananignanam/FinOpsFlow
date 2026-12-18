# FinOpsFlow - Cloud Billing Pipeline

A Python pipeline to collect, normalize, and analyze multi-cloud billing data from AWS and Azure.

## Project Structure

cloud_billing_pipeline/
├── data/
│   ├── raw/ - aws_cur.csv, azure_billing.csv
│   └── processed/ - unified_billing.csv
├── src/
│   ├── generate_mock_data.py
│   ├── normalize_data.py
│   ├── analyze_data.py
│   └── dashboard.py
└── README.md

## How to Run?

py -m pip install pandas matplotlib
py src/generate_mock_data.py
py src/normalize_data.py
py src/analyze_data.py
py src/dashboard.py

## Results

- Total Cloud Spend: $65,141.92
- AWS: $34,124.45
- Azure: $31,017.47
- Top Service: EC2

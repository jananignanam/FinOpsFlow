# Cloud Billing Pipeline

AWS aur Azure ka alag-alag billing data ek jagah laake saaf karke analysis karne wala project.

## Kya karta hai ye project?
1.  *Generate Data:* AWS (CUR) aur Azure ka 2000 rows ka fake billing data banata hai.
2.  *Normalize:* Dono ka alag-alag naam (BlendedCost / Cost) ek jaisa cost karta hai.
3.  *Analyze:* Cloud-wise, Service-wise total cost nikalta hai.
4.  *Dashboard:* Cost ka Bar Graph banata hai.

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

## Kaise Chalayein?
```bash
py -m pip install pandas matplotlib
py src/generate_mock_data.py
py src/normalize_data.py
py src/analyze_data.py
py src/dashboard.py
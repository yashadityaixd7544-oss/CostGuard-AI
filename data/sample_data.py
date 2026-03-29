import pandas as pd
import os

data = [
    {"id": 1, "type": "SaaS",   "vendor": "Zoom",       "team": "Engineering", "amount": 12000, "status": "Active", "users": 45,  "last_used_days_ago": 5,   "benchmark_amount": 0},
    {"id": 2, "type": "SaaS",   "vendor": "Zoom",       "team": "Marketing",   "amount": 12000, "status": "Active", "users": 12,  "last_used_days_ago": 5,   "benchmark_amount": 0},
    {"id": 3, "type": "SaaS",   "vendor": "Slack",      "team": "HR",          "amount": 8000,  "status": "Active", "users": 10,  "last_used_days_ago": 90,  "benchmark_amount": 0},
    {"id": 4, "type": "Vendor", "vendor": "PrintCo",    "team": "Ops",         "amount": 59000, "status": "Active", "users": 0,   "last_used_days_ago": 2,   "benchmark_amount": 50000},
    {"id": 5, "type": "Vendor", "vendor": "CloudStore", "team": "IT",          "amount": 95000, "status": "Active", "users": 0,   "last_used_days_ago": 1,   "benchmark_amount": 80000},
    {"id": 6, "type": "SaaS",   "vendor": "Adobe CC",   "team": "Design",      "amount": 5000,  "status": "Active", "users": 3,   "last_used_days_ago": 120, "benchmark_amount": 0},
    {"id": 7, "type": "SaaS",   "vendor": "Figma",      "team": "Design",      "amount": 4000,  "status": "Active", "users": 3,   "last_used_days_ago": 95,  "benchmark_amount": 0},
]

os.makedirs("data", exist_ok=True)
df = pd.DataFrame(data)
df.to_csv("data/sample_data.csv", index=False)
print("✅ Done! Here's a preview:")
print(df)
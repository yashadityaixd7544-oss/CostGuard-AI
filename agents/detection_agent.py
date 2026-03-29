import pandas as pd

def detect_leakages(df: pd.DataFrame) -> list:
    # Normalize column name
    if "users" in df.columns:
        df = df.rename(columns={"users": "licenses"})

    leakages = []

    # Rule 1: Duplicate SaaS tools across teams
    saas = df[df["type"] == "SaaS"]
    duplicates = saas[saas.duplicated(subset=["vendor"], keep=False)]
    for vendor, group in duplicates.groupby("vendor"):
        leakages.append({
            "leakage_type": "Duplicate Subscription",
            "vendor": vendor,
            "teams": list(group["team"]),
            "total_spend": int(group["amount"].sum()),
            "potential_saving": int(group["amount"].sum() - group["amount"].min()),
            "licenses": int(group["licenses"].sum()) if "licenses" in df.columns else 0,
            "rows": group.to_dict("records")
        })

    # Rule 2: Vendor overcharging vs benchmark
    vendors = df[df["type"] == "Vendor"]
    vendors = vendors[vendors["benchmark_amount"] > 0]
    for _, row in vendors.iterrows():
        overcharge = row["amount"] - row["benchmark_amount"]
        if overcharge > 0:
            leakages.append({
                "leakage_type": "Vendor Overcharge",
                "vendor": row["vendor"],
                "teams": [row["team"]],
                "total_spend": int(row["amount"]),
                "potential_saving": int(overcharge),
                "licenses": 0,
                "rows": [row.to_dict()]
            })

    # Rule 3: Inactive licenses (not used in 60+ days)
    inactive = df[(df["last_used_days_ago"] > 60) & (df["type"] == "SaaS")]
    for _, row in inactive.iterrows():
        already = any(
            l["vendor"] == row["vendor"] and l["leakage_type"] == "Duplicate Subscription"
            for l in leakages
        )
        if not already:
            leakages.append({
                "leakage_type": "Inactive License",
                "vendor": row["vendor"],
                "teams": [row["team"]],
                "total_spend": int(row["amount"]),
                "potential_saving": int(row["amount"]),
                "licenses": int(row["licenses"]) if "licenses" in df.columns else 0,
                "rows": [row.to_dict()]
            })

    # Sort by biggest saving first
    leakages.sort(key=lambda x: x["potential_saving"], reverse=True)
    return leakages
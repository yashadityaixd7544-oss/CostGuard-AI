def calculate_roi(leakages: list[dict]) -> dict:
    by_type = {}
    for l in leakages:
        t = l["leakage_type"]
        by_type[t] = by_type.get(t, 0) + l["potential_saving"]

    total = sum(by_type.values())
    return {
        "by_category": by_type,
        "total_monthly": total,
        "total_annual": total * 12,
        "breakdown": [
            {"category": k, "monthly": v, "annual": v * 12}
            for k, v in by_type.items()
        ]
    }
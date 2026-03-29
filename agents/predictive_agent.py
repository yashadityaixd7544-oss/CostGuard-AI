from utils.llm import ask_llm

def predict_future_leakage(leakage: dict) -> str:
    system = "You are a financial risk analyst. Respond with exactly 2 bullet points starting with •. No intro text."
    user = f"""
Based on this leakage pattern: {leakage['leakage_type']} with {leakage['vendor']}
Current monthly waste: Rs {leakage['potential_saving']:,}

Give 2 bullet points:
1) Will this get worse next quarter and why?
2) Projected cost if left unresolved for 12 months?
"""
    return ask_llm(system, user)
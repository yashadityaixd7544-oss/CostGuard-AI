from utils.llm import ask_llm

def explain_root_cause(leakage: dict) -> str:
    system = "You are a finance analyst. Always respond with exactly 3 bullet points starting with •. No intro text, no conclusion."
    user = f"""
Leakage detected:
- Type: {leakage['leakage_type']}
- Vendor: {leakage['vendor']}
- Teams involved: {leakage['teams']}
- Annual spend: ₹{leakage['total_spend']:,}
- Potential saving: ₹{leakage['potential_saving']:,}

Give 3 bullet points covering: why this happened, who is responsible, business impact.
"""
    return ask_llm(system, user)
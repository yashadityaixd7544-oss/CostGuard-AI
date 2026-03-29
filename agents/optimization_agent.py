from utils.llm import ask_llm

def suggest_action(leakage: dict) -> str:
    system = "You are a cost optimization expert. Always respond with exactly 3 bullet points starting with •. Each point is one concrete action. No intro text."
    user = f"""
Issue: {leakage['leakage_type']} with {leakage['vendor']}
Teams: {leakage['teams']}
Wasted spend: ₹{leakage['potential_saving']:,}/month

Give 3 bullet points: immediate action, follow-up action, prevention step.
"""
    return ask_llm(system, user)
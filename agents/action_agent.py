from utils.llm import ask_llm

def generate_approval_request(leakage: dict, recommendation: str) -> str:
    system = "You write internal Slack approval messages. Be brief, direct, professional."
    user = f"""
Write a Slack message to the Finance Manager requesting approval to act on this issue:
- Issue: {leakage['leakage_type']} — {leakage['vendor']}
- Saving: ₹{leakage['potential_saving']:,}
- Recommended action: {recommendation}
Include: issue summary, saving amount, and a ✅ Approve / ❌ Reject line.
"""
    return ask_llm(system, user)


def generate_vendor_email(leakage: dict, recommendation: str) -> str:
    if leakage["leakage_type"] != "Vendor Overcharge":
        return None
    system = "You write professional vendor negotiation emails on behalf of a procurement manager."
    user = f"""
Write a vendor renegotiation email to {leakage['vendor']}.
We are currently paying ₹{leakage['total_spend']:,} but benchmark is ₹{leakage['total_spend'] - leakage['potential_saving']:,}.
Be firm but professional. Request a revised quote within 5 business days.
"""
    return ask_llm(system, user)


def generate_audit_trail(leakage: dict, root_cause: str, recommendation: str) -> dict:
    return {
        "vendor": leakage["vendor"],
        "leakage_type": leakage["leakage_type"],
        "detected_saving": f"₹{leakage['potential_saving']:,}",
        "root_cause": root_cause,
        "action_taken": recommendation,
        "status": "Pending Approval",
        "timestamp": str(pd.Timestamp.now()) if True else ""
    }
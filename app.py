import os
import streamlit as st
import pandas as pd
import time
import plotly.express as px
from agents.detection_agent    import detect_leakages
from agents.root_cause_agent   import explain_root_cause
from agents.optimization_agent import suggest_action
from agents.action_agent       import generate_approval_request, generate_vendor_email
from agents.roi_agent          import calculate_roi
from agents.predictive_agent   import predict_future_leakage
from utils.export              import generate_pdf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── PAGE CONFIG ──
st.set_page_config(
    page_title="CostGuard AI",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── FULL UI STYLING ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; background-color: #f5f5f5; }

/* Hide Streamlit default UI */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapseButton"] { display: none !important; }

/* Persistent Top Navbar */
.nav-bar {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 65px;
    background-color: #1f1f1f;
    border-bottom: 3px solid #e8192c;
    display: flex;
    align-items: center;
    padding: 0 40px;
    z-index: 999999;
    box-shadow: 0 4px 15px rgba(0,0,0,0.4);
}

.nav-logo {
    color: #e8192c;
    font-size: 1.4rem;
    font-weight: 800;
    margin-right: 50px;
    display: flex;
    align-items: center;
    gap: 12px;
}
.nav-logo .brand-text span { color: #ffffff !important; }

/* Content Layout */
.stApp { background-color: #f5f5f5 !important; }
.block-container { 
    padding-top: 100px !important; 
    max-width: 1200px;
}

/* Visibility Fixes for Expanders & Text */
.stExpander {
    background-color: #ffffff !important;
    border: 1px solid #e0e0e0 !important;
    border-radius: 12px !important;
    margin-bottom: 12px !important;
}
.stExpander summary p {
    color: #1f1f1f !important;
    font-weight: 600 !important;
    font-size: 1.05rem !important;
}
.stExpander div[data-testid="stExpanderDetails"] p, 
.stExpander div[data-testid="stExpanderDetails"] li,
.stExpander div[data-testid="stExpanderDetails"] span,
.stExpander div[data-testid="stExpanderDetails"] label {
    color: #333333 !important;
}

/* Metric Cards */
.metric-card {
    background: linear-gradient(135deg, #1f1f1f 0%, #3a0a10 100%);
    border: 1px solid #e8192c; border-radius: 12px;
    padding: 1.5rem; text-align: center;
    box-shadow: 0 4px 20px rgba(232,25,44,0.1);
}
.metric-card .value { font-size: 1.8rem; font-weight: 800; color: #ff4d5e; }
.metric-card .label { font-size: 0.8rem; color: #aaaaaa; text-transform: uppercase; letter-spacing: 1px; }

/* Buttons */
.stButton > button {
    border-radius: 8px !important;
    background-color: #e8192c !important;
    color: white !important;
}
.stButton > button:hover {
    background-color: #1f1f1f !important;
    color: #e8192c !important;
    border: 1px solid #e8192c !important;
}

/* Navbar Buttons Styling */
div[data-testid="stHorizontalBlock"] .stButton > button {
    background-color: transparent !important;
    color: #aaaaaa !important;
    font-weight: 600 !important;
    border: none !important;
}
div[data-testid="stHorizontalBlock"] .stButton > button:hover {
    color: #ffffff !important;
}

/* Progress Bar */
div[data-testid="stProgress"] > div > div > div > div {
    background-color: #e8192c !important;
}
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ──
if "page" not in st.session_state: st.session_state.page = "Home"
if "df" not in st.session_state: st.session_state.df = None
if "leakages" not in st.session_state: st.session_state.leakages = None
if "audit_log" not in st.session_state: st.session_state.audit_log = []
if "roi" not in st.session_state: st.session_state.roi = None

# ── NAVIGATION RENDERER ──
def render_navbar():
    svg_logo = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 640" width="28" height="28" style="fill:#00e5a0;flex-shrink:0"><path d="M243.2 294.4L345.6 396.8L243.2 499.2L64 320L243.2 140.8L288 185.6L262.4 211.2L243.2 192L115.2 320L243.2 448L294.7 396.5L217.6 320L243.2 294.4zM396.8 140.8L294.4 243.2L396.8 345.6L422.4 320L345.3 243.5L396.8 192L524.8 320L396.8 448L377.6 428.8L352 454.4L396.8 499.2L576 320L396.8 140.8z"/></svg>'
    
    st.markdown(f"""
        <div class="nav-bar">
            <div class="nav-logo">
                {svg_logo}
                <div class="brand-text">Cost<span>Guard</span> AI</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    nav_container = st.container()
    with nav_container:
        _, c1, c2, c3, c4, c5 = st.columns([2.2, 1, 1, 1, 1, 1])
        pages = ["Home", "Dashboard", "Graphs", "Leakages", "Audit"]
        data_loaded = st.session_state.df is not None
        
        for i, p in enumerate(pages):
            with [c1, c2, c3, c4, c5][i]:
                is_active = st.session_state.page == p
                label = f"● {p}" if is_active else p
                disabled = (p != "Home" and not data_loaded)
                
                if st.button(label, key=f"nav_{p}", disabled=disabled, use_container_width=True):
                    st.session_state.page = p
                    st.rerun()

render_navbar()

# ══════════════════════════════════════════════════════════════════════════════
# PAGES
# ══════════════════════════════════════════════════════════════════════════════

if st.session_state.page == "Home":
    st.markdown('<div class="page-title">CostGuard AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Autonomous cost leakage detection for modern SaaS stacks</div>', unsafe_allow_html=True)
    
    col_l, _ = st.columns([2, 1])
    with col_l:
        uploaded = st.file_uploader("Upload Spend Data", type=["csv", "xlsx"])
        if uploaded:
            df = pd.read_excel(uploaded) if uploaded.name.endswith(".xlsx") else pd.read_csv(uploaded)
            if "users" in df.columns: df = df.rename(columns={"users": "licenses"})
            st.session_state.df = df
            st.success("Data Loaded. Navigate to the Dashboard to begin.")
            if st.button("Proceed to Dashboard"):
                st.session_state.page = "Dashboard"
                st.rerun()
            
        if st.session_state.df is None:
            if st.button("Use Sample Dataset"):
                path = os.path.join(BASE_DIR, "data", "sample_data.csv")
                st.session_state.df = pd.read_csv(path)
                st.session_state.page = "Dashboard"; st.rerun()

elif st.session_state.page == "Dashboard":
    st.markdown('<div class="page-title">Dashboard</div>', unsafe_allow_html=True)
    df = st.session_state.df
    
    if st.button("Run AI Analysis (Powered by Grok)", type="primary"):
        leakages = detect_leakages(df)
        results = []
        
        total_steps = len(leakages) * 4
        current_step = 0
        progress_bar = st.progress(0, text="Initializing Grok-beta Analysis...")
        
        for l in leakages:
            v = l["vendor"]
            
            progress_bar.progress(current_step/total_steps, text=f"Analyzing Root Cause: {v}")
            rc = explain_root_cause(l)
            current_step += 1
            
            progress_bar.progress(current_step/total_steps, text=f"Suggesting Optimization: {v}")
            opt = suggest_action(l)
            current_step += 1
            
            progress_bar.progress(current_step/total_steps, text=f"Predicting Trend: {v}")
            pred = predict_future_leakage(l)
            current_step += 1
            
            progress_bar.progress(current_step/total_steps, text=f"Finalizing Drafts: {v}")
            results.append({
                "Vendor": v, "Type": l["leakage_type"], "Saving (Rs)": l["potential_saving"],
                "Root Cause": rc, "Action": opt, "Prediction": pred, "Status": "Review",
                "Approval": generate_approval_request(l, opt),
                "Vendor Email": generate_vendor_email(l, opt)
            })
            current_step += 1
            
        progress_bar.progress(1.0, text="Grok Analysis Complete!")
        time.sleep(0.5)
        progress_bar.empty()
        
        st.session_state.leakages = leakages
        st.session_state.audit_log = results
        st.session_state.roi = calculate_roi(leakages)
        st.rerun()

    if st.session_state.roi:
        roi = st.session_state.roi
        m1, m2, m3, m4 = st.columns(4)
        m1.markdown(f'<div class="metric-card"><div class="value">Rs {df["amount"].sum():,.0f}</div><div class="label">Monthly Spend</div></div>', unsafe_allow_html=True)
        m2.markdown(f'<div class="metric-card"><div class="value" style="color:#00e5a0">Rs {roi["total_monthly"]:,.0f}</div><div class="label">Monthly Saving</div></div>', unsafe_allow_html=True)
        m3.markdown(f'<div class="metric-card"><div class="value">{len(st.session_state.leakages)}</div><div class="label">Detected Leaks</div></div>', unsafe_allow_html=True)
        m4.markdown(f'<div class="metric-card"><div class="value">{round(roi["total_monthly"]/df["amount"].sum()*100)}%</div><div class="label">Total Waste</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Spend Preview</div>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)

elif st.session_state.page == "Graphs":
    st.markdown('<div class="page-title">Graphs & Analytics</div>', unsafe_allow_html=True)
    df = st.session_state.df
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(px.pie(df, names="team", values="amount", hole=0.5, title="Spend by Team"), use_container_width=True)
    with c2:
        st.plotly_chart(px.bar(df.groupby("vendor")["amount"].sum().reset_index(), x="vendor", y="amount", title="Spend by Vendor"), use_container_width=True)

elif st.session_state.page == "Leakages":
    st.markdown('<div class="page-title">Leakage Details</div>', unsafe_allow_html=True)
    if not st.session_state.audit_log:
        st.info("No analysis data found. Run the AI Analysis on the Dashboard.")
    else:
        for item in st.session_state.audit_log:
            with st.expander(f"{item['Vendor']} — Potential Saving: Rs {item['Saving (Rs)']:,.0f}"):
                st.markdown(f"**Root Cause:** {item['Root Cause']}")
                st.markdown(f"**Optimization:** {item['Action']}")
                st.markdown(f"**Prediction:** {item['Prediction']}")
                t1, t2 = st.tabs(["Slack Draft", "Vendor Email"])
                with t1: st.code(item["Approval"], language="markdown")
                with t2: st.code(item["Vendor Email"], language="markdown")

elif st.session_state.page == "Audit":
    st.markdown('<div class="page-title">Audit Trail</div>', unsafe_allow_html=True)
    if st.session_state.audit_log:
        st.dataframe(pd.DataFrame(st.session_state.audit_log)[["Vendor", "Type", "Saving (Rs)", "Status"]], use_container_width=True)
        if st.button("Export Audit Report"):
            pdf = generate_pdf(st.session_state.audit_log, st.session_state.roi)
            st.download_button("Download PDF", pdf, "Audit_Report.pdf", "application/pdf")
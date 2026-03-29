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

st.set_page_config(
    page_title="CostGuard AI",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }

/* Hide Streamlit sidebar and its toggle buttons completely */
[data-testid="stSidebar"],
[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"] { display: none !important; }

/* ── CARDEKHO COLOUR PALETTE ──
   Page bg:      #f5f5f5  (light grey)
   Accent red:   #e8192c  (CarDekho red)
   Dark panel:   #1f1f1f  (near black)
   Dark border:  #2e2e2e
   Mid grey:     #4a4a4a
   Light grey:   #e8e8e8
   Text dark:    #1f1f1f
   Text mid:     #666666
*/

/* Page background */
.stApp, .main, .block-container { background-color: #f5f5f5 !important; }
.block-container { padding-top: 1rem !important; }

/* Hamburger button */
#cg-hamburger {
    position: fixed; top: 14px; left: 14px; z-index: 10000;
    width: 42px; height: 42px; background: #1f1f1f;
    border: 1px solid #2e2e2e; border-radius: 10px;
    cursor: pointer; display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 5px;
    transition: background 0.2s, transform 0.2s;
    box-shadow: 0 2px 12px rgba(232,25,44,0.25);
}
#cg-hamburger:hover { background: #e8192c; transform: scale(1.05); }
#cg-hamburger .bar {
    display: block; width: 20px; height: 2px;
    background: #ffffff; border-radius: 2px; transition: all 0.3s ease;
}
#cg-hamburger.open .bar:nth-child(1) { transform: translateY(7px) rotate(45deg); }
#cg-hamburger.open .bar:nth-child(2) { opacity: 0; transform: scaleX(0); }
#cg-hamburger.open .bar:nth-child(3) { transform: translateY(-7px) rotate(-45deg); }

/* Overlay */
#cg-overlay {
    display: none; position: fixed; inset: 0;
    background: rgba(0,0,0,0.55); z-index: 9998; backdrop-filter: blur(2px);
}
#cg-overlay.open { display: block; }

/* Flyout panel */
#cg-flyout {
    position: fixed; top: 0; left: -280px; width: 260px; height: 100vh;
    background: #1f1f1f; border-right: 1px solid #2e2e2e;
    z-index: 9999; transition: left 0.32s cubic-bezier(.4,0,.2,1);
    display: flex; flex-direction: column; box-shadow: none;
}
#cg-flyout.open { left: 0; box-shadow: 8px 0 32px rgba(0,0,0,0.4); }

/* Brand row */
#cg-brand {
    display: flex; align-items: center;
    padding: 1.2rem 1rem 1rem 1rem;
    border-bottom: 1px solid #2e2e2e;
    font-family: 'DM Sans', sans-serif;
    font-size: 1.15rem; font-weight: 800;
    color: #e8192c; white-space: nowrap; gap: 10px;
}
#cg-brand .brand-text span { color: #fff; }

/* Nav list */
#cg-nav { padding: 0.8rem 0; flex: 1; }

.cg-item {
    display: flex; align-items: center; gap: 14px;
    padding: 0.72rem 1.1rem; margin: 3px 10px;
    color: #aaaaaa; font-size: 0.92rem;
    font-family: 'DM Sans', sans-serif;
    border-radius: 8px; cursor: pointer;
    transition: background 0.18s, color 0.18s;
    border: none; background: none;
    width: calc(100% - 20px); text-align: left; white-space: nowrap;
}
.cg-item:hover { background: #2e2e2e; color: #ffffff; }
.cg-item.active {
    background: #3a0a10; color: #e8192c;
    border-left: 3px solid #e8192c;
    padding-left: calc(1.1rem - 3px);
}
.cg-item.disabled { color: #3a3a3a; cursor: not-allowed; }
.cg-item .icon { font-size: 1.05rem; width: 22px; text-align: center; opacity: 0.85; }

/* Status footer */
#cg-footer {
    padding: 0.9rem 1.1rem; border-top: 1px solid #2e2e2e;
    font-size: 0.75rem; color: #666; font-family: 'DM Sans', sans-serif;
}
#cg-footer .dot { color: #e8192c; margin-right: 6px; }

/* ── Main page styles ── */
.metric-card {
    background: linear-gradient(135deg, #1f1f1f 0%, #3a0a10 100%);
    border: 1px solid #e8192c; border-radius: 16px;
    padding: 1.5rem; text-align: center;
    box-shadow: 0 4px 20px rgba(232,25,44,0.15);
}
.metric-card .value {
    font-family: 'DM Sans', sans-serif; font-size: 1.8rem;
    font-weight: 800; color: #ff4d5e;
}
.metric-card .label {
    font-size: 0.8rem; color: #aaaaaa; text-transform: uppercase;
    letter-spacing: 1px; margin-top: 4px;
}
.page-title {
    font-family: 'DM Sans', sans-serif; font-size: 2rem;
    font-weight: 800; color: #1f1f1f; margin-bottom: 0.2rem;
    padding-left: 3.5rem;
}
.page-subtitle {
    color: #666666; font-size: 0.95rem; margin-bottom: 1.5rem;
    padding-left: 3.5rem;
}
.upload-zone {
    background: linear-gradient(135deg, #fff5f5 0%, #ffe8ea 100%);
    border: 2px dashed #e8192c; border-radius: 20px;
    padding: 3rem 2rem; text-align: center; margin-bottom: 1.5rem;
}
.upload-title {
    font-family: 'DM Sans', sans-serif; font-size: 1.4rem;
    font-weight: 700; color: #1f1f1f; margin-bottom: 0.5rem;
}
.leakage-badge {
    display: inline-block; padding: 3px 10px; border-radius: 20px;
    font-size: 0.75rem; font-weight: 600; margin-bottom: 8px;
}
.badge-duplicate { background: #ffe0e3; color: #e8192c; }
.badge-overcharge { background: #fff0d6; color: #c96a00; }
.badge-inactive   { background: #e8f4ff; color: #1a6abf; }
.section-header {
    font-family: 'DM Sans', sans-serif; font-size: 1.1rem;
    font-weight: 700; color: #1f1f1f;
    border-left: 4px solid #e8192c; padding-left: 0.8rem;
    margin: 1.5rem 0 1rem 0;
}
.stButton > button {
    border-radius: 8px; font-family: 'DM Sans', sans-serif;
    background-color: #e8192c !important;
    color: #ffffff !important;
    border: 2px solid #e8192c !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background-color: #ffffff !important;
    color: #e8192c !important;
    border: 2px solid #e8192c !important;
}
.stButton > button[kind="secondary"],
.stButton > button[data-testid="baseButton-secondary"],
button[data-testid="baseButton-secondary"],
button[data-testid="baseButton-primary"],
button[kind] {
    background-color: #e8192c !important;
    color: #ffffff !important;
    border: 2px solid #e8192c !important;
}
.stButton > button[kind="secondary"]:hover,
.stButton > button[data-testid="baseButton-secondary"]:hover,
button[data-testid="baseButton-secondary"]:hover,
button[data-testid="baseButton-primary"]:hover,
button[kind]:hover {
    background-color: #ffffff !important;
    color: #e8192c !important;
    border: 2px solid #e8192c !important;
}

/* ── Dark background → white text ── */
.metric-card .value { color: #ff4d5e !important; }
.metric-card .label { color: #aaaaaa !important; }

.stCodeBlock, .stCodeBlock *,
[data-testid="stCode"], [data-testid="stCode"] * { color: #f0f0f0 !important; }

[data-testid="stNotification"] p { color: #1f1f1f !important; }
[data-testid="stTabs"] [data-testid="stMarkdownContainer"] p { color: #1f1f1f !important; }
[data-testid="stSpinner"] p { color: #1f1f1f !important; }

.streamlit-expanderContent p,
.streamlit-expanderContent li,
.streamlit-expanderContent span,
.streamlit-expanderContent div,
.streamlit-expanderContent label,
[data-testid="stExpander"] p,
[data-testid="stExpander"] li,
[data-testid="stExpander"] span:not(.cg-nav-icon),
[data-testid="stExpander"] div:not(#cg-flyout):not(#cg-brand):not(#cg-nav):not(#cg-hamburger) {
    color: #1f1f1f !important;
}

#cg-flyout, #cg-flyout * { color: inherit; }
#cg-brand { color: #e8192c !important; }
#cg-brand .brand-text span { color: #ffffff !important; }
.cg-item { color: #aaaaaa !important; }
.cg-item:hover { color: #ffffff !important; }
.cg-item.active { color: #e8192c !important; }
.cg-item.disabled { color: #3a3a3a !important; }
#cg-footer { color: #666 !important; }
#cg-footer .dot { color: #e8192c !important; }

[data-testid="stDataFrame"] th { color: #1f1f1f !important; }
[data-testid="stDataFrame"] td { color: #1f1f1f !important; }
[data-testid="stExpander"] summary p { color: #1f1f1f !important; }

.stApp p { color: #1f1f1f !important; }
.stApp li { color: #1f1f1f !important; }
.stApp label { color: #1f1f1f !important; }
.stMarkdown p { color: #1f1f1f !important; }
[data-testid="stMarkdownContainer"] p { color: #1f1f1f !important; }
[data-testid="stMarkdownContainer"] li { color: #1f1f1f !important; }
[data-testid="stMarkdownContainer"] strong { color: #1f1f1f !important; }

/* ── Expanders ── */
[data-testid="stExpander"] {
    background-color: #ffffff !important;
    border: 1px solid #e0e0e0 !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary {
    background-color: #f5f5f5 !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary:hover {
    background-color: #ffe8ea !important;
}
[data-testid="stExpander"] > div {
    background-color: #ffffff !important;
    border-top: 1px solid #e8e8e8 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session state ───────────────────────────────────────────────────────────────
PAGE_ORDER = ["Home", "Dashboard", "Graphs", "Leakages", "Audit"]

for key, default in [
    ("page", "Home"), ("df", None), ("leakages", None),
    ("audit_log", []), ("roi", None)
]:
    if key not in st.session_state:
        st.session_state[key] = default


def go(page):
    st.session_state.page = page
    st.rerun()


# ── Helpers ─────────────────────────────────────────────────────────────────────
def load_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    df = pd.read_excel(uploaded_file) if name.endswith((".xlsx", ".xls")) else pd.read_csv(uploaded_file)
    if "users" in df.columns:
        df = df.rename(columns={"users": "licenses"})
    return df


def badge_color(leakage_type):
    if leakage_type == "Duplicate Subscription": return "badge-duplicate"
    if leakage_type == "Vendor Overcharge":      return "badge-overcharge"
    return "badge-inactive"


# ── Flyout menu (rendered on every page) ────────────────────────────────────────
def render_menu():
    data_loaded = st.session_state.df is not None
    row_count   = len(st.session_state.df) if data_loaded else 0
    current     = st.session_state.page

    nav_items = [
        ("Home",      "⌂"),
        ("Dashboard", "▣"),
        ("Graphs",    "↗"),
        ("Leakages",  "◉"),
        ("Audit",     "≡"),
    ]

    items_html = ""
    for page_key, icon in nav_items:
        disabled = page_key in ["Dashboard","Graphs","Leakages","Audit"] and not data_loaded
        cls = "cg-item"
        if page_key == current: cls += " active"
        if disabled:            cls += " disabled"
        click = "" if disabled else f'onclick="cgNav(\'{page_key}\')"'
        items_html += f'<button class="{cls}" {click}><span class="icon">{icon}</span>{page_key}</button>\n'

    status_dot  = '<span class="dot">●</span>'
    status_text = f"{row_count} rows loaded" if data_loaded else "No data loaded"

    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 640" width="22" height="22" style="fill:#00e5a0;flex-shrink:0"><path d="M243.2 294.4L345.6 396.8L243.2 499.2L64 320L243.2 140.8L288 185.6L262.4 211.2L243.2 192L115.2 320L243.2 448L294.7 396.5L217.6 320L243.2 294.4zM396.8 140.8L294.4 243.2L396.8 345.6L422.4 320L345.3 243.5L396.8 192L524.8 320L396.8 448L377.6 428.8L352 454.4L396.8 499.2L576 320L396.8 140.8z"/></svg>'

    st.markdown(f"""
<div id="cg-overlay" onclick="cgClose()"></div>

<div id="cg-flyout">
  <div id="cg-brand">
    {svg}
    <div class="brand-text">Cost<span>Guard</span> AI</div>
  </div>
  <div id="cg-nav">{items_html}</div>
  <div id="cg-footer">{status_dot}{status_text}</div>
</div>

<div id="cg-hamburger" onclick="cgToggle()">
  <span class="bar"></span>
  <span class="bar"></span>
  <span class="bar"></span>
</div>

<script>
(function() {{
  function cgToggle() {{
    var f = document.getElementById('cg-flyout');
    var h = document.getElementById('cg-hamburger');
    var o = document.getElementById('cg-overlay');
    f.classList.toggle('open');
    h.classList.toggle('open');
    o.classList.toggle('open');
  }}
  function cgClose() {{
    ['cg-flyout','cg-hamburger','cg-overlay'].forEach(function(id) {{
      var el = document.getElementById(id);
      if (el) el.classList.remove('open');
    }});
  }}
  function cgNav(page) {{
    cgClose();
    // Use Streamlit's postMessage to set query param, triggering rerun
    var data = {{isStreamlitMessage: true, type: "streamlit:setComponentValue", value: page}};
    window.parent.postMessage(JSON.stringify(data), "*");
  }}
  // Expose globally
  window.cgToggle = cgToggle;
  window.cgClose  = cgClose;
  window.cgNav    = cgNav;
}})();
</script>
""", unsafe_allow_html=True)

    # Actual Streamlit nav buttons — hidden via CSS, clicked by JS
    st.markdown('<div style="position:absolute;opacity:0;pointer-events:none;height:0;overflow:hidden">', unsafe_allow_html=True)
    for page_key in PAGE_ORDER:
        disabled = page_key in ["Dashboard","Graphs","Leakages","Audit"] and not data_loaded
        if not disabled:
            if st.button(page_key, key=f"menu_{page_key}"):
                go(page_key)
    st.markdown('</div>', unsafe_allow_html=True)


# ── Render menu on every page ───────────────────────────────────────────────────
render_menu()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: HOME
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.page == "Home":
    st.markdown('<div class="page-title">CostGuard AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Autonomous cost leakage detection, action and tracking</div>', unsafe_allow_html=True)

    col_main, col_side = st.columns([2, 1])

    with col_main:
        st.markdown("""
        <div class="upload-zone">
            <div class="upload-title">Upload Your Spend Data</div>
            <div style="color:#444; font-size:0.9rem">Supports CSV and Excel (.xlsx, .xls)</div>
        </div>
        """, unsafe_allow_html=True)

        uploaded = st.file_uploader("", type=["csv", "xlsx", "xls"], label_visibility="collapsed")

        if uploaded:
            df = load_file(uploaded)
            st.session_state.df = df
            st.session_state.leakages = None
            st.session_state.audit_log = []
            st.session_state.roi = None

        if st.session_state.df is not None and uploaded is not None:
            st.success(f"Loaded {uploaded.name} — {len(st.session_state.df)} rows")
            st.markdown('<div class="section-header">Data Preview</div>', unsafe_allow_html=True)
            st.dataframe(st.session_state.df, use_container_width=True, hide_index=True)
            if st.button("Go to Dashboard", type="primary"):
                go("Dashboard")

        st.markdown("---")

        if st.session_state.df is None:
            if st.button("Use Sample Data", help="Load built-in demo dataset"):
                path = os.path.join(BASE_DIR, "data", "sample_data.csv")
                df = pd.read_csv(path)
                if "users" in df.columns:
                    df = df.rename(columns={"users": "licenses"})
                st.session_state.df = df
                st.session_state.leakages = None
                st.session_state.audit_log = []
                st.session_state.roi = None
                go("Dashboard")
        else:
            st.markdown("<p style='color:#888; font-size:0.85rem'>Sample data — data already loaded</p>", unsafe_allow_html=True)

    with col_side:
        st.markdown("""
        <div style='background:#fff5f5; border-radius:16px; padding:1.5rem; border:1px solid #ffcccc'>
            <div style='font-family:DM Sans,sans-serif; font-weight:700; margin-bottom:1rem; font-size:1rem; color:#1a1035'>How it works</div>
            <div style='font-size:0.88rem; color:#4a4a4a; line-height:1.8'>
                <b>1. Upload</b> your spend CSV or Excel<br>
                <b>2. AI Detects</b> hidden cost leakages<br>
                <b>3. AI Decides</b> what action to take<br>
                <b>4. AI Executes</b> approval and email drafts<br>
                <b>5. Track ROI</b> — money saved, audited
            </div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Dashboard":
    df = st.session_state.df

    st.markdown('<div class="page-title">Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Run AI analysis and track savings in real time</div>', unsafe_allow_html=True)

    run_col, _ = st.columns([1, 3])
    with run_col:
        run = st.button("Run AI Analysis", type="primary", use_container_width=True)

    if run:
        st.session_state.audit_log = []
        leakages = detect_leakages(df)
        st.session_state.leakages = leakages

        total_steps = len(leakages) * 4  # 4 agents per leakage
        step = 0

        progress_bar = st.progress(0, text="Starting AI analysis...")
        status_text  = st.empty()

        audit_log = []
        for idx, leakage in enumerate(leakages):
            vendor = leakage["vendor"]

            status_text.markdown(f"**Analysing leakage {idx+1}/{len(leakages)}: {vendor}**")

            progress_bar.progress(step / total_steps, text=f"Root cause — {vendor}")
            root_cause = explain_root_cause(leakage)
            step += 1

            progress_bar.progress(step / total_steps, text=f"Optimization — {vendor}")
            recommendation = suggest_action(leakage)
            step += 1

            progress_bar.progress(step / total_steps, text=f"Prediction — {vendor}")
            prediction = predict_future_leakage(leakage)
            step += 1

            progress_bar.progress(step / total_steps, text=f"Generating actions — {vendor}")
            approval     = generate_approval_request(leakage, recommendation)
            vendor_email = generate_vendor_email(leakage, recommendation)
            step += 1

            audit_log.append({
                "Vendor":       leakage["vendor"],
                "Type":         leakage["leakage_type"],
                "Licenses":     leakage.get("licenses", 0),
                "Saving (Rs)":  leakage["potential_saving"],
                "Root Cause":   root_cause.strip(),
                "Action":       recommendation.strip(),
                "Prediction":   prediction.strip() if prediction else "",
                "Approval":     approval,
                "Vendor Email": vendor_email or "",
                "Status":       "Pending Approval"
            })

        progress_bar.progress(1.0, text="Analysis complete!")
        status_text.markdown("**Analysis complete!**")
        time.sleep(0.5)

        st.session_state.audit_log = audit_log
        st.session_state.roi = calculate_roi(leakages)
        st.rerun()

    if st.session_state.roi:
        roi          = st.session_state.roi
        leakages     = st.session_state.leakages
        total_spend  = df["amount"].sum()
        total_saving = roi["total_monthly"]

        c1, c2, c3, c4, c5 = st.columns(5)
        for col, val, lbl in [
            (c1, f"Rs {total_spend:,.0f}",        "Total Monthly Spend"),
            (c2, f"Rs {total_saving:,.0f}",        "Monthly Savings"),
            (c3, f"Rs {roi['total_annual']:,.0f}", "Annual Savings"),
            (c4, str(len(leakages)),               "Leakages Found"),
            (c5, f"{round(total_saving/total_spend*100)}%", "Waste %"),
        ]:
            with col:
                st.markdown(f'<div class="metric-card"><div class="value">{val}</div><div class="label">{lbl}</div></div>', unsafe_allow_html=True)

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

        ch1, ch2 = st.columns(2)
        with ch1:
            st.markdown('<div class="section-header">Savings by Category</div>', unsafe_allow_html=True)
            cat_df = pd.DataFrame(roi["breakdown"])
            fig = px.bar(cat_df, x="category", y="monthly", color="category",
                         color_discrete_sequence=["#00e5a0", "#0066ff", "#ff6b6b"],
                         labels={"monthly": "Monthly Saving (Rs)", "category": ""},
                         template="plotly_white")
            fig.update_layout(showlegend=False, height=280, margin=dict(t=10, b=10),
                              plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)

        with ch2:
            st.markdown('<div class="section-header">Spend by Department</div>', unsafe_allow_html=True)
            dept = df.groupby("team")["amount"].sum().reset_index()
            fig2 = px.pie(dept, names="team", values="amount",
                          color_discrete_sequence=px.colors.sequential.Teal,
                          template="plotly_white")
            fig2.update_layout(height=280, margin=dict(t=10, b=10), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown('<div class="section-header">Leakage Summary</div>', unsafe_allow_html=True)
        summary = pd.DataFrame([{
            "Vendor":              l["vendor"],
            "Type":                l["leakage_type"],
            "Team(s)":             ", ".join(l["teams"]),
            "Licenses":            l.get("licenses", 0),
            "Monthly Saving (Rs)": l["potential_saving"],
            "Annual Saving (Rs)":  l["potential_saving"] * 12,
        } for l in leakages])
        st.dataframe(summary, use_container_width=True, hide_index=True)

    else:
        st.markdown('<div class="section-header">Data Preview</div>', unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.info("Click Run AI Analysis to detect leakages and generate insights.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: GRAPHS
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Graphs":
    df = st.session_state.df

    st.markdown('<div class="page-title">Graphs and Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Explore your spend data visually</div>', unsafe_allow_html=True)

    chart_type = st.selectbox("Select chart type",
        ["Bar Chart", "Pie Chart", "Line Chart", "Scatter Plot", "Treemap", "Funnel"])
    metric = st.selectbox("Select metric", ["amount", "last_used_days_ago", "licenses", "benchmark_amount"])
    group  = st.selectbox("Group by", ["team", "type", "vendor", "status"])

    st.markdown("---")
    grouped = df.groupby(group)[metric].sum().reset_index()

    if chart_type == "Bar Chart":
        fig = px.bar(grouped, x=group, y=metric, color=group,
                     color_discrete_sequence=px.colors.sequential.Teal,
                     template="plotly_white", title=f"{metric} by {group}")
    elif chart_type == "Pie Chart":
        fig = px.pie(grouped, names=group, values=metric,
                     color_discrete_sequence=px.colors.sequential.Teal,
                     title=f"{metric} distribution by {group}")
    elif chart_type == "Line Chart":
        fig = px.line(grouped, x=group, y=metric, markers=True,
                      color_discrete_sequence=["#00e5a0"],
                      template="plotly_white", title=f"{metric} trend by {group}")
    elif chart_type == "Scatter Plot":
        fig = px.scatter(df, x="amount", y="last_used_days_ago", color=group, size="amount",
                         color_discrete_sequence=px.colors.qualitative.Set2,
                         template="plotly_white", title="Spend Amount vs Days Since Last Use",
                         labels={"amount": "Monthly Spend (Rs)", "last_used_days_ago": "Days Since Last Use"})
    elif chart_type == "Treemap":
        fig = px.treemap(df, path=[group, "vendor"], values="amount",
                         color="amount", color_continuous_scale="Teal",
                         title=f"Spend Treemap by {group}")
    elif chart_type == "Funnel":
        funnel_df = df.groupby("vendor")["amount"].sum().reset_index().sort_values("amount", ascending=False).head(8)
        fig = px.funnel(funnel_df, x="amount", y="vendor",
                        color_discrete_sequence=["#00e5a0"], title="Top Vendors by Spend")

    fig.update_layout(height=450, margin=dict(t=50, b=20), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Additional Insights</div>', unsafe_allow_html=True)
    ins1, ins2 = st.columns(2)

    with ins1:
        type_split = df.groupby("type")["amount"].sum().reset_index()
        fig_split = px.pie(type_split, names="type", values="amount",
                           title="SaaS vs Vendor Spend Split",
                           color_discrete_sequence=["#00e5a0", "#0066ff"],
                           template="plotly_white")
        fig_split.update_layout(height=300, margin=dict(t=40, b=10), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_split, use_container_width=True)

    with ins2:
        active_df = df.copy()
        active_df["activity"] = active_df["last_used_days_ago"].apply(
            lambda x: "Inactive (60+ days)" if x > 60 else "Active")
        act_split = active_df.groupby("activity")["amount"].sum().reset_index()
        fig_act = px.bar(act_split, x="activity", y="amount", color="activity",
                         color_discrete_sequence=["#ff6b6b", "#00e5a0"],
                         title="Active vs Inactive License Spend", template="plotly_white",
                         labels={"amount": "Monthly Spend (Rs)", "activity": ""})
        fig_act.update_layout(height=300, margin=dict(t=40, b=10), showlegend=False,
                              paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_act, use_container_width=True)

    st.markdown('<div class="section-header">Top Vendors by Spend</div>', unsafe_allow_html=True)
    top_vendors = df.groupby("vendor")["amount"].sum().reset_index().sort_values("amount", ascending=False)
    top_vendors.columns = ["Vendor", "Monthly Spend (Rs)"]
    top_vendors["Annual Spend (Rs)"] = top_vendors["Monthly Spend (Rs)"] * 12
    st.dataframe(top_vendors, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: LEAKAGES
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Leakages":
    st.markdown('<div class="page-title">Leakage Details</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">AI-detected waste with root cause, actions and predictions</div>', unsafe_allow_html=True)

    if not st.session_state.leakages:
        st.warning("No analysis run yet. Go to Dashboard and click Run AI Analysis.")
        if st.button("Go to Dashboard"):
            go("Dashboard")
    else:
        leakages  = st.session_state.leakages
        audit_log = st.session_state.audit_log

        types = ["All"] + list(set(l["leakage_type"] for l in leakages))
        filter_type = st.selectbox("Filter by type", types)

        filtered       = leakages  if filter_type == "All" else [l for l in leakages  if l["leakage_type"] == filter_type]
        filtered_audit = audit_log if filter_type == "All" else [a for a in audit_log if a["Type"] == filter_type]

        for i, (leakage, item) in enumerate(zip(filtered, filtered_audit)):
            badge_cls = badge_color(leakage["leakage_type"])
            with st.expander(f"#{i+1}  {leakage['vendor']}  -  Rs {leakage['potential_saving']:,}/month saved",
                             expanded=(i == 0)):
                st.markdown(f'<span class="leakage-badge {badge_cls}">{leakage["leakage_type"]}</span>', unsafe_allow_html=True)

                top1, top2, top3 = st.columns(3)
                top1.metric("Monthly Saving", f"Rs {leakage['potential_saving']:,}")
                top2.metric("Annual Saving",  f"Rs {leakage['potential_saving']*12:,}")
                top3.metric("Licenses",        str(leakage.get("licenses", 0)))

                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Root Cause**")
                    for line in item["Root Cause"].split("\n"):
                        if line.strip():
                            st.markdown(f"- {line.strip().lstrip('-').strip()}")
                    st.markdown("**Prediction**")
                    for line in item["Prediction"].split("\n"):
                        if line.strip():
                            st.markdown(f"- {line.strip().lstrip('-').strip()}")
                with c2:
                    st.markdown("**Recommended Actions**")
                    for line in item["Action"].split("\n"):
                        if line.strip():
                            st.markdown(f"- {line.strip().lstrip('-').strip()}")

                tab1, tab2 = st.tabs(["Slack Approval Request", "Vendor Email"])
                with tab1:
                    st.code(item["Approval"], language=None)
                with tab2:
                    if item["Vendor Email"]:
                        st.code(item["Vendor Email"], language=None)
                    else:
                        st.caption("No vendor email for this leakage type.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: AUDIT
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Audit":
    st.markdown('<div class="page-title">Audit Trail</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Full log of all detected leakages and actions taken</div>', unsafe_allow_html=True)

    if not st.session_state.audit_log:
        st.warning("No analysis run yet. Go to Dashboard and click Run AI Analysis.")
        if st.button("Go to Dashboard"):
            go("Dashboard")
    else:
        audit_log = st.session_state.audit_log
        roi       = st.session_state.roi

        r1, r2, r3 = st.columns(3)
        r1.metric("Total Leakages",  len(audit_log))
        r2.metric("Monthly Savings", f"Rs {roi['total_monthly']:,.0f}")
        r3.metric("Annual Savings",  f"Rs {roi['total_annual']:,.0f}")

        st.markdown('<div class="section-header">Full Audit Log</div>', unsafe_allow_html=True)
        display_cols = ["Vendor", "Type", "Licenses", "Saving (Rs)", "Status"]
        st.dataframe(pd.DataFrame(audit_log)[display_cols], use_container_width=True, hide_index=True)

        st.markdown('<div class="section-header">Breakdown by Category</div>', unsafe_allow_html=True)
        for item in roi["breakdown"]:
            col1, col2, col3 = st.columns([3, 2, 2])
            col1.write(f"**{item['category']}**")
            col2.write(f"Rs {item['monthly']:,} / month")
            col3.write(f"Rs {item['annual']:,} / year")

        st.markdown('<div class="section-header">Export</div>', unsafe_allow_html=True)
        dl1, dl2 = st.columns(2)
        with dl1:
            full_audit_df = pd.DataFrame(audit_log)
            csv = full_audit_df.drop(columns=["Approval", "Vendor Email"], errors="ignore").to_csv(index=False).encode("utf-8")
            st.download_button("↓ Download CSV", csv, "audit_report.csv", "text/csv", use_container_width=True)
        with dl2:
            pdf_bytes = generate_pdf(audit_log, roi)
            st.download_button("↓ Download PDF", pdf_bytes, "audit_report.pdf", "application/pdf", use_container_width=True)
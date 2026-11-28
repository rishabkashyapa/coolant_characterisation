import streamlit as st
import pandas as pd
import joblib

# 1. Page Configuration
st.set_page_config(
    page_title="Coolant Condition Monitoring System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom Automotive & Ethylene Glycol Color Palette CSS
st.markdown("""
    <style>
    .stApp {
        background-color: #0B111A;
        color: #E2E8F0;
    }
    section[data-testid="stSidebar"] {
        background-color: #111927;
        border-right: 1px solid #1E293B;
    }
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2rem;
    }
    .header-card {
        background: linear-gradient(135deg, #0F172A 0%, #132A2E 100%);
        border: 1px solid #1E3A40;
        border-left: 5px solid #00D2B8;
        padding: 1.4rem 1.75rem;
        border-radius: 8px;
        margin-bottom: 1.75rem;
    }
    .page-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0;
        letter-spacing: -0.01em;
    }
    .page-subtitle {
        font-size: 0.92rem;
        color: #94A3B8;
        margin-top: 0.35rem;
    }
    .panel-box {
        background-color: #111827;
        border: 1px solid #1F2937;
        border-radius: 8px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }
    .section-heading {
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #00D2B8;
        margin-bottom: 1rem;
    }
    .range-note {
        font-size: 0.78rem;
        color: rgba(148, 163, 184, 0.75);
        margin-top: -0.5rem;
        margin-bottom: 1rem;
        letter-spacing: 0.01em;
    }
    .kpi-card {
        background-color: #131C2E;
        border: 1px solid #24324D;
        border-radius: 8px;
        padding: 16px 18px;
        text-align: left;
    }
    .kpi-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #F8FAFC;
    }
    .status-banner {
        padding: 1.1rem 1.35rem;
        border-radius: 8px;
        margin-top: 1rem;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    .status-title {
        font-weight: 700;
        font-size: 1.05rem;
        margin-bottom: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Load Saved Backend Models
@st.cache_resource
def load_models():
    reg = joblib.load("coolant_reg_model.joblib")
    clf = joblib.load("coolant_clf_model.joblib")
    return reg, clf

try:
    rf_reg, rf_clf = load_models()
except FileNotFoundError:
    st.error("Model artifacts not found. Ensure 'coolant_reg_model.joblib' and 'coolant_clf_model.joblib' are placed in the application directory.")
    st.stop()

# 4. Header Banner
st.markdown("""
    <div class="header-card">
        <div class="page-title">Automotive Coolant Condition Monitoring System</div>
        <div class="page-subtitle">Multi-Sensor Fusion Diagnostics for 50:50 Ethylene Glycol Formulations — Thermal &amp; Ionic Conductivity Analysis</div>
    </div>
""", unsafe_allow_html=True)

# 5. Sidebar: Calibration Profiles & Specifications
st.sidebar.markdown("### Calibration Profiles")
st.sidebar.caption("Load benchmark operating states:")

if "temp_val" not in st.session_state:
    st.session_state.temp_val = 80.5
if "cond_val" not in st.session_state:
    st.session_state.cond_val = 3910.0

if st.sidebar.button("Baseline: Fresh EG Coolant (0 km)", use_container_width=True):
    st.session_state.temp_val = 80.5
    st.session_state.cond_val = 3910.0

if st.sidebar.button("Stage I: Early Aging (35,000 km)", use_container_width=True):
    st.session_state.temp_val = 80.3
    st.session_state.cond_val = 6400.0

if st.sidebar.button("Stage II: Moderate Degradation (60,000 km)", use_container_width=True):
    st.session_state.temp_val = 80.1
    st.session_state.cond_val = 10200.0

if st.sidebar.button("Stage III: Critical End-of-Life (100,000 km)", use_container_width=True):
    st.session_state.temp_val = 80.2
    st.session_state.cond_val = 24450.0

st.sidebar.divider()
st.sidebar.markdown("### System Architecture")
st.sidebar.markdown("""
- **Medium:** 50:50 Ethylene Glycol–Water
- **Model:** Random Forest Sensor Fusion
- **Inputs:** Operating Temp (°C), Live EC (µS/cm)
- **Standards:** ASTM D1125 / MDPI Baseline
""")

# 6. Main Tabs
tab1, tab2 = st.tabs(["Single-Point Sensor Diagnostics", "Batch Telemetry Processing"])

with tab1:
    left_col, right_col = st.columns([1, 1.45], gap="large")

    with left_col:
        st.markdown('<div class="panel-box"><div class="section-heading">1. Live Sensor Telemetry Inputs</div>', unsafe_allow_html=True)
        coolant_temp = st.number_input(
            "Operating Coolant Temperature (°C)",
            min_value=76.0,
            max_value=85.0,
            value=float(st.session_state.temp_val),
            step=0.1,
            help="Fluid temperature measured at the radiator inlet manifold."
        )
        st.markdown(
            '<div class="range-note">Valid Operating Range: 76.0 °C – 85.0 °C (Thermostat-regulated loop domain)</div>',
            unsafe_allow_html=True
        )

        coolant_cond = st.number_input(
            "Live Electrical Conductivity (µS/cm)",
            min_value=3500.0,
            max_value=26000.0,
            value=float(st.session_state.cond_val),
            step=100.0,
            help="Raw ionic conductivity measured at operating temperature."
        )
        st.markdown(
            '<div class="range-note">Valid Operating Range: 3,500 – 26,000 µS/cm (Live thermal state)</div>',
            unsafe_allow_html=True
        )

        ec_25c_norm = coolant_cond / (1.0 + 0.02 * (coolant_temp - 25.0))
        st.markdown(
            f"""
            <div style="margin-top: 0.75rem; padding: 12px; background-color: #0B111A; border: 1px solid #1E293B; border-radius: 6px;">
                <span style="color: #94A3B8; font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.04em;">Normalized Conductivity (25 °C Ref)</span><br>
                <span style="color: #00D2B8; font-size: 1.25rem; font-weight: 700;">{ec_25c_norm:,.1f} µS/cm</span>
            </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with right_col:
        st.markdown('<div class="panel-box"><div class="section-heading">2. Real-Time Diagnostic Assessment</div>', unsafe_allow_html=True)

        input_df = pd.DataFrame([{
            "coolant_inlet_temp_C": coolant_temp,
            "conductivity_live_uS_cm": coolant_cond
        }])

        deg_score = float(rf_reg.predict(input_df)[0])
        status = str(rf_clf.predict(input_df)[0])
        est_mileage = int(deg_score * 100000)
        rem_life = max(0.0, (1.0 - deg_score) * 100)

        theme_map = {
            "Fresh": {
                "accent": "#00D2B8",
                "bg": "rgba(0, 210, 184, 0.12)",
                "border": "#00D2B8",
                "title": "Condition: Fresh — Nominal Formulation",
                "desc": "Thermal heat rejection efficiency and alkaline corrosion inhibitor reserve are within optimal factory specifications. No maintenance action required."
            },
            "Early_Aging": {
                "accent": "#38BDF8",
                "bg": "rgba(56, 189, 248, 0.12)",
                "border": "#38BDF8",
                "title": "Condition: Early Aging — Normal Operational Wear",
                "desc": "Minor ionic conductivity drift consistent with normal service mileage. Continue routine periodic monitoring."
            },
            "Moderate_Degradation": {
                "accent": "#F59E0B",
                "bg": "rgba(245, 158, 11, 0.12)",
                "border": "#F59E0B",
                "title": "Condition: Moderate Degradation — Inhibitor Depletion",
                "desc": "Measurable organic acid accumulation and reduced convective heat transfer efficiency detected. Schedule a cooling system flush at the next service interval."
            },
            "Critical_Replace": {
                "accent": "#EF4444",
                "bg": "rgba(239, 68, 68, 0.14)",
                "border": "#EF4444",
                "title": "Condition: Critical End-of-Life — Immediate Replacement Required",
                "desc": "Severe ionic acidity and heat-transfer degradation detected. High risk of galvanic radiator/engine corrosion and localized overheating. Replace coolant immediately."
            }
        }

        cfg = theme_map.get(status, theme_map["Critical_Replace"])

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f"""
                <div class="kpi-card" style="border-top: 3px solid {cfg['accent']};">
                    <div class="kpi-label">Degradation Index</div>
                    <div class="kpi-value" style="color: {cfg['accent']};">{deg_score * 100:.1f}%</div>
                </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
                <div class="kpi-card" style="border-top: 3px solid {cfg['accent']};">
                    <div class="kpi-label">Remaining Service Life</div>
                    <div class="kpi-value">{rem_life:.1f}%</div>
                </div>
            """, unsafe_allow_html=True)
        with m3:
            st.markdown(f"""
                <div class="kpi-card" style="border-top: 3px solid {cfg['accent']};">
                    <div class="kpi-label">Est. Service Mileage</div>
                    <div class="kpi-value">{est_mileage:,} km</div>
                </div>
            """, unsafe_allow_html=True)

        pct_width = min(max(deg_score * 100, 2.0), 100.0)
        st.markdown(f"""
            <div style="margin-top: 1.25rem;">
                <div style="display: flex; justify-content: space-between; font-size: 0.8rem; color: #94A3B8; margin-bottom: 6px;">
                    <span>DEGRADATION SEVERITY SCALE</span>
                    <span>{deg_score * 100:.1f}% / 100%</span>
                </div>
                <div style="width: 100%; background-color: #1E293B; height: 10px; border-radius: 5px; overflow: hidden;">
                    <div style="width: {pct_width}%; background-color: {cfg['accent']}; height: 100%; border-radius: 5px; transition: width 0.3s ease;"></div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
            <div class="status-banner" style="background-color: {cfg['bg']}; border: 1px solid {cfg['border']};">
                <div class="status-title" style="color: {cfg['accent']};">{cfg['title']}</div>
                <div style="color: #E2E8F0;">{cfg['desc']}</div>
            </div>
            </div>
        """, unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="panel-box"><div class="section-heading">Batch Telemetry Processing</div>', unsafe_allow_html=True)
    st.write("Upload a CSV telemetry log containing `coolant_inlet_temp_C` and `conductivity_live_uS_cm` columns for automated condition classification.")
    uploaded_file = st.file_uploader("Select CSV Telemetry File", type="csv")

    if uploaded_file is not None:
        batch_df = pd.read_csv(uploaded_file)
        required_cols = {"coolant_inlet_temp_C", "conductivity_live_uS_cm"}
        if required_cols.issubset(batch_df.columns):
            preds_deg = rf_reg.predict(batch_df[["coolant_inlet_temp_C", "conductivity_live_uS_cm"]])
            preds_status = rf_clf.predict(batch_df[["coolant_inlet_temp_C", "conductivity_live_uS_cm"]])

            batch_df["Predicted_Degradation_Pct"] = (preds_deg * 100).round(1)
            batch_df["Predicted_Health_Status"] = preds_status

            st.dataframe(batch_df.head(25), use_container_width=True)
            st.download_button(
                label="Export Diagnostic Report (CSV)",
                data=batch_df.to_csv(index=False).encode("utf-8"),
                file_name="coolant_diagnostic_report.csv",
                mime="text/csv"
            )
        else:
            st.error("Invalid schema. Uploaded CSV must contain columns: 'coolant_inlet_temp_C' and 'conductivity_live_uS_cm'.")
    st.markdown('</div>', unsafe_allow_html=True)

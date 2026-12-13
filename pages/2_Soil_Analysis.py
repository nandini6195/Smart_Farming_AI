import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Soil Analysis", page_icon="🪱", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="background:#E8F5E9; padding:20px 25px; border-radius:10px;
                border-left:6px solid #2E7D32; margin-bottom:20px;">
        <h1 style="color:#2E7D32; margin:0;">🪱 Soil Analysis</h1>
        <p style="color:#555; margin:5px 0 0 0;">
            Enter your soil's NPK values and pH level to get a colour-coded
            health assessment and fertiliser recommendations.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Reference ranges (agronomic standards) ───────────────────────────────────
RANGES = {
    "N": {"low": 20,  "high": 60,  "unit": "kg/ha", "label": "Nitrogen",   "symbol": "N"},
    "P": {"low": 15,  "high": 40,  "unit": "kg/ha", "label": "Phosphorus", "symbol": "P"},
    "K": {"low": 15,  "high": 40,  "unit": "kg/ha", "label": "Potassium",  "symbol": "K"},
    "pH":{"low": 6.0, "high": 7.5, "unit": "",      "label": "pH",         "symbol": "pH"},
}

REMEDIES = {
    "N": {
        "low":  "Apply **Urea** (46% N) at 50–100 kg/ha, or **Ammonium Sulphate**. "
                "Also consider green manure or compost to build organic nitrogen.",
        "high": "Avoid nitrogen fertilisers for this season. "
                "Plant nitrogen-consuming crops like maize or sunflower to draw down excess.",
    },
    "P": {
        "low":  "Apply **Single Super Phosphate (SSP)** at 40–60 kg/ha or "
                "**Diammonium Phosphate (DAP)**. Rock phosphate works for acidic soils.",
        "high": "Avoid phosphate fertilisers. Excess P can lock out zinc and iron — "
                "consider a soil flush with heavy irrigation.",
    },
    "K": {
        "low":  "Apply **Muriate of Potash (MOP)** at 25–50 kg/ha or "
                "**Sulphate of Potash (SOP)** for chloride-sensitive crops.",
        "high": "Excess potassium is rare but can compete with magnesium uptake. "
                "Avoid potash fertilisers for 1–2 seasons.",
    },
    "pH": {
        "low":  "Soil is **acidic**. Apply **Agricultural Lime (CaCO₃)** at 1–2 tonnes/ha "
                "to raise pH. Dolomitic lime also adds magnesium.",
        "high": "Soil is **alkaline**. Apply **Elemental Sulfur** at 100–200 kg/ha, "
                "or acidifying fertilisers like ammonium sulphate.",
    },
}


def get_status(key, value):
    """Returns status label, colour, and emoji for a given parameter value."""
    low  = RANGES[key]["low"]
    high = RANGES[key]["high"]
    if value < low:
        return "Deficient", "#E53935", "🔴"
    elif value > high:
        return "Excess", "#FB8C00", "🟠"
    else:
        return "Optimal", "#43A047", "🟢"


# ── Input form ────────────────────────────────────────────────────────────────
st.markdown("### 📋 Enter Soil Parameters")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**🧪 Soil Nutrients (kg/ha)**")
    N  = st.slider("Nitrogen (N)",    0,   140, 35, help="Nitrogen content in kg per hectare")
    P  = st.slider("Phosphorus (P)",  5,   145, 25, help="Phosphorus content in kg per hectare")
    K  = st.slider("Potassium (K)",   5,   205, 25, help="Potassium content in kg per hectare")

with col2:
    st.markdown("**🧫 Soil Chemistry**")
    pH = st.slider("Soil pH", 3.5, 10.0, 6.5, step=0.1,
                   help="pH 7 = neutral | below 7 = acidic | above 7 = alkaline")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="background:#F1F8E9; border-radius:8px; padding:12px;
                    border:1px solid #A5D6A7; font-size:0.85rem; color:#555;">
            <strong>Optimal ranges:</strong><br>
            N: 20–60 kg/ha &nbsp;|&nbsp; P: 15–40 kg/ha<br>
            K: 15–40 kg/ha &nbsp;|&nbsp; pH: 6.0–7.5
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)
analyse_clicked = st.button("🔬 Analyse Soil", type="primary", use_container_width=True)

if analyse_clicked:
    inputs = {"N": N, "P": P, "K": K, "pH": pH}

    # ── Status cards ──────────────────────────────────────────────────────────
    st.markdown("### 📊 Soil Health Report")
    c1, c2, c3, c4 = st.columns(4)
    cols = [c1, c2, c3, c4]
    keys = ["N", "P", "K", "pH"]

    all_statuses = {}
    for col, key in zip(cols, keys):
        val    = inputs[key]
        status, color, dot = get_status(key, val)
        unit   = RANGES[key]["unit"]
        label  = RANGES[key]["label"]
        low    = RANGES[key]["low"]
        high   = RANGES[key]["high"]
        all_statuses[key] = status

        col.markdown(
            f"""
            <div style="background:#fff; border-radius:10px; padding:18px;
                        border:2px solid {color}; text-align:center;">
                <div style="font-size:2rem;">{dot}</div>
                <div style="font-size:1.3rem; font-weight:700; color:{color};">{label}</div>
                <div style="font-size:1.8rem; font-weight:800; color:#1A1A1A;">
                    {val} <span style="font-size:0.85rem; color:#888;">{unit}</span>
                </div>
                <div style="font-size:0.9rem; color:{color}; font-weight:600;">{status}</div>
                <div style="font-size:0.75rem; color:#888;">Range: {low}–{high} {unit}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── NPK Bar chart ──────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📈 NPK Levels vs Optimal Range")

    chart_data = pd.DataFrame({
        "Nutrient": ["Nitrogen (N)", "Phosphorus (P)", "Potassium (K)"],
        "Your Value": [N, P, K],
        "Optimal Min": [RANGES["N"]["low"],  RANGES["P"]["low"],  RANGES["K"]["low"]],
        "Optimal Max": [RANGES["N"]["high"], RANGES["P"]["high"], RANGES["K"]["high"]],
    })

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Your Value",
        x=chart_data["Nutrient"],
        y=chart_data["Your Value"],
        marker_color=["#E53935" if all_statuses[k] == "Deficient"
                      else "#FB8C00" if all_statuses[k] == "Excess"
                      else "#43A047"
                      for k in ["N", "P", "K"]],
        text=chart_data["Your Value"],
        textposition="outside",
    ))
    fig.add_trace(go.Scatter(
        name="Optimal Min",
        x=chart_data["Nutrient"],
        y=chart_data["Optimal Min"],
        mode="markers+lines",
        line=dict(color="#1565C0", dash="dot"),
        marker=dict(size=8),
    ))
    fig.add_trace(go.Scatter(
        name="Optimal Max",
        x=chart_data["Nutrient"],
        y=chart_data["Optimal Max"],
        mode="markers+lines",
        line=dict(color="#0D47A1", dash="dot"),
        marker=dict(size=8),
    ))
    fig.update_layout(
        plot_bgcolor="#F9FBF9",
        paper_bgcolor="#F9FBF9",
        height=380,
        yaxis_title="kg/ha",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── pH Gauge ──────────────────────────────────────────────────────────────
    st.markdown("### 🧫 Soil pH Gauge")
    ph_color = (
        "#E53935" if pH < 6.0 else
        "#FB8C00" if pH > 7.5 else
        "#43A047"
    )
    fig_ph = go.Figure(go.Indicator(
        mode="gauge+number",
        value=pH,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Soil pH", "font": {"size": 20}},
        gauge={
            "axis": {"range": [3.5, 10.0], "tickwidth": 1},
            "bar": {"color": ph_color},
            "steps": [
                {"range": [3.5, 6.0], "color": "#FFCDD2"},
                {"range": [6.0, 7.5], "color": "#C8E6C9"},
                {"range": [7.5, 10.0], "color": "#FFE0B2"},
            ],
            "threshold": {
                "line": {"color": "#1A1A1A", "width": 3},
                "thickness": 0.75,
                "value": pH,
            },
        },
    ))
    fig_ph.update_layout(
        paper_bgcolor="#F9FBF9",
        height=300,
    )
    st.plotly_chart(fig_ph, use_container_width=True)

    # ── Recommendations ───────────────────────────────────────────────────────
    st.markdown("### 💡 Fertiliser & Amendment Recommendations")

    has_issue = False
    for key in ["N", "P", "K", "pH"]:
        status = all_statuses[key]
        label  = RANGES[key]["label"]
        val    = inputs[key]
        if status == "Deficient":
            has_issue = True
            st.error(
                f"**🔴 {label} is Deficient** (Your value: {val} — below minimum)\n\n"
                + REMEDIES[key]["low"]
            )
        elif status == "Excess":
            has_issue = True
            st.warning(
                f"**🟠 {label} is in Excess** (Your value: {val} — above maximum)\n\n"
                + REMEDIES[key]["high"]
            )

    if not has_issue:
        st.success(
            "✅ **All soil parameters are within optimal ranges!**\n\n"
            "Your soil is in good condition. Maintain with balanced fertilisation "
            "and regular soil testing every season."
        )

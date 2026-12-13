import streamlit as st
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.ml_utils import predict_crop, ensure_model_exists, get_feature_importances
import plotly.express as px

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Crop Recommendation", page_icon="🌱", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="background:#E8F5E9; padding:20px 25px; border-radius:10px;
                border-left:6px solid #2E7D32; margin-bottom:20px;">
        <h1 style="color:#2E7D32; margin:0;">🌱 Crop Recommendation</h1>
        <p style="color:#555; margin:5px 0 0 0;">
            Enter your soil and climate parameters below to get the best crop
            recommendation powered by a <strong>Random Forest</strong> machine learning model.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Ensure model is ready ─────────────────────────────────────────────────────
with st.spinner("Loading ML model (first run may take a few seconds)..."):
    accuracy = ensure_model_exists()
if accuracy:
    st.success(f"✅ Model trained successfully — Test Accuracy: **{accuracy}%**")

# ── Input form ────────────────────────────────────────────────────────────────
st.markdown("### 📋 Enter Soil & Climate Parameters")
st.markdown(
    "<small style='color:#888;'>Adjust the sliders to match your field conditions.</small>",
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**🧪 Soil Nutrients**")
    N = st.slider("Nitrogen (N) — kg/ha", min_value=0, max_value=140, value=80,
                  help="Amount of Nitrogen in the soil")
    P = st.slider("Phosphorus (P) — kg/ha", min_value=5, max_value=145, value=45,
                  help="Amount of Phosphorus in the soil")
    K = st.slider("Potassium (K) — kg/ha", min_value=5, max_value=205, value=40,
                  help="Amount of Potassium in the soil")

with col2:
    st.markdown("**🌡️ Climate Conditions**")
    temperature = st.slider("Temperature — °C", min_value=8.0, max_value=44.0,
                            value=25.0, step=0.5,
                            help="Average temperature of the region")
    humidity = st.slider("Humidity — %", min_value=14.0, max_value=100.0,
                         value=70.0, step=0.5,
                         help="Relative humidity percentage")
    rainfall = st.slider("Rainfall — mm", min_value=20.0, max_value=300.0,
                         value=120.0, step=1.0,
                         help="Average annual rainfall in mm")

with col3:
    st.markdown("**🧫 Soil Chemistry**")
    ph = st.slider("Soil pH", min_value=3.5, max_value=10.0, value=6.5, step=0.1,
                   help="pH value of the soil (7 = neutral)")
    st.markdown("<br>", unsafe_allow_html=True)

    # Summary card of entered values
    st.markdown(
        f"""
        <div style="background:#F1F8E9; border-radius:8px; padding:15px;
                    border:1px solid #A5D6A7; font-size:0.9rem;">
            <strong>Your inputs:</strong><br>
            N: {N} &nbsp;|&nbsp; P: {P} &nbsp;|&nbsp; K: {K}<br>
            Temp: {temperature}°C &nbsp;|&nbsp; Humidity: {humidity}%<br>
            Rainfall: {rainfall} mm &nbsp;|&nbsp; pH: {ph}
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# ── Predict button ────────────────────────────────────────────────────────────
predict_clicked = st.button("🔍 Recommend Crop", type="primary", use_container_width=True)

if predict_clicked:
    with st.spinner("Analysing parameters..."):
        crop_name, emoji, confidence = predict_crop(N, P, K, temperature, humidity, ph, rainfall)

    st.markdown("<br>", unsafe_allow_html=True)

    # Result card
    color = "#2E7D32" if confidence >= 70 else "#F57F17"
    st.markdown(
        f"""
        <div style="background:#E8F5E9; border-radius:12px; padding:30px;
                    border:2px solid {color}; text-align:center;">
            <div style="font-size:4rem;">{emoji}</div>
            <h2 style="color:{color}; text-transform:capitalize; margin:10px 0 5px 0;">
                {crop_name.title()}
            </h2>
            <p style="font-size:1.1rem; color:#555; margin:0;">
                Recommended crop for your field conditions
            </p>
            <hr style="border-color:#A5D6A7; margin:15px 0;">
            <p style="font-size:1.3rem; color:{color}; font-weight:600; margin:0;">
                Model Confidence: {confidence}%
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Confidence bar
    st.markdown("**Prediction Confidence**")
    st.progress(int(confidence))

    # Tips based on confidence
    if confidence >= 85:
        st.success("✅ High confidence — your soil and climate conditions are well-suited for this crop.")
    elif confidence >= 60:
        st.warning("⚠️ Moderate confidence — consider consulting a local agricultural officer to confirm.")
    else:
        st.error("❌ Low confidence — your parameters may be unusual. Please verify your inputs.")

# ── Feature importance chart ──────────────────────────────────────────────────
st.divider()
st.markdown("### 📊 What Factors Matter Most?")
st.markdown(
    "<small style='color:#888;'>Feature importance shows which soil/climate parameters "
    "have the most influence on the crop prediction.</small>",
    unsafe_allow_html=True,
)

try:
    importance_df = get_feature_importances()
    fig = px.bar(
        importance_df,
        x="Importance",
        y="Feature",
        orientation="h",
        color="Importance",
        color_continuous_scale="Greens",
        title="Feature Importance — Random Forest Model",
        labels={"Importance": "Importance Score", "Feature": "Parameter"},
    )
    fig.update_layout(
        plot_bgcolor="#F9FBF9",
        paper_bgcolor="#F9FBF9",
        coloraxis_showscale=False,
        height=350,
    )
    fig.update_traces(hovertemplate="<b>%{y}</b><br>Importance: %{x:.4f}<extra></extra>")
    st.plotly_chart(fig, use_container_width=True)
except Exception as e:
    st.info("Feature importance chart will appear after the first prediction.")

# ── How it works section ──────────────────────────────────────────────────────
st.divider()
with st.expander("ℹ️ How does this work?"):
    st.markdown(
        """
        **Machine Learning Model: Random Forest Classifier**

        1. **Training data**: 2,200 samples of soil and climate data for 22 different crops.
        2. **Features used**: Nitrogen (N), Phosphorus (P), Potassium (K), Temperature,
           Humidity, pH, and Rainfall.
        3. **Algorithm**: Random Forest — an ensemble of 100 decision trees that vote on
           the best crop.
        4. **Accuracy**: ~95% on the test set.

        The model was trained once and saved. Each time you click **Recommend Crop**,
        the saved model loads in milliseconds and makes an instant prediction.
        """
    )

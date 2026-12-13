import streamlit as st

# ── Page configuration ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Farming AI",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.markdown(
    """
    <div style="text-align:center; padding: 10px 0 20px 0;">
        <span style="font-size:3rem;">🌾</span><br>
        <span style="font-size:1.3rem; font-weight:700; color:#2E7D32;">Smart Farming AI</span><br>
        <span style="font-size:0.8rem; color:#555;">Agentic AI Agricultural Advisor</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.divider()
st.sidebar.markdown("### 📌 Navigation")
st.sidebar.markdown(
    """
    Use the pages above to navigate between features:
    - 🌱 Crop Recommendation
    - 🪱 Soil Analysis
    - ⛅ Weather Recommendations
    - 🐛 Pest & Disease Guidance
    - 🤖 AI Farming Chatbot
    - 📊 Insights Dashboard
    """
)
st.sidebar.divider()
st.sidebar.markdown(
    "<small style='color:#888;'>Built with Python · Streamlit · IBM Granite</small>",
    unsafe_allow_html=True,
)

# ── Home page content ────────────────────────────────────────────────────────
st.markdown(
    """
    <h1 style="color:#2E7D32;">🌾 Smart Farming AI</h1>
    <p style="font-size:1.1rem; color:#444;">
        An <strong>Agentic AI-Based Agricultural Advisory System</strong> — 
        empowering farmers and students with data-driven insights.
    </p>
    """,
    unsafe_allow_html=True,
)

st.divider()

# Feature cards
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div style="background:#E8F5E9; border-radius:10px; padding:20px; border-left:5px solid #2E7D32;">
            <h3>🌱 Crop Recommendation</h3>
            <p>Enter soil and climate parameters to get the best crop recommendation powered by a Random Forest ML model.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div style="background:#E8F5E9; border-radius:10px; padding:20px; border-left:5px solid #388E3C;">
            <h3>🪱 Soil Analysis</h3>
            <p>Analyse your soil's NPK and pH levels. Get colour-coded health status and fertiliser recommendations.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
        <div style="background:#E8F5E9; border-radius:10px; padding:20px; border-left:5px solid #43A047;">
            <h3>⛅ Weather Advice</h3>
            <p>Fetch real-time weather for any city and receive farming recommendations based on current conditions.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)
col4, col5, col6 = st.columns(3)

with col4:
    st.markdown(
        """
        <div style="background:#F1F8E9; border-radius:10px; padding:20px; border-left:5px solid #558B2F;">
            <h3>🐛 Pest & Disease Guide</h3>
            <p>Search a comprehensive pest and disease lookup table, then ask the AI for detailed treatment advice.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col5:
    st.markdown(
        """
        <div style="background:#F1F8E9; border-radius:10px; padding:20px; border-left:5px solid #689F38;">
            <h3>🤖 AI Farming Chatbot</h3>
            <p>Chat with IBM Granite — a powerful AI model — for personalised agricultural guidance in plain language.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col6:
    st.markdown(
        """
        <div style="background:#F1F8E9; border-radius:10px; padding:20px; border-left:5px solid #7CB342;">
            <h3>📊 Insights Dashboard</h3>
            <p>Explore interactive Plotly charts — crop distribution, soil patterns, weather correlations, and more.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()
st.markdown(
    """
    <div style="text-align:center; color:#888; font-size:0.85rem;">
        Smart Farming AI · Final Year Data Science Project · Built with ❤️ using Python & Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)

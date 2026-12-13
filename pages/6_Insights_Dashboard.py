import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Insights Dashboard", page_icon="📊", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="background:#E8F5E9; padding:20px 25px; border-radius:10px;
                border-left:6px solid #2E7D32; margin-bottom:20px;">
        <h1 style="color:#2E7D32; margin:0;">📊 Farming Insights Dashboard</h1>
        <p style="color:#555; margin:5px 0 0 0;">
            Explore interactive visualisations of crop distribution, soil nutrient patterns,
            climate correlations, and more — all from the 2,200-row crop dataset.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Load dataset once ─────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    return pd.read_csv(os.path.join("data", "crop_recommendation.csv"))

df = load_data()

# ── Summary metrics ───────────────────────────────────────────────────────────
m1, m2, m3, m4 = st.columns(4)
m1.metric("🌾 Total Samples",   f"{len(df):,}")
m2.metric("🌱 Unique Crops",    df["label"].nunique())
m3.metric("🌡️ Avg Temperature", f"{df['temperature'].mean():.1f} °C")
m4.metric("🌧️ Avg Rainfall",    f"{df['rainfall'].mean():.1f} mm")

st.divider()

# ── Chart layout: 2 columns ───────────────────────────────────────────────────

# ── Chart 1: Crop distribution ────────────────────────────────────────────────
st.markdown("### 🌱 Chart 1 — Crop Sample Distribution")
crop_counts = df["label"].value_counts().reset_index()
crop_counts.columns = ["Crop", "Count"]
fig1 = px.bar(
    crop_counts,
    x="Crop", y="Count",
    color="Count",
    color_continuous_scale="Greens",
    title="Number of Samples per Crop",
    labels={"Count": "Sample Count", "Crop": "Crop"},
)
fig1.update_layout(
    plot_bgcolor="#F9FBF9", paper_bgcolor="#F9FBF9",
    coloraxis_showscale=False, height=380,
    xaxis_tickangle=-40,
)
st.plotly_chart(fig1, use_container_width=True)

# ── Charts 2 & 3 side by side ─────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.markdown("### 🧪 Chart 2 — Average NPK per Crop")
    npk_avg = df.groupby("label")[["N", "P", "K"]].mean().reset_index()
    npk_melted = npk_avg.melt(id_vars="label", var_name="Nutrient", value_name="Average kg/ha")
    fig2 = px.bar(
        npk_melted,
        x="label", y="Average kg/ha",
        color="Nutrient",
        barmode="group",
        title="Average N, P, K per Crop",
        color_discrete_map={"N": "#2E7D32", "P": "#1565C0", "K": "#E53935"},
    )
    fig2.update_layout(
        plot_bgcolor="#F9FBF9", paper_bgcolor="#F9FBF9",
        height=400, xaxis_tickangle=-40,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig2, use_container_width=True)

with col_b:
    st.markdown("### 🌡️ Chart 3 — Temperature vs Rainfall")
    fig3 = px.scatter(
        df,
        x="temperature", y="rainfall",
        color="label",
        title="Temperature vs Rainfall (coloured by crop)",
        labels={"temperature": "Temperature (°C)", "rainfall": "Rainfall (mm)"},
        opacity=0.65,
        hover_data=["label", "humidity", "ph"],
    )
    fig3.update_layout(
        plot_bgcolor="#F9FBF9", paper_bgcolor="#F9FBF9",
        height=400,
        legend=dict(title="Crop", font=dict(size=10)),
    )
    st.plotly_chart(fig3, use_container_width=True)

# ── Charts 4 & 5 side by side ─────────────────────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    st.markdown("### 🔗 Chart 4 — Feature Correlation Heatmap")
    numeric_cols = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
    corr = df[numeric_cols].corr()
    fig4 = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdYlGn",
        title="Pearson Correlation Matrix",
        zmin=-1, zmax=1,
    )
    fig4.update_layout(
        paper_bgcolor="#F9FBF9",
        height=420,
    )
    st.plotly_chart(fig4, use_container_width=True)

with col_d:
    st.markdown("### 🌧️ Chart 5 — Rainfall Distribution by Crop")
    fig5 = px.box(
        df,
        x="label", y="rainfall",
        color="label",
        title="Rainfall Distribution per Crop (Box Plot)",
        labels={"label": "Crop", "rainfall": "Rainfall (mm)"},
    )
    fig5.update_layout(
        plot_bgcolor="#F9FBF9", paper_bgcolor="#F9FBF9",
        height=420,
        xaxis_tickangle=-40,
        showlegend=False,
    )
    st.plotly_chart(fig5, use_container_width=True)

# ── Chart 6: pH distribution ──────────────────────────────────────────────────
st.markdown("### 🧫 Chart 6 — Soil pH Distribution by Crop")
fig6 = px.violin(
    df,
    x="label", y="ph",
    color="label",
    box=True,
    title="Soil pH Distribution per Crop (Violin Plot)",
    labels={"label": "Crop", "ph": "Soil pH"},
)
fig6.update_layout(
    plot_bgcolor="#F9FBF9", paper_bgcolor="#F9FBF9",
    height=400, xaxis_tickangle=-40,
    showlegend=False,
)
st.plotly_chart(fig6, use_container_width=True)

# ── Raw dataset toggle ────────────────────────────────────────────────────────
st.divider()
show_data = st.toggle("📄 Show Raw Dataset")
if show_data:
    st.markdown(f"**Crop Recommendation Dataset** — {len(df):,} rows × {len(df.columns)} columns")
    st.dataframe(df, use_container_width=True, height=400)
    st.download_button(
        label="⬇️ Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="crop_recommendation.csv",
        mime="text/csv",
    )

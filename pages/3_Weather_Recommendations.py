import streamlit as st
import sys
import os
import plotly.graph_objects as go

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.weather_utils import get_weather, WMO_CODES

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Weather Recommendations", page_icon="⛅", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="background:#E8F5E9; padding:20px 25px; border-radius:10px;
                border-left:6px solid #2E7D32; margin-bottom:20px;">
        <h1 style="color:#2E7D32; margin:0;">⛅ Weather-Based Farming Recommendations</h1>
        <p style="color:#555; margin:5px 0 0 0;">
            Enter your city name to fetch real-time weather data and receive
            tailored farming advice. Powered by <strong>Open-Meteo</strong> (free, no API key needed).
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── City input ────────────────────────────────────────────────────────────────
col_in, col_btn = st.columns([4, 1])
with col_in:
    city_input = st.text_input(
        "Enter city name",
        placeholder="e.g. Mumbai, Delhi, Pune, Bangalore...",
        label_visibility="collapsed",
    )
with col_btn:
    fetch_clicked = st.button("🌐 Fetch Weather", type="primary", use_container_width=True)

# ── Weather icon helper ───────────────────────────────────────────────────────
def weather_icon(code):
    if code == 0:                   return "☀️"
    if code in (1, 2):              return "🌤️"
    if code == 3:                   return "☁️"
    if code in range(45, 50):       return "🌫️"
    if code in range(51, 56):       return "🌦️"
    if code in range(61, 66):       return "🌧️"
    if code in range(71, 78):       return "❄️"
    if code in range(80, 83):       return "⛈️"
    if code in range(95, 100):      return "🌩️"
    return "🌡️"

# ── Fetch and display ─────────────────────────────────────────────────────────
if fetch_clicked:
    if not city_input.strip():
        st.warning("Please enter a city name.")
    else:
        with st.spinner(f"Fetching weather for **{city_input}**..."):
            try:
                w = get_weather(city_input.strip())
            except ValueError as e:
                st.error(f"❌ {e}")
                st.stop()
            except ConnectionError as e:
                st.error(f"❌ Network error: {e}")
                st.stop()

        # ── Current conditions ────────────────────────────────────────────────
        st.markdown(f"### {weather_icon(w['weathercode'])} Current Weather in {w['city']}")
        st.markdown(
            f"<small style='color:#888;'>Lat: {w['latitude']:.2f} | "
            f"Lon: {w['longitude']:.2f}</small>",
            unsafe_allow_html=True,
        )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🌡️ Temperature", f"{w['temperature']} °C")
        m2.metric("💧 Humidity",    f"{w['humidity']} %")
        m3.metric("💨 Wind Speed",  f"{w['windspeed']} km/h")
        m4.metric("🌤️ Condition",   w["weather_description"])

        st.divider()

        # ── Farming advice ────────────────────────────────────────────────────
        st.markdown("### 🌾 Farming Advice for Today")
        for tip in w["farming_advice"]:
            if tip.startswith("✅"):
                st.success(tip)
            elif tip.startswith("⚠️"):
                st.warning(tip)
            elif tip.startswith("❌"):
                st.error(tip)
            else:
                st.info(tip)

        st.divider()

        # ── 7-day forecast chart ──────────────────────────────────────────────
        st.markdown("### 📅 7-Day Temperature Forecast")

        dates     = w["daily_dates"]
        max_temps = w["daily_max_temp"]
        min_temps = w["daily_min_temp"]
        precip    = w["daily_precipitation"]

        if dates and max_temps and min_temps:
            fig = go.Figure()

            # Shaded band between min and max
            fig.add_trace(go.Scatter(
                x=dates + dates[::-1],
                y=max_temps + min_temps[::-1],
                fill="toself",
                fillcolor="rgba(46,125,50,0.1)",
                line=dict(color="rgba(255,255,255,0)"),
                name="Temp Range",
                hoverinfo="skip",
            ))
            fig.add_trace(go.Scatter(
                x=dates, y=max_temps,
                mode="lines+markers",
                name="Max Temp (°C)",
                line=dict(color="#E53935", width=2),
                marker=dict(size=7),
                hovertemplate="%{x}<br>Max: %{y}°C<extra></extra>",
            ))
            fig.add_trace(go.Scatter(
                x=dates, y=min_temps,
                mode="lines+markers",
                name="Min Temp (°C)",
                line=dict(color="#1565C0", width=2),
                marker=dict(size=7),
                hovertemplate="%{x}<br>Min: %{y}°C<extra></extra>",
            ))
            fig.update_layout(
                plot_bgcolor="#F9FBF9",
                paper_bgcolor="#F9FBF9",
                height=350,
                xaxis_title="Date",
                yaxis_title="Temperature (°C)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig, use_container_width=True)

        # ── Rainfall forecast chart ───────────────────────────────────────────
        st.markdown("### 🌧️ 7-Day Rainfall Forecast")
        if dates and precip:
            fig_rain = go.Figure(go.Bar(
                x=dates,
                y=precip,
                marker_color="#1565C0",
                text=[f"{v} mm" for v in precip],
                textposition="outside",
                hovertemplate="%{x}<br>Rainfall: %{y} mm<extra></extra>",
            ))
            fig_rain.update_layout(
                plot_bgcolor="#F9FBF9",
                paper_bgcolor="#F9FBF9",
                height=300,
                xaxis_title="Date",
                yaxis_title="Rainfall (mm)",
            )
            st.plotly_chart(fig_rain, use_container_width=True)

        # ── 7-day advice summary table ────────────────────────────────────────
        st.divider()
        st.markdown("### 📋 Daily Forecast Summary")
        if dates:
            summary_rows = []
            for i, date in enumerate(dates):
                code = w["daily_weathercodes"][i] if i < len(w["daily_weathercodes"]) else 0
                summary_rows.append({
                    "Date":        date,
                    "Condition":   f"{weather_icon(code)} {WMO_CODES.get(code, 'N/A')}",
                    "Max Temp °C": max_temps[i] if i < len(max_temps) else "N/A",
                    "Min Temp °C": min_temps[i] if i < len(min_temps) else "N/A",
                    "Rainfall mm": precip[i]    if i < len(precip)    else "N/A",
                })
            import pandas as pd
            st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

else:
    # Placeholder before first search
    st.markdown(
        """
        <div style="text-align:center; padding:60px 20px; color:#888;">
            <div style="font-size:4rem;">⛅</div>
            <p style="font-size:1.1rem;">Enter a city name above and click <strong>Fetch Weather</strong>
            to see real-time conditions and farming advice.</p>
            <p style="font-size:0.85rem;">Examples: Mumbai · Delhi · Pune · Hyderabad · Chennai · Bangalore</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

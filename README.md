# 🌾 Smart Farming AI
### An Agentic AI-Based Agricultural Advisory System

A complete, multi-page Streamlit web application that helps farmers and students make
data-driven agricultural decisions using machine learning, real-time weather data,
rule-based pest guidance, and an IBM Granite-powered AI chatbot.

---

## 🚀 Features

| Page | Feature |
|---|---|
| 🌱 Crop Recommendation | Random Forest ML model — predicts best crop from 7 soil/climate inputs |
| 🪱 Soil Analysis | Rule-based NPK & pH health check with fertiliser recommendations |
| ⛅ Weather Recommendations | Live weather via Open-Meteo API + 7-day forecast charts |
| 🐛 Pest & Disease Guidance | Lookup table + IBM Granite AI advice |
| 🤖 AI Farming Chatbot | Full conversational chatbot using IBM Granite via watsonx.ai |
| 📊 Insights Dashboard | 6 interactive Plotly charts from the crop dataset |

---

## 🛠️ Tech Stack

- **Python 3.x**
- **Streamlit** — web UI framework
- **Pandas / NumPy** — data processing
- **Scikit-learn** — Random Forest ML model
- **Plotly** — interactive charts
- **Requests** — Open-Meteo weather API
- **IBM watsonx.ai** — IBM Granite AI model
- **Python-dotenv** — secure credential loading

---

## 📂 Folder Structure

```
Smart_Farming_AI/
├── app.py                        # Main entry point
├── .env                          # Your IBM credentials (never share)
├── requirements.txt
├── data/
│   ├── crop_recommendation.csv   # 2,200 rows, 22 crops
│   └── pest_disease_guide.csv    # Pest/disease reference table
├── models/
│   └── crop_model.pkl            # Auto-generated on first run
├── pages/
│   ├── 1_Crop_Recommendation.py
│   ├── 2_Soil_Analysis.py
│   ├── 3_Weather_Recommendations.py
│   ├── 4_Pest_Disease_Guidance.py
│   ├── 5_AI_Chatbot.py
│   └── 6_Insights_Dashboard.py
├── utils/
│   ├── ml_utils.py
│   ├── weather_utils.py
│   ├── pest_utils.py
│   └── watsonx_utils.py
└── .streamlit/
    └── config.toml               # Green farm theme
```

---

## ⚙️ Setup Instructions

### Step 1 — Clone or download the project

```bash
git clone <your-repo-url>
cd Smart_Farming_AI
```

### Step 2 — Create and activate a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac / Linux
source .venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure IBM watsonx.ai credentials

1. Create a free IBM Cloud account at https://cloud.ibm.com
2. Provision **watsonx.ai** (Lite/free plan) at https://dataplatform.cloud.ibm.com/wx/home
3. Create an **API key** at https://cloud.ibm.com/iam/apikeys
4. Create a **Project** in watsonx.ai and copy the Project ID

Create a file named `.env` in the project root:

```
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

> The app works without credentials — only the AI Chatbot and AI advice in the Pest page require them.

### Step 5 — Run the app

```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**

---

## 🤖 IBM Granite Chatbot

The chatbot uses IBM's `granite-3-8b-instruct` model — a powerful instruction-following
language model fine-tuned for practical, accurate responses. The system prompt anchors
it to farming topics only.

---

## 📊 ML Model Details

- **Algorithm**: Random Forest Classifier (100 trees)
- **Training data**: 2,200 samples, 22 crop classes
- **Features**: N, P, K, Temperature, Humidity, pH, Rainfall
- **Test accuracy**: ~95%
- **Model file**: `models/crop_model.pkl` (auto-generated on first run)

---

## 🌐 Weather API

Uses [Open-Meteo](https://open-meteo.com/) — a completely free, open-source weather API.
No API key or registration required. Provides current conditions and 7-day forecasts.

---

## 📸 Screenshots

*(Add screenshots to the `screenshots/` folder and link them here)*

---

## 👨‍🎓 About

**Project Title:** Smart Farming AI – An Agentic AI-Based Agricultural Advisory System  
**Type:** Final Year Data Science Project  
**Built with:** Python · Streamlit · IBM watsonx.ai · IBM Granite

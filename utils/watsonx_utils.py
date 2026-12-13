"""
watsonx_utils.py
----------------
IBM watsonx.ai / Granite AI integration.
- ask_granite(user_message, chat_history): sends a message to IBM Granite and returns the response.
Credentials are loaded from the .env file — never hardcoded.
"""

import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

WATSONX_API_KEY = (
    st.secrets.get("WATSONX_API_KEY", "")
    if hasattr(st, "secrets")
    else ""
) or os.getenv("WATSONX_API_KEY", "")

WATSONX_PROJECT_ID = (
    st.secrets.get("WATSONX_PROJECT_ID", "")
    if hasattr(st, "secrets")
    else ""
) or os.getenv("WATSONX_PROJECT_ID", "")

WATSONX_URL = (
    st.secrets.get(
        "WATSONX_URL",
        "https://us-south.ml.cloud.ibm.com"
    )
    if hasattr(st, "secrets")
    else "https://us-south.ml.cloud.ibm.com"
) or os.getenv(
    "WATSONX_URL",
    "https://us-south.ml.cloud.ibm.com"
)
# IBM Granite model — use the version available on your watsonx.ai environment
MODEL_ID = "meta-llama/llama-3-3-70b-instruct"

# Farming-specific system prompt
SYSTEM_PROMPT = (
    "You are a highly knowledgeable and practical agricultural advisor. "
    "You help farmers, students, and researchers with crop planning, soil health, "
    "pest management, weather interpretation, fertiliser use, and sustainable farming. "
    "Always give clear, concise, and actionable advice. "
    "If a question is not related to farming or agriculture, politely redirect "
    "the user back to farming topics."
)


def credentials_available() -> bool:
    """Returns True if all required credentials are set in the .env file."""
    return bool(WATSONX_API_KEY and WATSONX_PROJECT_ID and
                WATSONX_API_KEY != "your_api_key_here" and
                WATSONX_PROJECT_ID != "your_project_id_here")


def ask_granite(user_message: str, chat_history: list = None) -> str:
    """
    Sends a user message to IBM Granite via watsonx.ai and returns the response.

    Args:
        user_message  (str):  The user's question or message.
        chat_history  (list): List of {"role": "user"/"assistant", "content": "..."} dicts.

    Returns:
        str: The model's response text, or an error message string.
    """
    if not credentials_available():
        return (
            "⚠️ **IBM watsonx.ai credentials not configured.**\n\n"
            "Please open the `.env` file in your project root and fill in:\n"
            "```\nWATSONX_API_KEY=your_key_here\n"
            "WATSONX_PROJECT_ID=your_project_id_here\n"
            "WATSONX_URL=https://us-south.ml.cloud.ibm.com\n```\n\n"
            "See the README for instructions on obtaining these credentials."
        )

    try:
        from ibm_watsonx_ai import APIClient, Credentials
        from ibm_watsonx_ai.foundation_models import ModelInference

        credentials = Credentials(
            api_key=WATSONX_API_KEY,
            url=WATSONX_URL,
        )
        client = APIClient(credentials=credentials)

        model = ModelInference(
            model_id=MODEL_ID,
            api_client=client,
            project_id=WATSONX_PROJECT_ID,
            params={
                "max_new_tokens": 512,
                "temperature":    0.7,
                "repetition_penalty": 1.1,
            },
        )

        # Build a formatted prompt from history + current message
        history = chat_history or []
        # Build messages list for the chat API
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history[-6:]:  # keep last 6 turns for context
            messages.append({
                "role":    msg.get("role", "user"),
                "content": msg.get("content", ""),
            })
        messages.append({"role": "user", "content": user_message})

        response = model.chat(messages=messages)
        return response["choices"][0]["message"]["content"].strip()

    except ImportError:
        return (
            "❌ **ibm-watsonx-ai package not installed.**\n\n"
            "Run: `pip install ibm-watsonx-ai` in your terminal."
        )
    except Exception as e:
        error_msg = str(e)
        if "401" in error_msg or "Unauthorized" in error_msg:
            return "❌ **Invalid API key.** Please check your `WATSONX_API_KEY` in the `.env` file."
        if "403" in error_msg or "Forbidden" in error_msg:
            return "❌ **Access denied.** Check your `WATSONX_PROJECT_ID` and account permissions."
        if "404" in error_msg:
            return f"❌ **Model not found.** The model `{MODEL_ID}` may not be available on your plan."
        return f"❌ **Unexpected error:** {error_msg}"

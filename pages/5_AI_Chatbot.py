import streamlit as st
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.watsonx_utils import ask_granite, credentials_available

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="AI Farming Chatbot", page_icon="🤖", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="background:#E8F5E9; padding:20px 25px; border-radius:10px;
                border-left:6px solid #2E7D32; margin-bottom:20px;">
        <h1 style="color:#2E7D32; margin:0;">🤖 AI Farming Chatbot</h1>
        <p style="color:#555; margin:5px 0 0 0;">
            Ask any farming question in plain language. Powered by
            <strong>IBM Granite</strong> via watsonx.ai — your intelligent agricultural advisor.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Credential warning ────────────────────────────────────────────────────────
if not credentials_available():
    st.warning(
        "⚠️ **IBM watsonx.ai credentials not found.**  \n"
        "Open the `.env` file in your project root and add your "
        "`WATSONX_API_KEY`, `WATSONX_PROJECT_ID`, and `WATSONX_URL`.  \n"
        "The chatbot will show an error message until credentials are configured."
    )

# ── Suggested questions ───────────────────────────────────────────────────────
with st.expander("💡 Example questions to ask", expanded=False):
    st.markdown(
        """
        - What is the best fertiliser for rice cultivation?
        - How do I control aphids on wheat without chemicals?
        - When is the best time to plant maize in a tropical climate?
        - What are the signs of nitrogen deficiency in plants?
        - How much water does cotton need per week?
        - What crops grow well in sandy soil with low rainfall?
        - How do I improve acidic soil for vegetable farming?
        - What is integrated pest management?
        """
    )

st.divider()

# ── Session state for chat history ───────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🤖 Chatbot Controls")
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown(
        "<small style='color:#888;'>The chatbot remembers the last 6 messages "
        "for context in each session.</small>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown(
        """
        **Model:** Llama 3.3 70B Instruct
        **Provider:** IBM watsonx.ai
        **Topic:** Agriculture only
        """
    )

# ── Render chat history ───────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Chat input ────────────────────────────────────────────────────────────────
user_input = st.chat_input("Ask a farming question... (e.g. How do I control pests in rice?)")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("IBM Granite is thinking..."):
            response = ask_granite(
                user_message=user_input,
                chat_history=st.session_state.messages[:-1],  # exclude current message
            )
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})

# ── Empty state ───────────────────────────────────────────────────────────────
if not st.session_state.messages:
    st.markdown(
        """
        <div style="text-align:center; padding:50px 20px; color:#888;">
            <div style="font-size:4rem;">🤖</div>
            <p style="font-size:1.1rem;">
                Start a conversation by typing your farming question below.
            </p>
            <p style="font-size:0.85rem;">
                IBM Granite will give you practical, evidence-based agricultural advice.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

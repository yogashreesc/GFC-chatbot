"""
GFC Financial Chatbot - Streamlit web interface.

Run:
    streamlit run app.py
"""

import hashlib

import streamlit as st

from chatbot import FinancialChatbot
from voice_input import VoiceInputError, transcribe_audio

st.set_page_config(
    page_title="GFC Financial Chatbot",
    page_icon="\U0001F4B0",
    layout="centered",
)


@st.cache_resource
def get_bot() -> FinancialChatbot:
    return FinancialChatbot()


bot = get_bot()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! Ask me for a company profile, a common question, or financial "
                "results for Microsoft, Tesla, or Apple. You can type or use voice input."
            ),
        }
    ]

with st.sidebar:
    st.header("GFC Financial Chatbot")
    st.caption("BCG Virtual Experience Program - Rule-Based Prototype")
    st.markdown("**Supported companies:** Microsoft, Tesla, Apple")
    st.markdown("**Fiscal years:** 2023, 2024, 2025")
    st.markdown("**Metrics:** Revenue, Net Income, Total Assets, Total Liabilities, Operating Cash Flow")
    st.divider()
    st.markdown("**Try a question:**")
    st.markdown(
        "- Hiiii there!\n"
        "- How are you?\n"
        "- What products does Tesla make?\n"
        "- Tell me about all three companies\n"
        "- What was Microsoft's revenue in 2025?\n"
        "- Compare all three companies' revenue in 2025.\n"
        "- Which company had the highest net income?\n"
        "- What about 2024?"
    )
    st.divider()
    if st.button("Clear conversation", use_container_width=True):
        bot.reset()
        st.session_state.messages = st.session_state.messages[:1]
        st.rerun()

st.title("GFC Financial Chatbot")
st.caption("Rule-based answers from official SEC Form 10-K data | USD millions")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

voice_audio = st.audio_input(
    "Ask by voice (English)",
    sample_rate=16000,
    help="Audio is transcribed on this computer. The first use downloads a speech model.",
)
voice_prompt = None
if voice_audio is not None:
    audio_bytes = voice_audio.getvalue()
    audio_digest = hashlib.sha256(audio_bytes).hexdigest()
    if audio_digest != st.session_state.get("last_voice_digest"):
        try:
            with st.spinner("Transcribing voice locally..."):
                voice_prompt = transcribe_audio(audio_bytes)
        except VoiceInputError as exc:
            st.error(f"Voice input is unavailable: {exc}")
        else:
            st.session_state.last_voice_digest = audio_digest
            if voice_prompt:
                st.caption(f"Recognized: {voice_prompt}")
            else:
                st.info("No speech was recognized. Please try recording again.")

text_prompt = st.chat_input("Ask a question by typing...")
prompt = text_prompt or voice_prompt
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    response = bot.process(prompt)
    with st.chat_message("assistant"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})

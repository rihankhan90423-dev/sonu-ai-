
import streamlit as st
from google import genai
from google.genai import types
from datetime import datetime

# ---------------- PAGE SETTINGS ----------------
st.set_page_config(
    page_title="Sonu AI Studio",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- PREMIUM DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #10101b, #19172a, #111827);
    color: #f8fafc;
}
.block-container {
    max-width: 1150px;
    padding-top: 2rem;
}
.hero {
    padding: 30px;
    border: 1px solid #a78bfa;
    border-radius: 22px;
    background: linear-gradient(120deg, #272044, #172b40);
    margin-bottom: 25px;
}
.hero h1 {
    color: #f8d477;
    font-size: 38px;
    margin-bottom: 8px;
}
.hero p {
    color: #d8d5e8;
    font-size: 16px;
}
div[data-testid="stChatMessage"] {
    background: #202338;
    border: 1px solid #353952;
    border-radius: 16px;
    padding: 12px;
}
.stButton button {
    border-radius: 12px;
    border: 1px solid #a78bfa;
    font-weight: 600;
}
.small-card {
    background: #202338;
    border: 1px solid #393c58;
    border-radius: 14px;
    padding: 15px;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>🤖 Sonu AI Studio</h1>
    <p>Your smart partner for coding, websites, apps, ideas and creativity.</p>
    <p>Think less. Create faster. Build better.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- SESSION DATA ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_answer" not in st.session_state:
    st.session_state.last_answer = ""

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## ⚙️ Studio Settings")

    api_key = st.text_input(
        "Google Gemini API Key",
        type="password",
        help="Your key is used for this session. Never share it."
    )

    st.caption("Gemini API usage may have free quotas and usage limits.")

    st.divider()

    mode = st.selectbox(
        "Choose your workspace",
        [
            "Smart Assistant",
            "Code Generator",
            "Website Builder",
            "App Builder",
            "Debug & Fix Code",
            "Business & Content"
        ]
    )

    language = st.selectbox(
        "Answer language",
        ["Hindi (simple)", "Hinglish", "English"]
    )

    detail = st.select_slider(
        "Answer detail",
        options=["Short", "Balanced", "Detailed"],
        value="Balanced"
    )

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_answer = ""
        st.rerun()

    st.markdown(
        "<div class='small-card'>"
        "✨ <b>Sonu AI Studio</b><br>"
        "Build websites, apps and code with AI."
        "</div>",
        unsafe_allow_html=True
    )

# ---------------- AI INSTRUCTIONS ----------------
def make_instruction():
    language_rules = {
        "Hindi (simple)": "Answer in simple, clear Hindi.",
        "Hinglish": "Answer in natural Hinglish.",
        "English": "Answer in clear English."
    }

    mode_rules = {
        "Smart Assistant":
            "You are a helpful expert assistant.",
        "Code Generator":
            "You are an expert software engineer. Write complete, runnable, clean code. Explain where files belong and how to run it.",
        "Website Builder":
            "You are a premium website designer and full-stack developer. Create responsive, modern, mobile-first websites with polished UI and complete code.",
        "App Builder":
            "You are an expert app developer. Create practical, complete app code and explain setup and deployment.",
        "Debug & Fix Code":
            "You are a senior debugging engineer. Find errors, explain their cause and provide corrected complete code.",
        "Business & Content":
            "You are an expert in business ideas, marketing, content and productivity."
    }

    detail_rules = {
        "Short": "Keep answers concise.",
        "Balanced": "Give useful detail without unnecessary length.",
        "Detailed": "Give thorough, step-by-step answers."
    }

    return (
        "You are Sonu AI Studio, a professional and reliable AI assistant. "
        + language_rules[language] + " "
        + mode_rules[mode] + " "
        + detail_rules[detail] + " "
        "Be accurate and honest. Never invent completed actions. "
        "For code, use correct syntax, complete examples and clear file names. "
        "For website requests, prioritize responsive design, accessibility, "
        "good performance and attractive professional UI. "
        "Ask only essential clarification questions."
    )

# ---------------- CHAT DISPLAY ----------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------- QUICK PROMPTS ----------------
st.markdown("### ⚡ Quick Start")

quick_prompts = [
    "Create a premium business website",
    "Write a Python AI chatbot",
    "Build an HTML landing page",
    "Fix my code errors"
]

cols = st.columns(4)

for index, item in enumerate(quick_prompts):
    if cols[index].button(item, use_container_width=True):
        st.session_state.quick_prompt = item

# ---------------- CHAT INPUT ----------------
prompt = st.chat_input(
    "Tell Sonu AI what you want to create..."
)

if "quick_prompt" in st.session_state:
    prompt = st.session_state.pop("quick_prompt")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if not api_key:
            st.warning(
                "Please enter your Google Gemini API key "
                "in the sidebar to start AI responses."
            )
        else:
            try:
                client = genai.Client(api_key=api_key)

                conversation = ""
                for message in st.session_state.messages[-16:]:
                    speaker = (
                        "User" if message["role"] == "user"
                        else "Sonu AI"
                    )
                    conversation += (
                        f"\n{speaker}: {message['content']}\n"
                    )

                with st.spinner("Sonu AI is thinking..."):
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=conversation,
                        config=types.GenerateContentConfig(
                            system_instruction=make_instruction(),
                            temperature=0.4,
                            max_output_tokens=8192
                        )
                    )

                answer = response.text

                if not answer:
                    answer = "Sorry, AI returned an empty response."

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                st.session_state.last_answer = answer

            except Exception as error:
                st.error(
                    "AI Error: " + str(error)
                )
                st.info(
                    "Check your API key, internet connection, "
                    "model availability and API quota."
                )

# ---------------- DOWNLOAD ANSWER ----------------
if st.session_state.last_answer:
    st.divider()
    st.download_button(
        "⬇️ Download Last Answer",
        data=st.session_state.last_answer,
        file_name="sonu_ai_answer.txt",
        mime="text/plain",
        use_container_width=True
    )

st.divider()
st.caption(
    "Sonu AI Studio | Built for creativity and productivity"
)

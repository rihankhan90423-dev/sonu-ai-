
import streamlit as st
from openai import OpenAI
from anthropic import Anthropic

st.set_page_config(
    page_title="Sonu AI Smart Chat",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Sonu AI Smart Chat")
st.caption("Smart AI Assistant | Hindi | Hinglish | English")

with st.sidebar:
    st.header("⚙️ AI Settings")

    mode = st.radio(
        "AI Mode",
        ["Smart Mix", "Claude only", "ChatGPT only"]
    )

    claude_key = st.text_input(
        "Anthropic API Key",
        type="password"
    )

    openai_key = st.text_input(
        "OpenAI API Key",
        type="password"
    )

    claude_model = st.text_input(
        "Claude Model",
        value="claude-sonnet-4-5"
    )

    openai_model = st.text_input(
        "OpenAI Model",
        value="gpt-4.1-mini"
    )

    language = st.selectbox(
        "Reply Language",
        ["Hindi (simple)", "Hinglish", "English"]
    )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.caption("API usage par charges lag sakte hain.")

if "messages" not in st.session_state:
    st.session_state.messages = []

def language_instruction():
    if language == "Hindi (simple)":
        return "Reply in simple Hindi."
    if language == "Hinglish":
        return "Reply in natural Hinglish."
    return "Reply in clear English."

def ask_claude(history):
    client = Anthropic(api_key=claude_key)

    response = client.messages.create(
        model=claude_model,
        max_tokens=1500,
        system=(
            "You are Sonu AI. Think carefully and give "
            "accurate, helpful answers. "
            + language_instruction()
        ),
        messages=history
    )

    return "".join(
        block.text
        for block in response.content
        if block.type == "text"
    )

def ask_openai(history, draft=None):
    client = OpenAI(api_key=openai_key)

    messages = [
        {
            "role": "system",
            "content": (
                "You are Sonu AI, a helpful assistant. "
                "Give clear, practical and accurate answers. "
                + language_instruction()
            )
        }
    ]

    messages.extend(history)

    if draft:
        messages.append({
            "role": "user",
            "content": (
                "Improve this draft, correct mistakes "
                "and give the final answer:\n" + draft
            )
        })

    response = client.responses.create(
        model=openai_model,
        input=messages
    )

    return response.output_text

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Sonu AI se kuch bhi poochho...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant"):
        try:
            with st.spinner("Sonu AI soch raha hai..."):

                if mode == "Claude only":
                    if not claude_key:
                        raise ValueError("Claude API key sidebar mein daalo.")
                    answer = ask_claude(history)

                elif mode == "ChatGPT only":
                    if not openai_key:
                        raise ValueError("OpenAI API key sidebar mein daalo.")
                    answer = ask_openai(history)

                else:
                    if not claude_key or not openai_key:
                        raise ValueError(
                            "Smart Mix ke liye dono API keys zaroori hain."
                        )

                    draft = ask_claude(history)
                    answer = ask_openai(history, draft)

            st.markdown(answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as e:
            st.error(f"Error: {e}")

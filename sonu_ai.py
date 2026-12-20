import streamlit as st
from openai import OpenAI
from anthropic import Anthropic

st.set_page_config(page_title="Sonu AI – Smart Chat", page_icon="🤖", layout="wide")

st.markdown("""
<style>
.main {max-width: 980px; padding-top: 1.2rem;}
.hero {padding: 1.2rem 1.4rem; border-radius: 18px; background: linear-gradient(120deg,#54243b,#8a3f58); color: white; margin-bottom: 1rem;}
.hero h1 {margin:0; color:white;}
.hero p {margin:.35rem 0 0 0; opacity:.92;}
.small-note {font-size:.88rem; opacity:.8;}
.stChatMessage {border-radius: 14px;}
</style>
<div class="hero">
<h1>🤖 Sonu AI – Smart Chat</h1>
<p>Claude ki gehri soch + ChatGPT ka aasaan samjhaane ka andaaz</p>
</div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("⚙️ AI Settings")
    mode = st.radio("AI mode", ["Smart Mix (Claude + ChatGPT)", "Claude only", "ChatGPT only"])
    st.caption("API keys yahin enter karein. Keys save nahi hoti; app restart hone par dobara dalni pad sakti hain.")
    claude_key = st.text_input("Anthropic / Claude API key", type="password", help="Claude API key")
    openai_key = st.text_input("OpenAI API key", type="password", help="OpenAI API key")
    st.divider()
    claude_model = st.text_input("Claude model", value="claude-sonnet-4-5")
    openai_model = st.text_input("OpenAI model", value="gpt-4.1-mini")
    language = st.selectbox("Reply language", ["Hindi (simple)", "Hinglish", "English", "User's language"])
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.caption("API usage par provider ke hisaab se charges lag sakte hain.")

def get_text_from_anthropic(response):
    return "\n".join(block.text for block in response.content if getattr(block, "type", "") == "text")

def call_claude(history, key, model, language):
    client = Anthropic(api_key=key)
    lang_instruction = {
        "Hindi (simple)": "Reply in simple, clear Hindi.",
        "Hinglish": "Reply in natural Hinglish (Hindi in Roman script where suitable).",
        "English": "Reply in clear English.",
        "User's language": "Reply in the same language and style as the user."
    }[language]
    system = (
        "You are the deep-reasoning specialist inside Sonu AI. Think carefully, solve the actual problem, "
        "be accurate, identify uncertainty, and give practical steps. Do not invent facts. "
        + lang_instruction
    )
    api_messages = [{"role": m["role"], "content": m["content"]} for m in history]
    response = client.messages.create(
        model=model,
        max_tokens=1800,
        system=system,
        messages=api_messages
    )
    return get_text_from_anthropic(response)

def call_openai(history, key, model, language, claude_draft=None):
    client = OpenAI(api_key=key)
    lang_instruction = {
        "Hindi (simple)": "Reply in simple, clear Hindi.",
        "Hinglish": "Reply in natural Hinglish (Hindi in Roman script where suitable).",
        "English": "Reply in clear English.",
        "User's language": "Reply in the same language and style as the user."
    }[language]
    instructions = (
        "You are the clear-explanation and practical-help specialist inside Sonu AI. "
        "Explain naturally, organize the answer, and make next steps easy to follow. "
        "Be honest about limitations and never claim an action was completed unless it was. "
        + lang_instruction
    )
    input_messages = [{"role": m["role"], "content": m["content"]} for m in history]
    if claude_draft:
        input_messages.append({
            "role": "user",
            "content": "Claude's reasoning draft is below. Check it for mistakes, improve it, and explain the final answer clearly. Do not blindly repeat it:\n\n" + claude_draft
        })
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=input_messages
    )
    return response.output_text

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Apna sawaal yahan likhein…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    history = st.session_state.messages[-16:]
    with st.chat_message("assistant"):
        try:
            if mode == "Claude only":
                if not claude_key:
                    st.error("Sidebar mein Claude API key daaliye.")
                    st.stop()
                with st.spinner("Claude soch raha hai…"):
                    answer = call_claude(history, claude_key, claude_model, language)
            elif mode == "ChatGPT only":
                if not openai_key:
                    st.error("Sidebar mein OpenAI API key daaliye.")
                    st.stop()
                with st.spinner("ChatGPT jawab taiyar kar raha hai…"):
                    answer = call_openai(history, openai_key, openai_model, language)
            else:
                if not claude_key or not openai_key:
                    st.error("Smart Mix ke liye dono API keys sidebar mein daalni hongi.")
                    st.stop()
                with st.spinner("Step 1/2: Claude gehra analysis kar raha hai…"):
                    claude_draft = call_claude(history, claude_key, claude_model, language)
                with st.spinner("Step 2/2: ChatGPT jawab ko aasaan bana raha hai…"):
                    answer = call_openai(history, openai_key, openai_model, language, claude_draft)
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.error("AI request mein dikkat aayi. API key, model name, billing/credits aur internet check karein.")
            st.caption(str(e))

st.divider()
st.markdown(
    "<p class='small-note'>Note: Sonu AI ek independent app hai. Iske liye OpenAI aur Anthropic API accounts/keys alag se chahiye. "
    "API usage free hone ki guarantee nahi hai. Is app mein chat history sirf current session mein rehti hai.</p>",
    unsafe_allow_html=True
)

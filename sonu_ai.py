import streamlit as st
from google import genai

st.set_page_config(
    page_title="Sonu AI Studio",
    page_icon="✦",
    layout="wide"
)

# Chat color choices
colors = {
    "Blue": "#287BFF",
    "Cyan": "#00D5E8",
    "Teal": "#00BFA5",
    "Green": "#35C878"
}

# Sidebar
st.sidebar.markdown("## ✦ Sonu AI Studio")
st.sidebar.caption("Your AI Creative Workspace")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "MENU",
    ["New Chat", "Images", "Videos", "Dev Assistant", "Projects"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### YOUR CHATS")
st.sidebar.caption("Your conversations will appear here.")

st.sidebar.markdown("---")
api_key = st.sidebar.text_input(
    "Gemini API Key",
    type="password",
    placeholder="Paste your API key"
)

st.sidebar.markdown(
    "<small>Sonu AI Studio • Version 2.0</small>",
    unsafe_allow_html=True
)

# Chat color selector
if "chat_color" not in st.session_state:
    st.session_state.chat_color = "Blue"

if "messages" not in st.session_state:
    st.session_state.messages = []

accent = colors[st.session_state.chat_color]

# Design
st.markdown(f"""
<style>
.stApp {{
    background: #080E1B;
    color Earthy Brown

HEX: #8B4513
}}
[data-testid="stSidebar"] {{
    background: #0B1426;
    border-right: 1px solid #1B3150;
}}
h1, h2, h3 {{
    color: #F4F8FF;
}}
.hero {{
    text-align: center;
    padding: 55px 10px 25px 10px;
}}
.orb {{
    width: 115px;
    height: 115px;
    margin: auto;
    border-radius: 50%;
    background: radial-gradient(
        circle at 35% 30%,
        #A5FFFF,
        #00C7E8 40%,
        #176BFF 65%,
        #07152F 100%
    );
    box-shadow: 0 0 35px #087DFF, 0 0 75px #00C8D8;
}}
.welcome {{
    color: #00D5E8;
    letter-spacing: 4px;
    font-size: 13px;
    font-weight: bold;
    margin-top: 30px;
}}
.hero h1 {{
    font-size: 38px;
    margin-top: 12px;
}}
.hero p {{
    color: #9BAFCB;
}}
.stChatMessage {{
    background: #101D32;
    Cream: 1px solid HEX: #FFF5E1
    border-radius: 15px;
    Creamy 
}}.  Earthy Brown

HEX: #8B4513
.stChatInput {{
    border-color: {accent} !important;
}}
div.stButton > button {{
    background: #101D32;
    color: white;
    border: 1px solid #244466;
    border-radius: 13px;
    min-height: 65px;
    width: 100%;
}}
div.stButton > button:hover {{
    border-color: {accent};
    color: {accent};
}}
.chat-color {{
    color: {accent};
    font-weight: bold;
}}
</style>
""", unsafe_allow_html=True)

# Top bar
top1, top2 = st.columns([4, 1])
with top1:
    st.markdown("**✦ SONU AI v2.0**")
with top2:
    st.markdown("**Dashboard**")

# Main welcome screen
st.markdown("""
<div class="hero">
    <div class="orb"></div>
    <div class="welcome">WELCOME TO SONU AI</div>
    <h1>Bring your ideas to life.</h1>
    <p>Your personal AI assistant for creativity, coding and more.</p>
</div>
""", unsafe_allow_html=True)

# Chat color
c1, c2 = st.columns([1, 3])
with c1:
    st.markdown('<p class="chat-color">● CHAT COLOR</p>',
                unsafe_allow_html=True)
with c2:
    st.session_state.chat_color = st.selectbox(
        "Choose chat color",
        list(colors.keys()),
        index=list(colors.keys()).index(st.session_state.chat_color),
        label_visibility="collapsed"
    )

# Feature cards
st.markdown("### Explore your AI tools")
a, b, c = st.columns(3)

with a:
    if st.button("🖼️  Image Generator"):
        st.info("Image Generator feature is coming soon.")

with b:
    if st.button("🎬  Video Generator"):
        st.info("Video Generator feature is coming soon.")

with c:
    if st.button("💻  Dev Assistant"):
        st.session_state.messages.append({
            "role": "user",
            "content": "Help me with coding."
        })
        st.rerun()

st.markdown("---")
st.markdown("### Chat with Sonu AI")

# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
prompt = st.chat_input("Ask me anything...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    if not api_key:
        answer = "Please add your Gemini API Key in the left sidebar."
    else:
        try:
            client = genai.Client(api_key=api_key)

            history = []
            for msg in st.session_state.messages:
                history.append(
                    msg["role"].upper() + ": " + msg["content"]
                )

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents="\n".join(history)
            )
            answer = response.text or "I could not generate a response."

        except Exception as e:
            answer = "AI Error: " + str(e)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    with st.chat_message("assistant"):
        st.markdown(answer)

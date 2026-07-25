import os
import re
import json
from datetime import datetime

import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# ------------------------------------------------------------------
# 1. PAGE SETUP
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Mera Khud Ka AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🤖 Mera Khud Ka AI")
st.caption("Apna personal coding assistant — files ke saath bhi, bina slowdown ke.")

# ------------------------------------------------------------------
# 2. SIDEBAR (Settings + File Upload + Controls)
# ------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")

    # API key: pehle secrets se lo, phir env var, nahi to user input
    try:
        default_key = st.secrets.get("GROQ_API_KEY", "") if "GROQ_API_KEY" in st.secrets else ""
    except FileNotFoundError:
        default_key = ""
    if not default_key:
        default_key = os.environ.get("GROQ_API_KEY", "")
    api_key = st.text_input(
        "Apni Groq API Key:",
        value=default_key,
        type="password",
        help="Isko sidebar me daalo. St.secrets ya env var GROQ_API_KEY bhi kaam karega.",
    )

    model_name = st.selectbox(
        "AI Model chuno:",
        options=[
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "llama-3.2-11b-vision-preview",
            "mixtral-8x7b-32768",
            "gemma2-9b-it",
        ],
        index=0,
        help="llama-3.3-70b sabse balanced aur fast hai coding ke liye.",
    )

    temperature = st.slider("Creativity (temperature):", 0.0, 1.0, 0.0, 0.05)

    st.markdown("---")
    st.subheader("📂 File Upload")
    uploaded_file = st.file_uploader(
        "TXT, Python, CSV, JSON, Markdown, ya image upload karo",
        type=["txt", "py", "csv", "md", "json", "jpg", "jpeg", "png", "webp"],
    )

    st.markdown("---")
    if st.button("🧹 Chat clear karo", use_container_width=True):
        st.session_state.messages = []
        st.session_state.file_context = ""
        st.rerun()

# ------------------------------------------------------------------
# 3. FILE READING
# ------------------------------------------------------------------
def read_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return None, None, ""

    name = uploaded_file.name
    mime = uploaded_file.type or ""
    raw = uploaded_file.getvalue()

    # Image ke liye bas metadata lete hain (vision model automatically dekh lega)
    if mime.startswith("image/"):
        return name, mime, raw

    # Text files
    encodings = ["utf-8", "utf-8-sig", "latin-1", "windows-1252"]
    for enc in encodings:
        try:
            return name, mime, raw.decode(enc)
        except (UnicodeDecodeError, AttributeError):
            continue
    return name, mime, "[error: file decode nahi ho paayi]"


file_name, file_mime, file_context = read_uploaded_file(uploaded_file)

if uploaded_file is not None:
    if file_mime and file_mime.startswith("image/"):
        st.success(f"✅ Image `{file_name}` load ho gayi.")
        st.image(file_context, use_container_width=True)
    else:
        st.success(f"✅ `{file_name}` successfully load ho gayi.")
        with st.expander("File ka preview", expanded=False):
            st.code(file_context, language="python" if file_name.endswith(".py") else None)

# ------------------------------------------------------------------
# 4. CHAT MEMORY
# ------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    role = msg["role"]
    content = msg["content"]
    with st.chat_message(role):
        if isinstance(content, str):
            st.markdown(content)
        else:
            st.markdown("[non-text content]")

# ------------------------------------------------------------------
# 5. CHAT INPUT
# ------------------------------------------------------------------
user_input = st.chat_input("Apna coding task likho...")

if user_input:
    if not api_key:
        st.warning("⚠️ Pehle sidebar me apni Groq API Key daalo.")
        st.stop()

    # User message show karo
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Final prompt banana
    final_content = user_input
    if file_context:
        if isinstance(file_context, bytes) and file_mime.startswith("image/"):
            # Vision model ke liye image + text message
            import base64
            b64 = base64.b64encode(file_context).decode("utf-8")
            final_content = [
                {"type": "text", "text": user_input},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{file_mime};base64,{b64}"},
                },
            ]
        else:
            final_content = (
                f"{user_input}\n\n"
                f"--- UPLOAD KI GAYI FILE: {file_name} ---\n"
                f"{file_context}\n"
                f"---------------------------------------"
            )

    # System prompt for coding assistant
    system_prompt = (
        "Tum ek expert coding assistant ho. Hamesha: "
        "(1) concise aur kaam-ka code do, "
        "(2) har code block ke saath language specify karo, "
        "(3) explanation Hindi-English mix mein chhoti do, "
        "(4) user ne file upload ki hai toh usse directly analyze karo."
    )

    # LangChain message list banana
    langchain_messages = [SystemMessage(content=system_prompt)]
    for m in st.session_state.messages[:-1]:
        if m["role"] == "user":
            langchain_messages.append(HumanMessage(content=m["content"]))
        elif m["role"] == "assistant":
            langchain_messages.append(AIMessage(content=m["content"]))
    langchain_messages.append(HumanMessage(content=final_content))

    # AI call
    llm = ChatGroq(
        api_key=api_key,
        model_name=model_name,
        temperature=temperature,
        streaming=True,
    )

    with st.chat_message("assistant"):
        with st.spinner("AI soch raha hai..."):
            try:
                response_stream = llm.stream(langchain_messages)
                full_response = st.write_stream(response_stream)
                st.session_state.messages.append(
                    {"role": "assistant", "content": full_response}
                )
            except Exception as e:
                st.error(f"❌ Error aaya: {e}")

# ------------------------------------------------------------------
# 6. DOWNLOAD CHAT HISTORY
# ------------------------------------------------------------------
if st.session_state.messages:
    chat_export = json.dumps(st.session_state.messages, indent=2, ensure_ascii=False)
    st.sidebar.download_button(
        label="⬇️ Chat download karo (JSON)",
        data=chat_export,
        file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json",
        use_container_width=True,
    )

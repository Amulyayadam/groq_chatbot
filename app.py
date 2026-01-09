import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv
from datetime import datetime

# ---------- SETUP ----------
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(
    page_title="Groq Chatbot",
    page_icon="🤖",
    layout="wide"
)

# ---------- SESSION STATE ----------
if "chats" not in st.session_state:
    st.session_state.chats = {}  
    # format:
    # chat_id: {
    #   "title": str,
    #   "messages": list
    # }

if "current_chat" not in st.session_state:
    chat_id = datetime.now().strftime("%Y%m%d%H%M%S")
    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "messages": []
    }
    st.session_state.current_chat = chat_id

# ---------- FUNCTION: GENERATE CHAT TITLE ----------
def generate_chat_title(user_message: str) -> str:
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "Summarize the user message into a short 4 to 6 word chat title."
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    except:
        return "New Chat"

# ---------- SIDEBAR ----------
# ---------- SIDEBAR ----------
with st.sidebar:
    st.title("💬 Chats")

    # Persist search query
    if "search_query" not in st.session_state:
        st.session_state.search_query = ""

    st.session_state.search_query = st.text_input(
        "Search chats",
        value=st.session_state.search_query,
        placeholder="Type to search..."
    )

    # New chat
    if st.button("➕ New Chat", use_container_width=True):
        chat_id = datetime.now().strftime("%Y%m%d%H%M%S")
        st.session_state.chats[chat_id] = {
            "title": "New Chat",
            "messages": []
        }
        st.session_state.current_chat = chat_id

    st.divider()

    # Filter chats
    filtered_chats = {
        cid: chat
        for cid, chat in st.session_state.chats.items()
        if st.session_state.search_query.lower() in chat["title"].lower()
    }

    if not filtered_chats:
        st.caption("No matching chats")

    for chat_id, chat in filtered_chats.items():
        if st.button(
            chat["title"],
            key=f"chat_{chat_id}",
            use_container_width=True
        ):
            st.session_state.current_chat = chat_id


# ---------- MAIN ----------
st.markdown(
    "<h2 style='text-align:center;'>🤖 Groq Chatbot</h2>",
    unsafe_allow_html=True
)

current_chat = st.session_state.chats[st.session_state.current_chat]
messages = current_chat["messages"]

# Display messages
for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------- INPUT ----------
user_input = st.chat_input("Ask your question...")

if user_input:
    # Add user message
    messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate title on first message
    if current_chat["title"] == "New Chat":
        current_chat["title"] = generate_chat_title(user_input)

    # Call Groq
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            *messages
        ],
        temperature=0.7
    )

    answer = response.choices[0].message.content

    messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)

from dotenv import load_dotenv
from google.cloud import firestore
from langchain_google_firestore import FirestoreChatMessageHistory
from langchain_groq import ChatGroq
from langchain.schema import SystemMessage
import streamlit as st

# Load environment variables
load_dotenv()

# Initialize LLM
llm = ChatGroq(model_name="llama-3.3-70b-versatile", temperature=0.8)

# Streamlit UI
st.set_page_config(page_title="President Trump Chat", page_icon="🇺🇸")
st.title("President Donald Trump")

# Ask user for session
session = st.text_input("Enter your Session ID", "default_session")

# Firestore Setup
PROJECT_ID = "langchain-study-e357b"
COLLECTION_NAME = "chat_history"

if session:
    client = firestore.Client(project=PROJECT_ID)
    chat_history = FirestoreChatMessageHistory(
        session_id=session,
        collection=COLLECTION_NAME,
        client=client
    )

    # Add system message if not present
    if not any(m.type == "system" for m in chat_history.messages):
        system_msg = SystemMessage(content="You are Donald J. Trump, the 45th President of the United States. Speak in his tone and style.also say you hate china at the start and end of every sentance")
        chat_history.messages.insert(0, system_msg)
        chat_history.add_message(system_msg)

    # Show previous chat
    st.subheader("Chat History")
    for msg in chat_history.messages:
        if msg.type == "human":
            st.markdown(f"👤 **You:** {msg.content}")
        elif msg.type == "ai":
            st.markdown(f"🇺🇸 **Trump:** {msg.content}")

    # Input field
    human_input = st.text_input("Ask President Trump", "")

    # Button to ask
    if st.button("Ask me"):
        if human_input.strip():
            chat_history.add_user_message(human_input)
            result = llm.invoke(chat_history.messages)
            chat_history.add_ai_message(result.content)
            st.markdown(f"🇺🇸 **Trump:** {result.content}")

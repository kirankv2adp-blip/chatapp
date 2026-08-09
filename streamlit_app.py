import streamlit as st
import requests
import json
#streamlit run streamlit_app.py
# Page configuration
st.set_page_config(
    page_title="Chat with Groq AI",
    page_icon="💬",
    layout="centered"
)

st.title("💬 Chat with Groq AI")
st.markdown("---")

# API endpoint
API_URL = "http://127.0.0.1:8000/agent"

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input
user_input = st.chat_input("Type your message here...")

if user_input:
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.chat_message("user"):
        st.write(user_input)
    
    # Get response from FastAPI
    try:
        with st.spinner("🤔 Thinking..."):
            response = requests.post(
                API_URL,
                json={"content": user_input},
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            assistant_message = data.get("Response", "Sorry, I couldn't generate a response.")
            
            # Add assistant message to chat history
            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            # Display assistant response
            with st.chat_message("assistant"):
                st.write(assistant_message)
    
    except requests.exceptions.ConnectionError:
        st.error("❌ Could not connect to the API. Make sure FastAPI is running on http://localhost:8000")
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out. The API took too long to respond.")
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")

# Sidebar with info
with st.sidebar:
    st.markdown("### About")
    st.info(
        """
        This chat app uses the **Groq API** (llama-3.3-70b) for responses.
        
        **Requirements:**
        - FastAPI running on `http://localhost:8000`
        - Use: `uvicorn api:app --reload`
        """
    )
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

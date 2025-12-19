import streamlit as st
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

# Configuration
API_BASE_URL = "http://localhost:8000"

def initialize_session_state():
    """Initialize session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "user_id" not in st.session_state:
        st.session_state.user_id = "user_123"  # Default user ID

def send_message_to_api(user_id: str, message: str) -> Dict[str, Any]:
    """Send message to FastAPI backend"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/chat/",
            json={"user_id": user_id, "message": message},
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error communicating with API: {str(e)}")
        return {"response": "Sorry, I'm having trouble connecting to the service.", "follow_up": None, "is_astrology": False}

def get_chat_history(user_id: str, limit: int = 20) -> List[Dict]:
    """Fetch chat history from API"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/chat/history/{user_id}",
            params={"limit": limit},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data.get("history", [])
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching chat history: {str(e)}")
        return []

def display_message(role: str, content: str, follow_up: str = None, timestamp: str = None):
    """Display a message in the chat interface with timestamp and follow-up if any"""
    with st.chat_message(role):
        if timestamp:
            try:
                # Parse ISO format timestamp and format it nicely
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                st.caption(dt.strftime("%b %d, %Y %H:%M"))
            except (ValueError, AttributeError):
                st.caption("Just now")
        st.write(content)
        if follow_up:
            st.info(f"🤔 {follow_up}")

def display_chat_history(history: List[Dict]):
    """Display chat history in the sidebar"""
    st.sidebar.title("Chat History")
    if not history:
        st.sidebar.info("No chat history available")
        return
    
    for msg in history:
        role = "user" if msg["role"] == "user" else "assistant"
        try:
            timestamp = datetime.fromisoformat(msg["timestamp"].replace('Z', '+00:00'))
            timestamp_str = timestamp.strftime("%b %d, %H:%M")
        except (ValueError, AttributeError):
            timestamp_str = "Recent"
            
        with st.sidebar.expander(f"{timestamp_str} - {msg['role'].title()}"):
            st.write(msg["message"])
            if msg.get("follow_up"):
                st.caption(f"Follow-up: {msg['follow_up']}")

def load_and_display_history(user_id: str, limit: int = 10):
    """Load and display chat history in the sidebar"""
    history = get_chat_history(user_id, limit)
    display_chat_history(history)

def main():
    st.set_page_config(
        page_title="Astrology Chatbot",
        page_icon="✨",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("✨ Astrology Chatbot")
    
    # Initialize session state
    initialize_session_state()
    
    # Sidebar for chat history
    with st.sidebar:
        if st.button("🔄 Refresh History"):
            load_and_display_history(st.session_state.user_id)
        
        # Load history on initial load
        if "history_loaded" not in st.session_state:
            load_and_display_history(st.session_state.user_id)
            st.session_state.history_loaded = True
    
    # Display chat messages
    for message in st.session_state.messages:
        display_message(
            role=message["role"],
            content=message["content"],
            follow_up=message.get("follow_up"),
            timestamp=message.get("timestamp")
        )
    
    # Chat input
    if prompt := st.chat_input("Ask me about astrology..."):
        # Display user message
        user_timestamp = datetime.now(timezone.utc).isoformat()
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "timestamp": user_timestamp
        })
        
        # Display user message in chat
        display_message("user", prompt, timestamp=user_timestamp)
        
        # Get and display assistant response
        with st.spinner("Consulting the stars..."):
            response = send_message_to_api(st.session_state.user_id, prompt)
            
            assistant_timestamp = datetime.now(timezone.utc).isoformat()
            st.session_state.messages.append({
                "role": "assistant",
                "content": response["response"],
                "follow_up": response.get("follow_up"),
                "timestamp": assistant_timestamp
            })
            
            # Display assistant response
            display_message(
                "assistant",
                response["response"],
                follow_up=response.get("follow_up"),
                timestamp=assistant_timestamp
            )
        
        # Auto-refresh history after new message
        load_and_display_history(st.session_state.user_id)

if __name__ == "__main__":
    main()
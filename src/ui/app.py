"""
Streamlit Chat App - Vanilla Gemini 2.5 Flash Chat

A simple chat interface using Vertex AI Gemini model.
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
from src.core.llm_client import LLMClient
from src.config.settings import Settings


# Page configuration
st.set_page_config(
    page_title="Gemini Chat",
    page_icon="💬",
    layout="centered"
)


@st.cache_resource
def get_llm_client():
    """Initialize and cache the LLM client."""
    return LLMClient()


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "llm_client" not in st.session_state:
        st.session_state.llm_client = get_llm_client()


def display_chat_history():
    """Display all messages in the chat history."""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_user_input():
    """Handle user input and generate response."""
    if prompt := st.chat_input("Type your message..."):
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Start chat with history
            llm_client = st.session_state.llm_client
            llm_client.start_chat(history=st.session_state.messages[:-1])  # Exclude the current message
            
            # Stream the response
            for chunk in llm_client.generate_stream(prompt):
                full_response += chunk
                message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
        
        # Add assistant response to history
        st.session_state.messages.append({"role": "assistant", "content": full_response})


def render_sidebar():
    """Render the sidebar with controls and info."""
    with st.sidebar:
        st.title("💬 Gemini Chat")
        st.markdown("---")
        
        # Settings info
        st.subheader("⚙️ Configuration")
        st.text(f"Model: {Settings.GEMINI_MODEL}")
        st.text(f"Project: {Settings.GCP_PROJECT_ID}")
        st.text(f"Location: {Settings.GCP_LOCATION}")
        
        if Settings.MOCK_LLM:
            st.warning("🧪 Mock Mode Active")
        
        st.markdown("---")
        
        # Controls
        st.subheader("🎛️ Controls")
        
        if st.button("🔄 New Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.llm_client.reset_chat()
            st.rerun()
        
        # Message count
        msg_count = len(st.session_state.messages)
        st.metric("Messages", msg_count)
        
        st.markdown("---")
        
        # Info
        st.subheader("ℹ️ About")
        st.markdown("""
        Simple chat interface powered by:
        - **Vertex AI**
        - **Gemini 2.5 Flash**
        - **Streamlit**
        
        Start chatting by typing a message below!
        """)


def main():
    """Main application entry point."""
    # Initialize
    initialize_session_state()
    
    # Render UI
    render_sidebar()
    
    # Main chat area
    st.title("💬 Chat with Gemini")
    st.caption("Powered by Vertex AI Gemini 2.5 Flash")
    
    # Display chat history
    display_chat_history()
    
    # Handle user input
    handle_user_input()


if __name__ == "__main__":
    main()

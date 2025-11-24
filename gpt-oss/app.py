import re
import base64
import streamlit as st
from ollama import chat

st.set_page_config(page_title="Ollama Streaming Chat", layout="wide")


def apply_responsive_styles():
    """Inject responsive styles for different viewport sizes."""

    st.markdown(
        """
        <style>
            :root {
                --content-max-width: 1100px;
                --content-max-width-large: 1400px;
            }

            /* Center and constrain the main content for wide displays */
            [data-testid="stAppViewContainer"] > main {
                display: flex;
                justify-content: center;
            }

            [data-testid="stAppViewContainer"] > main > div {
                width: 100%;
            }

            .responsive-container {
                width: 100%;
                max-width: var(--content-max-width);
                margin: 0 auto;
                padding: clamp(0.75rem, 1.5vw, 2rem);
            }

            @media (min-width: 1600px) {
                .responsive-container {
                    max-width: var(--content-max-width-large);
                }
            }

            @media (max-width: 640px) {
                [data-testid="stChatInput"] {
                    padding: 0.5rem;
                }
            }

            .app-header {
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 0.35rem;
                text-align: center;
            }

            @media (min-width: 768px) {
                .app-header {
                    flex-direction: row;
                    justify-content: center;
                    gap: 0.75rem;
                    text-align: left;
                }
            }

            .app-title {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                flex-wrap: wrap;
                justify-content: center;
            }

            .app-title img {
                width: clamp(32px, 4vw, 48px);
                height: clamp(32px, 4vw, 48px);
            }

            .app-title h1 {
                margin: 0;
                font-size: clamp(1.5rem, 2vw + 1rem, 2.5rem);
            }

            .app-subtitle {
                margin: 0;
                color: #666;
                font-size: clamp(0.95rem, 1vw + 0.5rem, 1.2rem);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

def process_thinking_stream(stream):
    """Process streaming response with native thinking support."""
    thinking_content = ""
    response_content = ""
    
    with st.status("Thinking...", expanded=True) as status:
        for chunk in stream:
            # Handle thinking content
            if chunk["message"].get("thinking"):
                thinking_content += chunk["message"]["thinking"]
            
            # Handle response content
            if chunk["message"].get("content"):
                response_content += chunk["message"]["content"]
        
        # Update status when done
        if thinking_content:
            status.update(label="Thinking complete!", state="complete", expanded=False)
    
    return thinking_content, response_content

def display_message(message):
    """Display a single message in the chat interface."""
    role = "user" if message["role"] == "user" else "assistant"
    with st.chat_message(role):
        if role == "assistant":
            thinking_content = message.get("thinking")
            display_assistant_message(message["content"], thinking_content)
        else:
            st.markdown(message["content"])

def display_assistant_message(content, thinking_content=None):
    """Display assistant message with thinking content if present."""
    # Display thinking content in expander if present
    if thinking_content and thinking_content.strip():
        with st.expander("🧠 Thinking process", expanded=False):
            st.markdown(thinking_content)
    
    # Display response content in the main chat area
    if content:
        st.markdown(content)

def display_chat_history():
    """Display all previous messages in the chat history."""
    for message in st.session_state["messages"]:
        if message["role"] != "system":  # Skip system messages
            display_message(message)

# Remove this function as it's replaced by process_thinking_stream

# Remove this function as it's replaced by process_thinking_stream

@st.cache_resource
def get_chat_model():
    """Get a cached instance of the chat model."""
    return lambda messages: chat(
        model="gpt-oss:20b",
        messages=messages,
        stream=True,
        think=True,
    )

def handle_user_input():
    """Handle new user input and generate assistant response."""
    if user_input := st.chat_input("Type your message here..."):
        st.session_state["messages"].append({"role": "user", "content": user_input})
        
        with st.chat_message("user"):
            st.markdown(user_input)
        
        with st.chat_message("assistant"):
            chat_model = get_chat_model()
            stream = chat_model(st.session_state["messages"])
            
            thinking_content, response_content = process_thinking_stream(stream)
            
            # Display response using the same function as historical messages
            display_assistant_message(response_content, thinking_content)
            
            # Save the complete response
            st.session_state["messages"].append(
                {"role": "assistant", "content": response_content, "thinking": thinking_content}
            )

def main():
    """Main function to handle the chat interface and streaming responses."""
    apply_responsive_styles()

    # Load and encode logos
    openai_logo = base64.b64encode(open("assets/openai.png", "rb").read()).decode()
    ollama_logo = base64.b64encode(open("assets/ollama.png", "rb").read()).decode()

    st.markdown(f"""
    <div class='responsive-container'>
        <div class='app-header'>
            <div class='app-title'>
                <img src="data:image/png;base64,{openai_logo}" alt="OpenAI logo">
                <h1>GPT-OSS Chat</h1>
                <img src="data:image/png;base64,{ollama_logo}" alt="Ollama logo">
            </div>
            <h4 class='app-subtitle'>With thinking UI! 💡</h4>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown("<div class='responsive-container'>", unsafe_allow_html=True)
        display_chat_history()
        handle_user_input()
        st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state["messages"] = [
            {"role": "system", "content": "You are a helpful assistant."}
        ]
    main()

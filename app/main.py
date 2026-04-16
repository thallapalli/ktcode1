import streamlit as st
from agent import create_agent
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import os

st.set_page_config(page_title="Coding Agent", page_icon="🤖", layout="wide")

st.title("🤖 My Coding Agent")
st.caption("A Cursor-like agent built with LangGraph and Streamlit")

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    provider = st.selectbox("Provider", ["groq", "openai", "anthropic"])
    default_model = "llama3-70b-8192"
    if provider == "openai": default_model = "gpt-4o"
    elif provider == "anthropic": default_model = "claude-3-5-sonnet-20240620"
    
    model = st.text_input("Model", value=default_model)
    api_key = st.text_input("API Key", type="password")
    
    if st.button("Clear History"):
        st.session_state.messages = []
        st.rerun()

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    if isinstance(msg, HumanMessage):
        st.chat_message("user").write(msg.content)
    elif isinstance(msg, AIMessage):
        with st.chat_message("assistant"):
            if msg.content:
                st.write(msg.content)
            if msg.tool_calls:
                for tool_call in msg.tool_calls:
                    st.info(f"🛠️ Calling Tool: {tool_call['name']}")

# Chat input
if prompt := st.chat_input("What should I build today?"):
    if not api_key:
        st.error("Please provide an API Key in the sidebar.")
    else:
        st.session_state.messages.append(HumanMessage(content=prompt))
        st.chat_message("user").write(prompt)

        # Initialize agent
        agent = create_agent(model_name=model, api_key=api_key, provider=provider)

        with st.chat_message("assistant"):
            response_container = st.empty()
            full_response = ""
            
            # Run the agent
            inputs = {"messages": st.session_state.messages}
            
            for output in agent.stream(inputs, stream_mode="values"):
                last_message = output["messages"][-1]
                
                if isinstance(last_message, AIMessage):
                    if last_message.content:
                        full_response = last_message.content
                        response_container.markdown(full_response)
                    
                    if last_message.tool_calls:
                        for tool_call in last_message.tool_calls:
                            st.info(f"🛠️ Tool Call: {tool_call['name']}({tool_call['args']})")
                
                elif isinstance(last_message, ToolMessage):
                    st.success(f"✅ Tool Result: {last_message.content[:500]}...")
            
            st.session_state.messages.extend(output["messages"][len(st.session_state.messages):])

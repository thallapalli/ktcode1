from typing import Annotated, TypedDict, Union
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from tools.filesystem import list_files, read_file, write_file
from tools.terminal import execute_command
import os

# Define the tools
tools = [list_files, read_file, write_file, execute_command]
tool_node = ToolNode(tools)

class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def create_agent(model_name="llama3-70b-8192", api_key=None, provider="groq"):
    if provider == "openai":
        llm = ChatOpenAI(model=model_name, api_key=api_key, streaming=True)
    elif provider == "anthropic":
        llm = ChatAnthropic(model=model_name, api_key=api_key, streaming=True)
    elif provider == "groq":
        llm = ChatGroq(model=model_name, groq_api_key=api_key)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

    llm_with_tools = llm.bind_tools(tools)

    def call_model(state: State):
        messages = state['messages']
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: State):
        messages = state['messages']
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools"
        return END

    workflow = StateGraph(State)
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)

    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    return workflow.compile()

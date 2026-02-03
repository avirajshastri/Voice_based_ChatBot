from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from langgraph.types import interrupt
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import StateGraph,START,END
import os
from dotenv import load_dotenv

load_dotenv()

llm = init_chat_model(model_provider="openai",model="gpt-5.2")


class State(TypedDict):
    messages: Annotated[list,add_messages]


def chatbot(state:State):
    message = llm.invoke(state["messages"])

    # print("AI response",message)
    system_prompt = '''
    You are an coding AI assistant, 
    '''

    # assert len(message.tool_calls) <=1

    return {"messages":[message]}

tool_node = ToolNode(tools=[]) #langGraph ka internal node h, aese hi define krte

graph_builder = StateGraph(State)

graph_builder.add_node("chatbot",chatbot)
graph_builder.add_node("tool_node",tool_node)

#add edges
graph_builder.add_edge(START,"chatbot")
# graph_builder.add_conditional_edges("chatbot",tools_condition)
# graph_builder.add_edge("tool_node","chatbot")
graph_builder.add_edge("chatbot",END)

#creates graph with checkpointing
def create_chat_graph(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)
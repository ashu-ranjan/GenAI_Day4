import os
from typing import TypedDict, Annotated, Sequence, List
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from .rag_engine import rag_engine
from dotenv import load_dotenv

load_dotenv()

class AgentState(TypedDict):
    query: str
    chat_history: List[BaseMessage]
    context: List[str]
    response: str

def retrieve_node(state: AgentState):
    """Retrieve top-k relevant content for each query."""
    query = state["query"]
    docs = rag_engine.retrieve(query)
    context = [doc.page_content for doc in docs]
    return {"context": context}

def reasoning_node(state: AgentState):
    """Reasoning node to generate grounded response."""
    llm = ChatOpenAI(model="gpt-4o-mini", streaming=True)
    
    context_str = "\n\n".join(state["context"])
    system_prompt = f"""
    You are an expert AI tutor. Use the provided context to answer the student's question reliably.
    - If the context doesn't contain the answer, say you don't know based on the knowledge base.
    - Avoid hallucinations.
    - Be encouraging and clear.
    - Use Markdown for formatting.
    
    Context:
    {context_str}
    """
    
    messages = [SystemMessage(content=system_prompt)] + state["chat_history"] + [HumanMessage(content=state["query"])]
    
    # In a real streaming scenario, we might handle this differently, 
    # but for LangGraph orchestration, we'll return the final response 
    # and use the stream method on the graph later.
    response = llm.invoke(messages)
    return {"response": response.content}

# Define the graph
workflow = StateGraph(AgentState)

workflow.add_node("retrieve", retrieve_node)
workflow.add_node("reasoning", reasoning_node)

workflow.set_entry_point("retrieve")
workflow.add_edge("retrieve", "reasoning")
workflow.add_edge("reasoning", END)

# Compile the graph
graph = workflow.compile()

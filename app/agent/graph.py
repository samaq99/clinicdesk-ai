from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode

MAX_TOOL_CALLS = 3
GIVE_UP = "Sorry, I could not finish this. Please call the clinic."
TOOL_ERROR = "The booking system is not available right now."


def build_agent(llm, tools):
    llm_with_tools = llm.bind_tools(tools)

    def model_node(state: MessagesState):
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    def give_up_node(state: MessagesState):
        return {"messages": [AIMessage(content=GIVE_UP)]}

    def route(state: MessagesState):
        if not state["messages"][-1].tool_calls:
            return END
        used = sum(1 for m in state["messages"] if m.type == "tool")
        if used >= MAX_TOOL_CALLS:
            return "give_up"
        return "tools"


    graph = StateGraph(MessagesState)
    graph.add_node("model", model_node)
    graph.add_node("tools", ToolNode(tools, handle_tool_errors=TOOL_ERROR))
    graph.add_node("give_up", give_up_node)
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route, ["tools", "give_up", END])
    graph.add_edge("tools", "model")
    graph.add_edge("give_up", END)
    return graph.compile()

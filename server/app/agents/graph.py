# Pseudo-code for your mental model
from langgraph.graph import StateGraph

def build_research_graph():
    workflow = StateGraph(AgentState)
    
    # Define the nodes (steps)
    workflow.add_node("search", search_web_node)
    workflow.add_node("reason", deep_reasoning_node)
    workflow.add_node("code", generate_code_node)
    
    # Define the edges (logic)
    # If mode is 'quick', go straight to answer. If 'deep', go to reasoning.
    workflow.add_conditional_edges(
        "start",
        lambda x: "quick" if x['mode'] == 'quick' else "deep",
        {"quick": "search", "deep": "reason"}
    )
    
    return workflow.compile()
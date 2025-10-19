"""
LangGraph City Trivia Agent - Core Logic Module
Separated from interface layer for deployment flexibility.
"""
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage


class AgentState(TypedDict):
    """State schema for the agent workflow."""
    city: str
    continent: str
    is_latin_america: bool
    trivia_fact: str
    messages: list


# Initialize LLMs - these are module-level so they're reused across requests
llm_classifier = ChatOpenAI(model="gpt-4o-mini", temperature=0)
llm_english = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
llm_spanish = ChatOpenAI(model="gpt-4o", temperature=0.7)


def classify_city_geography(state: AgentState) -> AgentState:
    """
    Node: Determines if the city is in Latin America.
    Pure classification logic - no language considerations.
    """
    city = state["city"]
    
    system_msg = SystemMessage(content="""You are a geography classifier. 
    Determine if the given city is in Latin America (Mexico, Central America, South America, Caribbean).
    Respond with ONLY 'YES' or 'NO', followed by the continent name.""")
    
    human_msg = HumanMessage(content=f"Is {city} in Latin America? Format: YES/NO | Continent")
    
    response = llm_classifier.invoke([system_msg, human_msg])
    answer = response.content.strip().upper()
    
    is_latin = answer.startswith("YES")
    continent = answer.split("|")[1].strip() if "|" in answer else "Unknown"
    
    state["is_latin_america"] = is_latin
    state["continent"] = continent
    state["messages"] = [system_msg, human_msg, response]
    
    return state


def get_trivia_spanish(state: AgentState) -> AgentState:
    """
    Node: Generates trivia in Spanish using gpt-4o.
    """
    city = state["city"]
    
    system_msg = SystemMessage(content="""Eres un guía experto que proporciona datos curiosos 
    sobre ciudades latinoamericanas. Da un hecho conciso e interesante en español.""")
    
    human_msg = HumanMessage(content=f"Cuéntame un dato curioso sobre {city}.")
    
    response = llm_spanish.invoke([system_msg, human_msg])
    
    state["trivia_fact"] = response.content
    state["messages"].extend([system_msg, human_msg, response])
    
    return state


def get_trivia_english(state: AgentState) -> AgentState:
    """
    Node: Generates trivia in English using gpt-4o-mini.
    """
    city = state["city"]
    
    system_msg = SystemMessage(content="""You are a knowledgeable guide who provides 
    interesting trivia facts about cities worldwide. Give one concise, interesting fact in English.""")
    
    human_msg = HumanMessage(content=f"Tell me an interesting trivia fact about {city}.")
    
    response = llm_english.invoke([system_msg, human_msg])
    
    state["trivia_fact"] = response.content
    state["messages"].extend([system_msg, human_msg, response])
    
    return state


def route_by_geography(state: AgentState) -> Literal["spanish_trivia", "english_trivia"]:
    """
    Conditional edge: Routes to Spanish or English node based on geography.
    This is LangGraph's key pattern - routing at the graph level.
    """
    if state["is_latin_america"]:
        return "spanish_trivia"
    else:
        return "english_trivia"


def build_graph():
    """
    Build the LangGraph workflow with conditional routing.
    Returns compiled graph ready for invocation.
    """
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("classify_geography", classify_city_geography)
    workflow.add_node("spanish_trivia", get_trivia_spanish)
    workflow.add_node("english_trivia", get_trivia_english)
    
    # Set entry point
    workflow.set_entry_point("classify_geography")
    
    # Add conditional edge - the core routing mechanism
    workflow.add_conditional_edges(
        "classify_geography",
        route_by_geography,
        {
            "spanish_trivia": "spanish_trivia",
            "english_trivia": "english_trivia"
        }
    )
    
    # Both trivia nodes end the workflow
    workflow.add_edge("spanish_trivia", END)
    workflow.add_edge("english_trivia", END)
    
    return workflow.compile()


# Module-level compiled graph (created once, reused across requests)
_graph = None


def get_trivia(city_name: str) -> dict:
    """
    Public API: Run the agent for a given city.
    Returns clean result dict suitable for JSON serialization.
    """
    global _graph
    if _graph is None:
        _graph = build_graph()
    
    initial_state = {
        "city": city_name,
        "continent": "",
        "is_latin_america": False,
        "trivia_fact": "",
        "messages": []
    }
    
    result = _graph.invoke(initial_state)
    
    # Return clean JSON-serializable response
    return {
        "city": result["city"],
        "continent": result["continent"],
        "is_latin_america": result["is_latin_america"],
        "trivia_fact": result["trivia_fact"],
        "model_used": "gpt-4o" if result["is_latin_america"] else "gpt-4o-mini",
        "language": "Spanish" if result["is_latin_america"] else "English"
    }

import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from app.tools import LANGGRAPH_TOOLS
from app.repository import db
from app.models import ChatRequest, ChatResponse, FormState

# Load environment variables from .env
load_dotenv()


def get_configured_llm():
    """
    Retrieves the LLM instance bound with LANGGRAPH_TOOLS.
    Supports free OpenRouter models (via ChatOpenAI) or Groq models (via ChatGroq).
    """
    provider = os.getenv("LLM_PROVIDER", "openrouter").lower()
    openrouter_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    
    # Check if OpenRouter is requested or key is available
    if (provider == "openrouter" or openrouter_key) and openrouter_key and openrouter_key != "your_openrouter_api_key_here":
        model_name = os.getenv("OPENROUTER_MODEL", "google/gemma-2-9b-it:free")
        llm = ChatOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=openrouter_key,
            model=model_name,
            temperature=0.1,
            default_headers={
                "HTTP-Referer": "http://localhost:5173",
                "X-Title": "Nexia Health CRM | Field Engagement"
            }
        )
        return llm.bind_tools(LANGGRAPH_TOOLS)
        
    # Check if Groq key is available
    if groq_key and groq_key != "your_groq_api_key_here" and groq_key.startswith("gsk_"):
        llm = ChatGroq(
            model="gemma2-9b-it",
            groq_api_key=groq_key,
            temperature=0.1
        )
        return llm.bind_tools(LANGGRAPH_TOOLS)
        
    raise ValueError(
        "No valid API key found for OpenRouter or Groq in .env or backend/.env. "
        "To test with free models, get a free API key at https://openrouter.ai and set OPENROUTER_API_KEY=your_key in .env (or get a Groq key at https://console.groq.com and set GROQ_API_KEY=gsk_...)."
    )


SYSTEM_PROMPT = """You are an AI-First CRM Assistant powered by LangGraph designed for pharmaceutical field representatives to log interactions and manage HCP engagements.

Core Rules for Tool Invocation:
1. When the user asks for suggestions or recommendations on what to do next (e.g. 'what medical follow-ups or MSL actions do you suggest next?'), ONLY invoke the `suggest_next_steps` tool. Do NOT invoke `log_interaction` alongside `suggest_next_steps` unless the user explicitly asks to log or record a new interaction.
2. When the user explicitly describes a new touchpoint, lunch meeting, email, or discussion with an HCP to record it in the CRM, invoke `log_interaction`.
3. When the user asks about past interactions, preferences, or topics covered before, invoke `search_hcp_history`.
4. When the user asks to schedule a reminder or follow-up task on a specific due date, invoke `schedule_followup`.
5. When the user asks to edit or change fields on a draft log, invoke `edit_interaction`.

Always provide a concise, professional markdown response summarizing the tool results."""


def build_langgraph_agent():
    """Builds and compiles the LangGraph StateGraph with the agent and tool executor nodes."""
    llm_with_tools = get_configured_llm()

    def agent_node(state: MessagesState):
        messages = state["messages"]
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(LANGGRAPH_TOOLS)

    graph_builder = StateGraph(MessagesState)
    graph_builder.add_node("agent", agent_node)
    graph_builder.add_node("tools", tool_node)

    graph_builder.add_edge(START, "agent")
    graph_builder.add_conditional_edges("agent", tools_condition)
    graph_builder.add_edge("tools", "agent")

    return graph_builder.compile()


def run_crm_agent(request: ChatRequest) -> ChatResponse:
    """
    Executes the LangGraph agent for a user chat request.
    Extracts tool call outputs and synchronizes the live structured form state.
    """
    # 1. Check/Get HCP profile context (with automatic discovery/creation for new names)
    hcp = db.find_or_create_hcp(request.hcp_id)
    if not hcp:
        raise ValueError(f"HCP Profile with ID '{request.hcp_id}' not found.")

    # 2. Prepare System Prompt with clear instructions for entity extraction & live syncing
    current_form = request.current_form_state or FormState(hcp_id=request.hcp_id)
    
    system_prompt = f"""You are the AI-First CRM Lead Assistant powered by LangGraph and gemma2-9b-it.
You are assisting a pharmaceutical field representative interacting with:
- Name: {hcp.name} ({hcp.id})
- Specialty: {hcp.specialty} at {hcp.organization}
- Tier: {hcp.tier}
- Preferred Channel: {hcp.preferred_channel}

Current Structured Form State on screen:
- Log ID: {current_form.log_id or 'New Draft'}
- Interaction Date: {current_form.interaction_date or 'Today'}
- Interaction Type: {current_form.interaction_type}
- Topics Discussed: {current_form.topics_discussed}
- Samples Dropped: {current_form.samples_dropped}
- Sentiment: {current_form.sentiment}
- Summary: {current_form.summary}
- Status: {current_form.status}
- Next Steps: {current_form.next_steps}

YOUR RESPONSIBILITIES & TOOL USE RULES:
1. When the field rep describes a meeting, touchpoint, or conversation with this HCP, YOU MUST immediately call `log_interaction` (or `edit_interaction` if a log_id already exists) to extract and live-sync the form fields (`interaction_type`, `topics_discussed`, `samples_dropped`, `sentiment`, `summary`, `status`, `next_steps`).
2. When asked about past interactions or preferences, call `search_hcp_history`.
3. When asked to recommend next actions or medical follow-ups, call `suggest_next_steps`.
4. When asked to schedule a reminder, calendar invite, or task, call `schedule_followup`.
5. After executing tools, summarize the action clearly in your final response to the field rep, noting what fields were updated or what insights were found. Be professional, concise, and helpful."""

    messages = [SystemMessage(content=system_prompt)]
    
    # Optional: include recent chat history context
    if request.chat_history:
        for msg in request.chat_history[-4:]:
            if msg.role == "user":
                messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                messages.append(AIMessage(content=msg.content))

    messages.append(HumanMessage(content=request.message))

    # 3. Invoke compiled graph
    graph = build_langgraph_agent()
    output_state = graph.invoke({"messages": messages})

    # 4. Parse output messages to extract final response and tool execution audit trail
    final_ai_message = ""
    tool_executions = []
    updated_form_state = current_form.model_copy()

    for msg in output_state["messages"]:
        if isinstance(msg, AIMessage) and msg.content:
            final_ai_message = msg.content
        elif isinstance(msg, ToolMessage):
            # Parse tool output json
            try:
                tool_output = json.loads(msg.content)
                tool_name = msg.name or tool_output.get("action", "unknown_tool")
                tool_executions.append({
                    "tool_name": tool_name,
                    "output": tool_output
                })

                # Sync form state from log_interaction or edit_interaction
                if tool_name in ["log_interaction", "edit_interaction"] and tool_output.get("status") == "success":
                    updated_form_state.log_id = tool_output.get("log_id", updated_form_state.log_id)
                    updated_form_state.hcp_id = tool_output.get("hcp_id", updated_form_state.hcp_id)
                    updated_form_state.interaction_type = tool_output.get("interaction_type", updated_form_state.interaction_type)
                    updated_form_state.topics_discussed = tool_output.get("topics_discussed", updated_form_state.topics_discussed)
                    updated_form_state.samples_dropped = tool_output.get("samples_dropped", updated_form_state.samples_dropped)
                    updated_form_state.sentiment = tool_output.get("sentiment", updated_form_state.sentiment)
                    updated_form_state.summary = tool_output.get("summary", updated_form_state.summary)
                    updated_form_state.status = tool_output.get("form_status", updated_form_state.status)
                    updated_form_state.next_steps = tool_output.get("next_steps", updated_form_state.next_steps)
            except Exception as e:
                tool_executions.append({
                    "tool_name": msg.name or "tool",
                    "output": {"raw_content": msg.content}
                })

    if not final_ai_message:
        # Fallback if AI message was only tool calls in last turn
        for msg in reversed(output_state["messages"]):
            if isinstance(msg, AIMessage) and msg.content:
                final_ai_message = msg.content
                break
        if not final_ai_message:
            final_ai_message = f"I have processed your request and executed {len(tool_executions)} tool actions on the interaction record."

    return ChatResponse(
        response_message=final_ai_message,
        updated_form_state=updated_form_state,
        tool_executions=tool_executions
    )
